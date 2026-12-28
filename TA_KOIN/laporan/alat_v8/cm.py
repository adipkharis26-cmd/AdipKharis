from PIL import Image,ImageDraw,ImageFont
f=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf',s)
def cm(M,k,out):
    n=len(k);s=190;x0=330;y0=30;W=x0+s*n+30;H=y0+s*n+170;im=Image.new('RGB',(W,H),'white');d=ImageDraw.Draw(im);mx=max(map(max,M))
    for r in range(n):
        for c in range(n):
            v=M[r][c];t=v/mx;col=tuple(int(255+(b-255)*t) for b in(8,48,107));b=[x0+c*s,y0+r*s,x0+c*s+s,y0+r*s+s];d.rectangle(b,fill=col,outline=(150,150,150),width=2)
            d.text((b[0]+s/2,b[1]+s/2),str(v),font=f(64),fill='white' if t>.5 else 'black',anchor='mm')
        d.text((x0-14,y0+r*s+s/2),k[r],font=f(42),fill='black',anchor='rm');d.text((x0+r*s+s/2,y0+s*n+14),k[r],font=f(38),fill='black',anchor='ma')
    d.text((x0+s*n/2,H-58),'Kelas sebenarnya',font=f(48),fill='black',anchor='ma')
    q=Image.new('RGB',(420,60),'white');ImageDraw.Draw(q).text((210,4),'Hasil prediksi',font=f(48),fill='black',anchor='ma');im.paste(q.rotate(90,expand=True),(10,int(y0+s*n/2-210)));im.save(out)
cm([[7,0,2,0,0,1],[0,5,0,0,0,1],[0]*6,[0,3,5,8,0,1],[0,0,1,0,8,0],[0]*6],['rp100','rp1000','rp200','rp500','sisi_garuda','latar'],'gb4/cm_utama.png')
cm([[5,0,6,0,4],[0,8,0,0,1],[0,0,9,0,7],[2,0,1,8,1],[0]*5],['rp100','rp1000','rp200','rp500','latar'],'gb4/cm_kedua.png')
