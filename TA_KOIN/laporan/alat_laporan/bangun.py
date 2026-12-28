import copy,csv,json,re,subprocess,sys,docx
from docx.shared import Cm,Pt,Emu
from docx.enum.text import WD_COLOR_INDEX as HL,WD_ALIGN_PARAGRAPH as AL
from docx.oxml import OxmlElement as OE
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from isi import BAB4,BAB5
R='/home/user/AdipKharis/'; L=R+'TA_KOIN/laporan/'; SRC=L+'draf/Laporan_TA_Koin_bertahap asi_v7.docx'; OUT=L+'draf/Laporan_TA_Koin_bertahap asi_v9.docx'
d=docx.Document(SRC); body=d.element.body; P=list(d.paragraphs); hal=json.load(open('hal.json')) if len(sys.argv)>1 else {}
U=json.load(open('uji15.json')); rp=lambda v:'Rp'+f'{v:,}'.replace(',','.'); sty={s.name:s for s in d.styles}
toc=[];gb=[];tb=[];bid=[2000]
def runs(p,t,sz=None,kuning=False):
    for k in re.split(r'(\{\{.*?\}\})',t):
        y=kuning or k.startswith('{{'); k=k.replace('{{','').replace('}}','')
        for m in re.split(r'(\*.+?\*)',k):
            if not m: continue
            it=len(m)>2 and m[0]=='*' and m[-1]=='*'; r=p.add_run(m.strip('*') if it else m)
            if it: r.italic=True
            if y: r.font.highlight_color=HL.YELLOW
            if sz: r.font.size=Pt(sz)
            rp_=r._r.get_or_add_rPr(); lg=OE('w:lang'); lg.set(qn('w:val'),'id-ID'); rp_.append(lg)
class Tulis:
    def __init__(s,ref): s.ref=ref          # sisipkan sebelum elemen ref
    def el(s,e): s.ref.addprevious(e); return e
    def p(s,t='',st='Normal',kuning=False,sz=None):
        p=Paragraph(s.el(OE('w:p')),d._body); p.style=sty[st]; runs(p,t,sz,kuning); return p
def ind(p,al=AL.CENTER,next_=True):
    f=p.paragraph_format; f.first_line_indent=Cm(0); f.line_spacing=1.0; f.alignment=al; f.keep_with_next=next_
def bm(p,nm):
    bid[0]+=1; a=OE('w:bookmarkStart'); a.set(qn('w:id'),str(bid[0])); a.set(qn('w:name'),nm); b=OE('w:bookmarkEnd'); b.set(qn('w:id'),str(bid[0]))
    p._p.insert(1 if p._p.pPr is not None else 0,a); p._p.append(b)
def fld(p,instr,val,kuning=False):
    for k in ('begin','instr','separate','t','end'):
        r=p.add_run(); r.font.highlight_color=HL.YELLOW if kuning else None
        if k=='instr': e=OE('w:instrText'); e.set(qn('xml:space'),'preserve'); e.text=f' {instr} '; r._r.append(e)
        elif k=='t': r.text=val
        else: e=OE('w:fldChar'); e.set(qn('w:fldCharType'),k); r._r.append(e)
def judul(w,t,lv):
    p=w.p('',f'Heading {lv}'); a=t.split('\n'); r=p.add_run(a[0]); r.font.name='Times New Roman'
    if len(a)>1: r.add_break(); r.add_text(a[1])
    if lv==2: p.paragraph_format.space_before=p.paragraph_format.space_after=Pt(0)
    nm=f'_Toc3000{len(toc):04d}'; bm(p,nm); toc.append((lv,' '.join(a),nm)); return p
def ket(w,jenis,bab,no,t,kuning=False):
    p=w.p('',f'Keterangan {jenis}'); r=p.add_run(f'{jenis} {bab}.'); 
    if kuning: r.font.highlight_color=HL.YELLOW
    fld(p,f'SEQ {jenis} \\* ARABIC'+(' \\r 1' if no==1 else ''),str(no),kuning); runs(p,' '+t,None,kuning)
    if jenis=='Tabel': p.paragraph_format.keep_with_next=True
    nm=f'_Toc31{jenis[0]}{ord(str(bab)[0]):03d}{no:03d}'; bm(p,nm); (gb if jenis=='Gambar' else tb).append((bab,no,f'{jenis} {bab}.{no} {t}',nm)); return p
def gambar(w,f,cm):
    p=w.p(); ind(p); p.add_run().add_picture(f if '/' in f else 'gb4/'+f,width=Cm(cm))
    return p
