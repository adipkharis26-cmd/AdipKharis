import json,os
from PIL import Image,ImageDraw,ImageFont,ImageOps
R='/home/user/AdipKharis/'; F='/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf'; ft=lambda s:ImageFont.truetype(F,s)
box=lambda n:json.load(open('rf/'+n+'.json'))['annotation']['boxes'][0]
os.makedirs('gb4',exist_ok=True)
# contoh per kelas
S=[('R100-01_A_03','rp100','Rp100, sisi nominal'),('R200-01_A_03','rp200','Rp200, sisi nominal'),('R500-01_A_03','rp500','Rp500, sisi nominal'),('R1000-01_A_03','rp1000','Rp1000'),('R100-01_G_03','sisi_garuda','Rp100, sisi Garuda'),('R200-01_G_03','sisi_garuda','Rp200, sisi Garuda'),('R500-08_G_03','sisi_garuda','Rp500, sisi Garuda')]
c=Image.new('RGB',(4*420+60,2*520),'white'); d=ImageDraw.Draw(c)
for i,(n,k,t) in enumerate(S):
    im=Image.open(f'rf/{n}.jpg').convert('RGB'); b=box(n+'.jpg'); h=max(b['width'],b['height'])*.75
    cr=im.crop([int(b['x']-h),int(b['y']-h),int(b['x']+h),int(b['y']+h)]).resize((410,410),Image.LANCZOS)
    r,q=divmod(i,4); x=10+q*430+(215 if r else 0); y=r*520; c.paste(cr,(x,y+5)); assert b['label']==k,(n,b['label'])
    d.text((x+205,y+420),k,font=ft(36),fill='black',anchor='ma'); d.text((x+205,y+462),t,font=ft(32),fill='black',anchor='ma')
c.save('gb4/contoh_kelas.png')
# contoh anotasi
A=['R100-01_A_03','R500-08_G_03','R1000-01_A_03']; ims=[]
for n in A:
    im=Image.open(f'rf/{n}.jpg').convert('RGB'); b=box(n+'.jpg'); dr=ImageDraw.Draw(im); w=max(im.size)//250
    p=[b['x']-b['width']/2,b['y']-b['height']/2,b['x']+b['width']/2,b['y']+b['height']/2]; dr.rectangle(p,outline=(230,0,0),width=w)
    f=ft(max(im.size)//28); dr.text((p[0],p[1]-6),b['label'],font=f,fill=(200,0,0),anchor='lb'); sx=b['width']*3.2; sy=sx*.72; cx=min(max(b['x'],sx/2),im.width-sx/2); cy=min(max(b['y'],sy/2),im.height-sy/2); im=im.crop([int(cx-sx/2),int(cy-sy/2),int(cx+sx/2),int(cy+sy/2)]); ims.append(im.resize((int(im.width*620/im.height),620)) if im.height>im.width else im.resize((900,int(im.height*900/im.width)))); print(n,im.size)
H=max(i.height for i in ims); c=Image.new('RGB',(sum(i.width+14 for i in ims)-14,H),'white'); o=0
for i in ims: c.paste(i,(o,(H-i.height)//2)); o+=i.width+14
c.save('gb4/contoh_anotasi.png')
# hasil deteksi
U=json.load(open('uji15.json')); N={'rp100':'Rp100','rp200':'Rp200','rp500':'Rp500','rp1000':'Rp1000','sisi_garuda':'Garuda'}
rp=lambda v:'Rp'+f'{v:,}'.replace(',','.')
def gbr(k,mode='tanpa',W=420,H=750,judul=None,jarak=4):
    fn=R+('UJI DATA SET/'+k[1:] if k[0]=='L' else 'UJI FOTO BARU/'+k); im=ImageOps.exif_transpose(Image.open(fn)).convert('RGB'); u=U[k][mode]; s=min(W/im.width,H/im.height); ox,oy=int((W-im.width*s)//2),int((H-im.height*s)//2)
    c=Image.new('RGB',(W,H+78),'white'); c.paste(im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS),(ox,oy)); d=ImageDraw.Draw(c)
    for x in u['koin']:
        b=[ox+x['box'][0]*s,oy+x['box'][1]*s,ox+x['box'][2]*s,oy+x['box'][3]*s]; w=(0,130,0) if x['status']=='hitung' else (120,120,120)
        d.rectangle(b,outline=w,width=4); t=N[x['nama']]+f" {x['conf']:.2f}".replace('.',',')+('' if x['status']=='hitung' else ' (ragu)')
        f=ft(25); tw=d.textlength(t,font=f); X=min(max(b[0],2),W-tw-4); Y=b[1]-28 if b[1]>30 else b[3]+2
        d.rectangle([X-2,Y,X+tw+2,Y+27],fill=w); d.text((X,Y),t,font=f,fill='white')
    ok=u['total']==U[k]['benar']
    d.text((W/2,H+4),judul or ('Foto '+k.replace('L','').split('.')[0].lstrip('0')),font=ft(29),fill='black',anchor='ma')
    d.text((W/2,H+38),f"{rp(u['total'])} ({'benar' if ok else 'salah, seharusnya '+rp(U[k]['benar'])})",font=ft(27 if ok else 25),fill='black' if ok else (190,0,0),anchor='ma'); return c
def grid(L,kol,out):
    w=L[0].width+12;h=max(i.height for i in L)+10; b=-(-len(L)//kol); c=Image.new('RGB',(w*kol,h*b),'white')
    for i,x in enumerate(L): c.paste(x,((i%kol)*w+(( kol-len(L)%kol)*w//2 if len(L)%kol and i//kol==b-1 else 0),(i//kol)*h))
    c.save(out,quality=88); print(out,c.size)
B=[f'{i:02d}.jpg' for i in range(1,16)]; L=[f'L{i}.jpeg' for i in range(1,12)]
print(Image.open(R+'UJI DATA SET/1.jpeg').size)
grid([gbr(k) for k in B[:8]],4,'gb4/lampB1.jpg'); grid([gbr(k) for k in B[8:]],4,'gb4/lampB2.jpg')
a=Image.open(R+'UJI DATA SET/1.jpeg').size; HA=int(420*a[1]/a[0]); grid([gbr(k,H=min(HA,750)) for k in L],4,'gb4/lampA.jpg')
grid([gbr(k) for k in('05.jpg','09.jpg','12.jpg','15.jpg')],4,'gb4/benar.jpg')
grid([gbr(k) for k in('01.jpg','06.jpg','13.jpg','14.jpg')],4,'gb4/salah.jpg')
