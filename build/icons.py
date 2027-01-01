"""Generate favicon set from the site's brand colours (indigo #1d2347, brass #b8903a, cream #faf4e4).
Run by build.py. Output goes to site/. If the serif font is missing and files already exist, keeps them."""
import os
from PIL import Image, ImageDraw, ImageFont
INDIGO=(29,35,71); BRASS=(184,144,58); CREAM=(250,244,228)
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
SVG='''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="12" fill="#1d2347"/><rect x="6" y="50" width="52" height="4" rx="2" fill="#b8903a"/><text x="32" y="43" text-anchor="middle" font-family="Georgia,'DejaVu Serif',serif" font-size="38" font-weight="700" fill="#faf4e4">M</text></svg>
'''
def draw(size):
    s=size*4; im=Image.new('RGBA',(s,s),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,s-1,s-1],radius=int(s*0.19),fill=INDIGO)
    d.rounded_rectangle([int(s*.094),int(s*.78),int(s*.906),int(s*.844)],radius=int(s*.03),fill=BRASS)
    f=ImageFont.truetype(FONT,int(s*.6)); d.text((s/2,int(s*.66)),'M',font=f,fill=CREAM,anchor='ms')
    return im.resize((size,size),Image.LANCZOS)
def make(out):
    open(out+'/favicon.svg','w').write(SVG)
    if not os.path.exists(FONT) and os.path.exists(out+'/apple-touch-icon.png'): return
    draw(32).save(out+'/favicon-32.png'); draw(180).save(out+'/apple-touch-icon.png')
    draw(48).save(out+'/favicon.ico',sizes=[(16,16),(32,32),(48,48)])