TBL=d.tables[2]._tbl
def tabel(w,h,rows,lb,kuning=False,sz=10):
    t=copy.deepcopy(TBL); g=t.find(qn('w:tblGrid')); [g.remove(c) for c in list(g)]
    for l in lb: c=OE('w:gridCol'); c.set(qn('w:w'),str(l)); g.append(c)
    th,td=t.findall(qn('w:tr'))[:2]; [t.remove(x) for x in t.findall(qn('w:tr'))]
    def baris(tm,vals,akhir):
        tr=copy.deepcopy(tm); tc0=tr.findall(qn('w:tc'))[0]; [tr.remove(c) for c in tr.findall(qn('w:tc'))]
        for v,l,i in zip(vals,lb,range(99)):
            c=copy.deepcopy(tc0); c.tcPr.find(qn('w:tcW')).set(qn('w:w'),str(l)); q=Paragraph(c.find(qn('w:p')),None); rr=q.runs[0]; b=rr.bold; [q._p.remove(x._r) for x in q.runs]
            runs(q,v,sz,kuning); 
            for x in q.runs: x.bold=b
            q.alignment=AL.CENTER if tm is th or i>0 and h[i] not in('Isi koin','Fungsi') or i==0 and h[0] in('Foto','Video','Percobaan') else AL.LEFT; q.paragraph_format.keep_with_next=not akhir; tr.append(c)
        t.append(tr)
    baris(th,h,False)
    for i,r in enumerate(rows): baris(td,r,i==len(rows)-1 or i%99==98)
    w.el(t); q=w.p(); q.paragraph_format.line_spacing=1.0; q.paragraph_format.first_line_indent=Cm(0); return t
def metrik(f,split,kl):
    out=[]
    for r in csv.DictReader(open(L+f)):
        if r['split']!=split: continue
        a,b=float(r['precision']),float(r['recall']); F=2*a*b/(a+b) if a+b else 0; k=lambda v:f'{float(v):.3f}'.replace('.',',')
        out.append(['Rata-rata' if r['kelas']=='SEMUA' else r['kelas'],k(a),k(b),k(F),k(r['mAP50']),k(r['mAP50-95'])])
    return ['Kelas','Precision','Recall','F1-Score','mAP@0.5','mAP@0.5–0.95'],out,[1537,1250,1250,1250,1250,1400]
ISI_A={1:'Rp1000, Rp500 (nominal), Rp100 (Garuda)',2:'Rp1000, Rp500 (nominal), Rp500 (Garuda)',3:'Rp500 kuning (nominal)',4:'Rp1000',5:'Rp100, Rp200, Rp500 (nominal)',6:'Rp1000',7:'Rp100 (Garuda)',8:'Rp200 (Garuda)',9:'Rp100, Rp200, Rp500 (Garuda)',10:'Rp100, Rp200, Rp500 (Garuda)',11:'Rp100, Rp200, Rp500 (Garuda)'}
ISI_B=['Rp100 (nominal)','Rp100 (Garuda)','Rp200 (nominal)','Rp200 (Garuda)','Rp500 (nominal)','Rp500 (Garuda)','Rp1000 emisi 2010 sisi nominal','Rp1000 emisi 2010 sisi angklung','Rp1000 emisi 2016 sisi nominal','Rp1000 emisi 2016 sisi tokoh','Rp500 (nominal), Rp100 (Garuda)','Rp500 (nominal), Rp200 (Garuda)','Rp500 (nominal), Rp500 (Garuda)','Rp100, Rp200, Rp500 (Garuda)','Rp1000, Rp500 (nominal), Rp100 (Garuda)']
def uji(k):
    n=11 if k=='A' else 15; out=[]
    for i in range(1,n+1):
        o=U[f'L{i}.jpeg' if k=='A' else f'{i:02d}.jpg']; t=o['tanpa']; out.append([str(i),ISI_A[i] if k=='A' else ISI_B[i-1],rp(o['benar']),rp(t['total']),f"{t['ms']/1000:.1f}".replace('.',','),'Benar' if t['total']==o['benar'] else 'Salah'])
    print(k,sum(r[-1]=='Benar' for r in out)); return ['Foto','Isi koin','Total sebenarnya','Total aplikasi','Waktu (detik)','Hasil'],out,[650,3187,1200,1100,950,850]
