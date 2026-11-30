"""Indigo Stays photos (owner's own, from the indigo-stays.com repo) -> WebP 1600/800.
Names are prefixed "indigo-" and registered in images-manifest.json so build.py can use them
like any other image. Called by images.py and by build.py (idempotent)."""
import os, json
from PIL import Image, ImageOps
SRC='/home/claude/indigo-stays-site/images'
OUT='/home/claude/hotelmac-site/images'
MANIFEST='/home/claude/hm-build/images-manifest.json'
PICKS={'indigo-vineyard':'indigo-vineyard.jpg','indigo-farmhouse-view':'farmhouse-view.jpg','indigo-aerial':'indigo-aerial.jpg'}
def ensure(manifest=None, save=True):
    man=manifest if manifest is not None else json.load(open(MANIFEST))
    os.makedirs(OUT,exist_ok=True); changed=False
    for slug,fn in PICKS.items():
        ent=man.get(slug)
        ok=ent and all(os.path.exists(os.path.join(OUT,v[0])) for v in ent['variants'].values())
        if ok: continue
        im=ImageOps.exif_transpose(Image.open(os.path.join(SRC,fn))).convert('RGB'); w,h=im.size
        ent={'src':'indigo-stays-site/images/'+fn,'variants':{}}
        for tw in (1600,800):
            nw=min(w,tw); nh=round(h*nw/w)
            o=im if nw==w else im.resize((nw,nh),Image.LANCZOS)
            name=f'{slug}-{tw}.webp'
            o.save(os.path.join(OUT,name),'WEBP',quality=80,method=6)
            ent['variants'][str(tw)]=[name,nw,nh]
        ent['orig']=[w,h]; ent['lowres']=False
        man[slug]=ent; changed=True
    if changed and save and manifest is None: json.dump(man,open(MANIFEST,'w'),indent=1)
    return man
if __name__=='__main__': ensure(); print('ok')
