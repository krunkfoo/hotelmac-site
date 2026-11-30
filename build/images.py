import os, re, json
from PIL import Image, ImageOps
SRC='/home/claude/hm-crawl/www.thehotelmac.com/wp-content/uploads'
OUT='/home/claude/hotelmac-site/images'
# pick sources: full-size where exists; else best thumbnail
files={}
for r,d,f in os.walk(SRC):
    for x in f:
        if x.endswith('.jpg'): files[x]=os.path.join(r,x)
def slug(n):
    n=re.sub(r'\.jpg$','',n); n=re.sub(r'-e\d{10,}','',n)
    return re.sub(r'[^a-z0-9]+','-',n.lower()).strip('-')
chosen={}
for n,p in files.items():
    m=re.match(r'(.*)-(\d+)x(\d+)\.jpg$',n)
    if m:
        base=m.group(1)+'.jpg'; w=int(m.group(2))
        if base in files: continue          # full exists
        if w==190: continue                  # tiny thumbs
        # keep biggest thumb for this base
        key=base
        if key not in chosen or Image.open(p).size[0]>Image.open(chosen[key]).size[0]: chosen[key]=p
    else: chosen[n]=p
chosen.pop('coventry.jpg',None)  # 300x225 duplicate thumb
manifest={}
for n,p in sorted(chosen.items()):
    im=ImageOps.exif_transpose(Image.open(p)).convert('RGB')
    s=slug(n); w,h=im.size; ent={'src':os.path.relpath(p,SRC),'variants':{}}
    for tw in (1600,800):
        if tw==1600 and w<=800: continue
        nw=min(w,tw); nh=round(h*nw/w)
        o=im if nw==w else im.resize((nw,nh),Image.LANCZOS)
        fn=f'{s}-{tw}.webp'
        o.save(os.path.join(OUT,fn),'WEBP',quality=80,method=6)
        ent['variants'][tw]=[fn,nw,nh]
    ent['orig']=[w,h]; ent['lowres']= w<800
    manifest[s]=ent
import sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import indigo_images; indigo_images.ensure(manifest)
json.dump(manifest,open('/home/claude/hm-build/images-manifest.json','w'),indent=1)
print(len(manifest))