num=d.part.numbering_part._element; nid=[max(int(n.get(qn('w:numId'))) for n in num.findall(qn('w:num')))]
def daftar(w,items):
    nid[0]+=1; n=copy.deepcopy(num.findall(qn('w:num'))[-1]); n.set(qn('w:numId'),str(nid[0])); num.append(n)
    for t in items:
        p=w.p(t,'List Number'); np=p._p.get_or_add_pPr().get_or_add_numPr(); np.get_or_add_ilvl().val=0; np.get_or_add_numId().val=nid[0]
def isi(w,B,bab):
    ng=nt=0
    for j,*v in B:
        v=v[0] if len(v)==1 else v
        if j[0]=='h': judul(w,v,int(j[1]))
        elif j=='p': w.p(v)
        elif j=='k': w.p(v,kuning=True)
        elif j=='n': daftar(w,v)
        elif j in('ct','ctk'): nt+=1; ket(w,'Tabel',bab,nt,v,j=='ctk')
        elif j in('t','tk'):
            a=v if len(v)==3 else metrik('data_7020/metrik_E4.csv',v[1],5) if v[0]=='M5' else metrik('data_4kelas/metrik_E1.csv',v[1],4) if v[0]=='M4' else uji(v[1])
            tabel(w,*a,kuning=j=='tk')
        elif j=='g': ng+=1; gambar(w,*v[:2]); ket(w,'Gambar',bab,ng,v[2])
        elif j=='gk': ng+=1; q=w.p(v[0],kuning=True); ind(q); ket(w,'Gambar',bab,ng,v[1],True)
# ---- BAB I dan III
def ubah(i,t,kuning=False):
    p=P[i]; [p._p.remove(r) for r in list(p._p.findall(qn('w:r')))]; runs(p,t,None,kuning)
ubah(81,'Nominal dikenali dari tampilan visual koin. {{Ukuran koin hanya dipakai sebagai pilihan tambahan untuk membedakan nominal sisi Garuda. [Perlu persetujuan dosen]}}')
def di(i,buang=True):
    w=Tulis(P[i]._p if buang else P[i]._p.getnext()); return w
gb.append(('3',1,'Gambar 3.1 Tahapan penelitian','_Toc26129201'))
w=di(188); q=w.p('[Tempel di sini: foto saat merekam koin (ponsel, lampu, dan kertas HVS)]',kuning=True); ind(q); ket(w,'Gambar','3',2,'Proses perekaman koin',True); P[188]._p.getparent().remove(P[188]._p)
w=di(190); w.p('Contoh foto untuk setiap kelas ditunjukkan pada Gambar 3.3. Foto dipotong di sekitar koin agar gambar koin terlihat jelas.'); gambar(w,'contoh_kelas.png',12.5); ket(w,'Gambar','3',3,'Contoh foto koin untuk setiap kelas'); P[190]._p.getparent().remove(P[190]._p)
w=di(210); w.p('Contoh hasil anotasi ditunjukkan pada Gambar 3.4.'); q=w.p('[Tempel di sini: tangkapan layar Roboflow yang menampilkan kotak dan kelas koin]',kuning=True); ind(q); ket(w,'Gambar','3',4,'Contoh hasil anotasi koin',True); P[210]._p.getparent().remove(P[210]._p)
ubah(224,'Aplikasi dibuat dengan Python dan berjalan sebagai web lokal. *Server* dijalankan di laptop, kemudian aplikasi dibuka melalui *browser* pada alamat http://localhost:8000. Gambar koin diproses di laptop dan tidak dikirim ke internet. Alur kerja aplikasi ditunjukkan pada Gambar 3.5.')
for t in P[226]._p.iter(qn('w:t')):
    if t.text=='2': t.text='5'
