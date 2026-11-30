# Pratinjau tampil banner di TV/desktop/tablet/HP + foto profil: python3 preview.py
from PIL import Image, ImageDraw, ImageFont
B=Image.open('banner_ibrah_kita_2560x1440.png').convert('RGB');L=Image.open('logo_ibrah_kita_800.png').convert('RGB')
W=1320;P=Image.new('RGB',(W,1700),(28,24,22));d=ImageDraw.Draw(P)
f=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf',22);y=14
def put(img,label):
    global y
    d.text((20,y),label,fill=(255,214,92),font=f);y+=32;P.paste(img,((W-img.width)//2,y));y+=img.height+22
put(B.resize((1280,720)),'TV (seluruh gambar 2560x1440)')
put(B.crop((0,508,2560,932)).resize((1280,212)),'Desktop (2560x423 di tengah)')
put(B.crop((352,508,2208,932)).resize((928,212)),'Tablet (1855x423)')
put(B.crop((507,508,2053,932)).resize((773,212)),'HP (1546x423 = area aman)')
d.text((20,y),'Foto profil (bulat): 160 / 98 / 48 px',fill=(255,214,92),font=f);y+=32;x=20
for s in (160,98,48):
    im=L.resize((s,s));m=Image.new('L',(s,s),0);ImageDraw.Draw(m).ellipse((0,0,s-1,s-1),fill=255);P.paste(im,(x,y),m);x+=s+24
P.crop((0,0,W,y+180)).save('preview_perangkat.png')
