#!/usr/bin/env python3
"""Dibuja la identidad de relleno: dos personajes, un cliente, logo y dos fotos. Sirve para probar el sistema antes de tener la identidad real.
 identidad_de_ejemplo.py CARPETA [clave1 clave2 clave_cliente] [NOMBRE]"""
import sys,os
from PIL import Image,ImageDraw,ImageFont
def sticker(color,gesto,pelo):
    s=1024;im=Image.new('RGBA',(s,s),(0,0,0,0));d=ImageDraw.Draw(im);d.ellipse((60,60,964,964),fill='white');d.ellipse((96,96,928,928),fill=color);d.pieslice((96,96,928,928),200,340,fill=pelo);d.ellipse((196,240,828,872),fill='#F6D3B0')
    t='#22252B';y=500
    for x in(390,634):
        if gesto=='guino' and x>500 or gesto=='riendo': d.arc((x-52,y-30,x+52,y+50),190,350,fill=t,width=22)
        else:
            r=58 if gesto=='sorpresa' else 40;d.ellipse((x-r,y-r,x+r,y+r),fill=t);d.ellipse((x-r//2,y-r//2-8,x-r//2+20,y-r//2+12),fill='white')
    if gesto=='duda': d.line((330,410,450,430),fill=t,width=20);d.line((574,390,694,360),fill=t,width=20)
    b=(400,590,624,740)
    if gesto in('feliz','guino'): d.arc(b,20,160,fill=t,width=24)
    elif gesto=='riendo': d.chord(b,0,180,fill='#8B1E2D')
    elif gesto=='sorpresa': d.ellipse((462,630,562,750),fill='#8B1E2D')
    elif gesto=='triste': d.arc((400,680,624,820),200,340,fill=t,width=24)
    else: d.line((430,690,594,690 if gesto=='neutral' else 660),fill=t,width=24)
    return im.resize((512,512),Image.LANCZOS)
def letra(n):
    try: return ImageFont.load_default(n)
    except TypeError: return ImageFont.load_default()
def main(o,claves,nombre):
    os.makedirs(o+'/stickers',exist_ok=True);os.makedirs(o+'/fotos',exist_ok=True)
    for k,c,p in zip(claves,('#1F7A5C','#E08A1E','#8A94A6'),('#4A2E22','#2B2B33','#C9CED6')):
        for g in('neutral','feliz','riendo','sorpresa','duda','guino','triste'): sticker(c,g,p).save(f'{o}/stickers/{k}_{g}.webp',quality=90)
    for f,c in(('logo.webp','#17212B'),('logo_dark.webp','#FFFFFF')):
        im=Image.new('RGBA',(900,240),(0,0,0,0));ImageDraw.Draw(im).text((450,120),nombre,font=letra(130),fill=c,anchor='mm');im.save(f'{o}/{f}')
    for f,c in(('utiles.jpg','#D9E4DD'),('paquetes.jpg','#F3E3C8')):
        im=Image.new('RGB',(1000,1000),c);d=ImageDraw.Draw(im)
        for i,k in enumerate(('#1F7A5C','#E08A1E','#B23A5A')): d.rounded_rectangle((120+i*270,360-i*60,340+i*270,760),30,fill=k)
        d.text((500,880),'Foto de ejemplo',font=letra(60),fill='#17212B',anchor='mm');im.save(f'{o}/fotos/{f}',quality=88)
if __name__=='__main__':
    a=sys.argv[1:]
    if not a: print(__doc__)
    else: main(a[0],a[1:4] if len(a)>3 else ['luz','teo','don_carlos'],a[4] if len(a)>4 else 'Marca Demo')