gb.append(('3',5,'Gambar 3.5 Alur kerja aplikasi',P[226]._p.find(qn('w:bookmarkStart')).get(qn('w:name'))))
w=di(228); w.p('Pengguna juga dapat membuka *file* foto atau video. Foto dibaca satu kali, sedangkan video dibaca satu bingkai setiap 1 detik. Semua koin harus berada di dalam lingkaran. Jika ada koin yang melewati garis lingkaran, hasil ditolak dan aplikasi menampilkan arah geser. Benda yang seluruhnya berada di luar lingkaran diabaikan. Tampilan halaman aplikasi ditunjukkan pada Gambar 3.6.')
q=w.p('[Tempel di sini: tangkapan layar halaman aplikasi di laptop atau ponsel Anda]',kuning=True); ind(q); ket(w,'Gambar','3',6,'Tampilan halaman aplikasi',True)
w.p('Nominal sisi Garuda secara bawaan ditentukan oleh model kedua. Aplikasi juga menyediakan pilihan koin patokan, yaitu koin sisi nominal yang difoto bersama koin sisi Garuda. Diameter koin patokan dipakai sebagai pembanding, sehingga jarak kamera tidak perlu diketahui. Dari foto koin milik peneliti, diameter Rp100 adalah 0,849 kali dan Rp200 adalah 0,925 kali diameter Rp500. Nominal sisi Garuda ditentukan dari perbandingan yang paling dekat.',kuning=True)
w.p('[Perlu persetujuan dosen: ukuran koin sebagai pilihan tambahan untuk sisi Garuda]',kuning=True)
P[231]._p.getparent().remove(P[231]._p)
ubah(230,'Pada rumus tersebut, n adalah jumlah koin yang dihitung untuk setiap nominal. Pengujian *file* foto dilakukan dengan program Python yang memanggil fungsi pembacaan yang sama dengan aplikasi web.')
ubah(236,'Foto pada skenario kedua diambil terpisah dan tidak dipakai untuk latih, validasi, maupun uji model. Kelompok A berisi 11 foto dan kelompok B berisi 15 foto. Koin yang difoto masih sama dengan koin pada *dataset*, kecuali satu koin Rp500 kuning pada kelompok A. Dengan demikian, skenario ini terutama menguji foto baru, bukan koin baru. Sebuah foto dinilai benar jika total dari aplikasi sama persis dengan total sebenarnya.')
ubah(240,'Model kedua yang dipasang pada aplikasi adalah E1. Pada foto validasi asli, mAP@0.5 E4 sedikit lebih tinggi (0,991 dibandingkan 0,975), tetapi pada foto uji asli E1 lebih tinggi (0,905 dibandingkan 0,782). E1 dipilih karena lebih baik pada foto uji. Karena data uji ikut dipakai untuk memilih, nilai uji model kedua tidak lagi sepenuhnya independen.')
c=d.tables[4].rows[2].cells[2].paragraphs[0]; r0=c.runs[0]; sz=r0.font.size; [c._p.remove(r._r) for r in c.runs]; rr=c.add_run('26 foto di luar dataset (kelompok A 11 foto, kelompok B 15 foto)'); rr.font.size=sz or Pt(10)
# ---- BAB IV, V
def hal_baru(ref): ref.addprevious(copy.deepcopy(P[245]._p))
for q in list(P[244:245]): q._p.getparent().remove(q._p)
ref=P[245]._p; w=Tulis(ref); hal_baru(ref); isi(w,BAB4,'4'); hal_baru(ref); isi(w,BAB5,'5')
# ---- daftar pustaka dan lampiran
sect=body.findall(qn('w:sectPr'))[-1]; P[247]._p.getparent().remove(P[247]._p); w=Tulis(sect)
q=w.p('[Diisi otomatis dari Mendeley. Sitasi yang masih berupa nama dan tahun diganti dulu ke gaya IEEE.]',kuning=True); nt0=len(toc)
hal_baru(sect); judul(w,'LAMPIRAN',1)
judul(w,'Lampiran 1. Dataset',2); w.p('*Dataset* berisi 302 foto dari 19 koin. Jumlah foto dari setiap koin dan pembagiannya ditunjukkan pada Tabel L.1.')
K={}
for r in csv.DictReader(open(R+'TA_KOIN/dataset/pembagian_70_20_10.csv')): K.setdefault(r['id_koin'],{})[r['sisi']]=(r['jumlah_foto'],{'train':'latih','val':'validasi','valid':'validasi','test':'uji'}[r['split']])
C={r['id_koin']:r for r in csv.DictReader(open(R+'TA_KOIN/dataset/catatan_koin.csv'))}
rows=[[k,'Rp'+C[k]['nominal'],C[k]['tahun_cetak'],*(f'{v[s][0]} ({v[s][1]})' for s in 'AG')] for k,v in K.items()]; tot=sum(int(v[s][0]) for v in K.values() for s in 'AG'); assert len(K)==19 and tot==302
ket(w,'Tabel','L',1,'Foto setiap koin pada dataset'); tabel(w,['Kode koin','Nominal','Tahun','Sisi nominal','Sisi sebaliknya'],rows,[1500,1300,1137,2000,2000])
w.p('[Isi tautan folder dataset di Google Drive. Pastikan aksesnya "Siapa saja yang memiliki link"]',kuning=True)
judul(w,'Lampiran 2. Source Code',2); w.p('Kode program disimpan di GitHub pada alamat https://github.com/adipkharis26-cmd/AdipKharis. Aplikasi dijalankan dari folder TA_KOIN/web dengan perintah python server.py. Bagian program yang menghitung total dan memeriksa lingkaran panduan adalah sebagai berikut:')
S=open(R+'TA_KOIN/app/app_koin.py').read()
for f in('ringkas','_di_luar_lingkaran'):
    m=re.search(rf'^def {f}\(.*?(?=\n\n\n)',S,re.S|re.M).group(0)
    p=w.p(); ind(p,AL.LEFT,False); p.paragraph_format.space_after=Pt(10)
    for i,l in enumerate(m.split('\n')):
        r=p.add_run(l); r.font.name='Courier New'; r.font.size=Pt(8.5)
        if i<m.count('\n'): r.add_break()
judul(w,'Lampiran 3. Dokumentasi Pengujian',2)
w.p('Hasil pembacaan semua foto uji ditunjukkan pada gambar berikut. Nilai di bawah foto adalah total dari aplikasi.')
for i,(f,cm,t) in enumerate([('lampA.jpg',14,'Hasil pembacaan foto kelompok A'),('lampB1.jpg',14,'Hasil pembacaan foto kelompok B nomor 1 sampai 8'),('lampB2.jpg',14,'Hasil pembacaan foto kelompok B nomor 9 sampai 15'),('cm_kedua.png',13,'Confusion matrix model kedua (E1) pada foto uji asli')],1): gambar(w,f,cm); ket(w,'Gambar','L',i,t)
q=w.p('[Tempel di sini: foto kegiatan pengujian dengan laptop dan ponsel]',kuning=True); ind(q); ket(w,'Gambar','L',5,'Kegiatan pengujian aplikasi',True)
# ---- daftar isi, gambar, tabel
def hyper(tmpl,t,nm):
    h=copy.deepcopy(tmpl); h.set(qn('w:anchor'),nm); x=list(h.iter(qn('w:t'))); x[0].text=t; x[-1].text=str(hal.get(nm,'?')); [setattr(e,'text',f' PAGEREF {nm} \\h ') for e in h.iter(qn('w:instrText'))]; return h
last=P[57]._p; tmpl=last.find(qn('w:hyperlink')); endr=last.findall(qn('w:r'))[-1]
def ent(lv,t,nm): p=OE('w:p'); pp=OE('w:pPr'); st=OE('w:pStyle'); st.set(qn('w:val'),lv); pp.append(st); p.append(pp); p.append(hyper(tmpl,t,nm)); return p
for lv,t,nm in toc[:nt0]: last.addprevious(ent(f'TOC{lv}',t,nm))
cur=last
for lv,t,nm in toc[nt0:]: e=ent(f'TOC{lv}',t,nm); cur.addnext(e); cur=e
last.remove(endr); cur.append(endr)
ur=lambda a:sorted(a,key=lambda x:(x[0]=='L',x[0],x[1]))
for i,a,semua in((59,gb,gb),(62,tb,tb)):
    f=P[i]._p; n=2 if i==59 else 5
    if i==62: a=[(m.group(1),int(m.group(2)),P[j].text.split('\t')[0],P[j]._p.find('.//'+qn('w:hyperlink')).get(qn('w:anchor'))) for j in range(62,67) for m in [re.match(r'Tabel (\d)\.(\d)',P[j].text)]]+tb; semua=a
    a=ur(a); tm=f.find(qn('w:hyperlink')); er=P[i+n-1]._p.findall(qn('w:r'))[-1]; f.replace(tm,hyper(tm,a[0][2],a[0][3])); cur=f
    for j in range(i+1,i+n): P[j]._p.getparent().remove(P[j]._p)
    for _,_,t,nm in a[1:]: e=ent('TableofFigures',t,nm); cur.addnext(e); cur=e
    cur.append(er); semua_=a
    if i==59: GA=a
    else: TA=a
# perbarui halaman semua entri lama
for h in body.iter(qn('w:hyperlink')):
    nm=h.get(qn('w:anchor'))
    if nm and nm in hal and h.find('.//'+qn('w:instrText')) is not None: list(h.iter(qn('w:t')))[-1].text=str(hal[nm])
d.save(OUT)
ent_=[(h.get(qn('w:anchor')),''.join(t.text for t in list(h.iter(qn('w:t')))[:-1])) for h in body.iter(qn('w:hyperlink')) if h.get(qn('w:anchor')) and h.find('.//'+qn('w:instrText')) is not None]
json.dump(ent_,open('entri.json','w'))
