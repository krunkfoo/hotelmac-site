import json, os, re, html, shutil
ROOT='/home/claude/hotelmac-site'
MAN=json.load(open('/home/claude/hm-build/images-manifest.json'))
DOMAIN='https://www.thehotelmac.com'
BOOK='https://www.onressystems.com/reservations/?property=The-Hotel-Mac'
PHONE='(510) 253-5088'; TEL='tel:+15102535088'; SMS='sms:+15102535088'; EMAIL='info@thehotelmac.com'
BV_PHONE='(510) 292-5991'; BV_TEL='tel:+15102925991'
SITE='The Hotel Mac &amp; Suites'; SITE_T='The Hotel Mac & Suites'
VERIFY=[]; REWRITES=[]; USED=set(); PAGES=[]  # PAGES: (path,lastmod)
def esc(s): return html.escape(s,quote=True)
def verify(page,msg):
    VERIFY.append((page,msg)); return f'<!-- VERIFY: {msg.replace("--","- -")} -->'

# ---------- link helpers ----------
def book(text='Check availability',loc='page',cls='btn'):
    return f'<a class="{cls}" href="{BOOK}" data-track="booking_click" data-loc="{loc}">{text}</a>'
def call(text=PHONE,loc='page',cls=''):
    c=f' class="{cls}"' if cls else ''
    return f'<a{c} href="{TEL}" data-track="call_click" data-loc="{loc}">{text}</a>'
def text_(text='text',loc='page',cls=''):
    c=f' class="{cls}"' if cls else ''
    return f'<a{c} href="{SMS}" data-track="text_click" data-loc="{loc}">{text}</a>'
def mail(text=EMAIL,loc='page',cls=''):
    c=f' class="{cls}"' if cls else ''
    return f'<a{c} href="mailto:{EMAIL}" data-track="email_click" data-loc="{loc}">{text}</a>'
def contactline(loc='page'):
    return f'Call {call(PHONE,loc)} or {text_("text the same number",loc)}, or email {mail(EMAIL,loc)}.'

# ---------- images ----------
def img(slug,alt,sizes='(min-width:900px) 380px, 92vw',eager=False,cls=''):
    USED.add(slug); e=MAN[slug]; v=e['variants']
    small=v.get('800'); big=v.get('1600')
    f,w,h=small
    srcset=''
    if big and big[1]>small[1]: srcset=f' srcset="/images/{small[0]} {small[1]}w, /images/{big[0]} {big[1]}w" sizes="{sizes}"'
    loading='eager" fetchpriority="high' if eager else 'lazy'
    c=f' class="{cls}"' if cls else ''
    return f'<img{c} src="/images/{f}"{srcset} width="{w}" height="{h}" alt="{esc(alt)}" loading="{loading}" decoding="async">'
def best(slug):
    v=MAN[slug]['variants']; return v.get('1600') or v['800']

ALT={
'hotel-mac-blue-sky':'The Hotel Mac rooftop sign on the red brick building against a blue sky',
'the-hotel-mac':'Hotel Mac sign above the red brick facade',
'carriagehouseexterior':'Exterior of the Carriage House building with trees in front',
'bar-10':'Painted Hotel Mac sign on the brick wall, with ivy climbing up',
'bar-7':'Lit restaurant windows on the main floor seen from the street',
'bar-21':'Wood back bar with bottles and hanging lamps',
'bar':'Wine cellar room with a set table beside racks of wine',
'bar-2':'The bar on the main floor, with bar seating',
'roombellows-1':'Living room of the Bellows Suite with a fireplace and built-in bookshelves',
'roombellows-2':'Bellows Suite living room with a doorway to the sleeping area',
'roombellows-3':'Sofa, coffee table and fireplace in the Bellows Suite',
'roombellows':'Sofa, armchair and coffee table in the Bellows Suite living room',
'roombellows1':'Bellows Suite living area reflected in a mirror',
'roombellows3':'Bathroom with tub and floral curtain in the Bellows Suite',
'bellows-king':'King bed with a floral quilt in the Bellows Suite',
'roomhmswanderer-1':'Fireplace and armoire beside the bed in the HMS Wanderer',
'roomhmswanderer':'Plaid bedding and fireplace in the HMS Wanderer',
'roomhmswanderer1':'Queen bed with plaid bedding and a leather armchair in the HMS Wanderer',
'roomhmswanderer2':'Bathroom with tub and blue curtain in the HMS Wanderer',
'roomcountrygarden':'Fireplace and armchair in the Country Garden',
'roomcountrygarden-1':'Queen bed with striped bedding in the Country Garden',
'roomcountrygarden1':'Country Garden bedroom with armchair and queen bed',
'roomcountrygarden2':'Sitting area with fireplace and shelving in the Country Garden',
'roomcountrygarden3':'Bathroom with tub and patterned curtain in the Country Garden',
'coventry-bed':'Queen bed with patterned bedding in the Coventry',
'roomcoventry-1':'Bathroom with tub and blue curtain in the Coventry',
'roomhighcliff1':'Queen bed and armchair under an arched window in the Highcliff',
'roomhighcliff':'Armoire and armchair in the Highcliff',
'roomhighcliff-1':'Bathroom with tub and arched mirror in the Highcliff',
'roomhighcliff2':'Bathroom sink and tub in the Highcliff',
'roomraffles':'Queen bed, desk and armchair in the Raffles',
'roomtallyho2':'Living area with sofa and built-in shelves in the Tally Ho Suite',
'roomannexone-3':'King bed and wooden room divider in Annex Suite 201',
'roomannexone':'Sitting area with sofa in Annex Suite 201',
'roomannexone1':'Bed behind the ornate room divider in Annex Suite 201',
'roomannexone7':'Small dining table and kitchenette area in Annex Suite 201',
'roomannexone2':'Sofa and small dining area in Annex Suite 201',
'roomannexone4':'Bathroom with glass shower door in Annex Suite 201',
'roomannexone6':'Bed under the wood-paneled ceiling in Annex Suite 201',
'roomannexone-5':'Bed with upholstered headboard in Annex Suite 201',
'roomannextwo1':'Queen bed and armchair in Annex 202',
'roomannexthree1':'Bed, television and wardrobe in Annex 203',
'carriage101-1':'Bedroom area with desk and dresser in Carriage House 101',
'roomcarriagehouse102-3':'Studio with kitchen and shower beyond, Carriage House 102',
'carriage103-6':'Queen bed with plaid bedding in Carriage House 103',
'carriage104-5':'Bathroom with glass shower in Carriage House 104',
'roomcarriagehouse105-3':'Living area with sofa and kitchen appliances in Carriage House Suite 105',
}

# ---------- rooms ----------
COMMON_TAIL=['Wi-Fi','Cable TV','Free parking']
ROOMS=[
 dict(slug='the-bellows-suite',num='301',name='The Bellows Suite',short='Bellows Suite',bld='historic',sleeps=4,bed='King bed',
  summary='Separate sleeping area with a king bed that can close off with pocket doors. Living room with sofa bed and fireplace.',
  desc=['The Bellows Suite sleeps four. The king bed can be separated from the living area with pocket doors, and the living room has a sofa bed and a fireplace.','The full bath has a bathtub and shower.'],
  facts=['2-room suite','King bed (pocket doors to the living area)','Living room with sofa bed','Fireplace','Full bath with bathtub and shower','Mini-fridge','Microwave','Keurig','Safe for valuables','Luxurious robes','Wi-Fi','Cable TV','Free parking'],
  imgs=['roombellows-1','roombellows-2','roombellows-3','roombellows','roombellows1','roombellows3','bellows-king'],card='roombellows-1'),
 dict(slug='the-hms-wanderer',num='302',name='The HMS Wanderer',short='HMS Wanderer',bld='historic',sleeps=2,bed='Queen bed',
  summary='Queen bed and a sitting area next to a decorative fireplace. Full bath with bathtub and shower.',
  desc=['The HMS Wanderer sleeps two, with a queen bed and a sitting area next to a fireplace that is decorative only.','The full bath has a bathtub and shower.'],
  facts=['Queen bed','Sitting area','Decorative fireplace (not working)','Full bath with bathtub and shower','Mini-fridge','Keurig','Safe for valuables','Luxurious robes','Wi-Fi','Cable TV','Free parking'],
  imgs=['roomhmswanderer-1','roomhmswanderer','roomhmswanderer1','roomhmswanderer2'],card='roomhmswanderer1'),
 dict(slug='the-country-garden',num='303',name='The Country Garden',short='Country Garden',bld='historic',sleeps=2,bed='Queen bed',
  summary='Queen bed and a sitting area next to a working fireplace. Full bath with bathtub and shower.',
  desc=['The Country Garden sleeps two, with a queen bed and a sitting area next to the fireplace.','The full bath has a bathtub and shower.'],
  facts=['Queen bed','Sitting area','Working fireplace','Full bath with bathtub and shower','Mini-fridge','Keurig','Safe for valuables','Luxurious robes','Wi-Fi','Cable TV','Free parking'],
  imgs=['roomcountrygarden','roomcountrygarden-1','roomcountrygarden1','roomcountrygarden2','roomcountrygarden3'],card='roomcountrygarden1'),
 dict(slug='the-coventry',num='304',name='The Coventry',short='Coventry',bld='historic',sleeps=2,bed='Queen bed',
  summary='Queen bed and a sitting area next to a vaulted window. Full bath with bathtub and shower.',
  desc=['The Coventry sleeps two, with a queen bed and a sitting area next to a vaulted window.','The full bath has a bathtub and shower, and there is a small desk area.'],
  facts=['Queen bed','Sitting area by a vaulted window','Small desk area','Full bath with bathtub and shower','Mini-fridge','Keurig','Safe for valuables','Luxurious robes','Wi-Fi','Cable TV','Free parking'],
  imgs=['coventry-bed','roomcoventry-1'],card='roomcoventry-1',portrait=['coventry-bed']),
 dict(slug='the-highcliff',num='305',name='The Highcliff',short='Highcliff',bld='historic',sleeps=2,bed='Queen bed',
  summary='Queen bed and a sitting area next to a vaulted window. Full bath with bathtub and shower.',
  desc=['The Highcliff sleeps two, with a queen bed and a sitting area next to a vaulted window.','The full bath has a bathtub and shower.'],
  facts=['Queen bed','Sitting area by a vaulted window','Full bath with bathtub and shower','Mini-fridge','Keurig','Safe for valuables','Luxurious robes','Wi-Fi','Cable TV','Free parking'],
  imgs=['roomhighcliff1','roomhighcliff','roomhighcliff-1','roomhighcliff2'],card='roomhighcliff1'),
 dict(slug='the-raffles',num='306',name='The Raffles',short='Raffles',bld='historic',sleeps=2,bed='Queen bed',
  summary='Queen bed, a sitting area by a vaulted window and an office area with a desk.',
  desc=['The Raffles sleeps two, with a queen bed and a sitting area next to a vaulted window.','There is an office area with a desk, which suits a work trip, and a full bath with bathtub and shower.'],
  facts=['Queen bed','Sitting area by a vaulted window','Office area with desk','Full bath with bathtub and shower','Mini-fridge','Keurig','Safe for valuables','Luxurious robes','Wi-Fi','Cable TV','Free parking'],
  imgs=['roomraffles'],card='roomraffles'),
 dict(slug='the-tally-ho-suite',num='307',name='The Tally Ho Suite',short='Tally Ho Suite',bld='historic',sleeps=4,bed='King bed',
  summary='Separate sleeping area with a king bed, living room with sofa bed, small office area and a Jacuzzi tub.',
  desc=['The Tally Ho Suite sleeps four. The king bed can be separated from the living area with pocket doors, and the living room has a sofa bed. There is also a small office area with a desk.','The full bath has a Jacuzzi bathtub and a large separate glass shower.'],
  facts=['2-room suite','King bed (pocket doors to the living area)','Living room with sofa bed','Small office area with desk','Jacuzzi tub and large separate glass shower','Mini-fridge','Microwave','Keurig','Safe for valuables','Luxurious robes','Wi-Fi','Cable TV','Free parking'],
  imgs=['roomtallyho2'],card='roomtallyho2'),
 dict(slug='annex-one',num='201',name='Annex Suite 201',short='Annex Suite 201',bld='annex',sleeps=4,bed='King bed',
  summary='King bed behind an ornate room divider, living area with sofa bed, small dining area and kitchenette.',
  desc=['Annex Suite 201 sleeps four. The king bed is separated from the living area by an ornate room divider. The living area has a sofa bed, and a small dining area sits next to the kitchenette.','The bathroom has an oversized shower.'],
  facts=['2-room suite','King bed (ornate room divider)','Living area with sofa bed','Small dining area and kitchenette','Bathroom with oversized shower','Mini-fridge','Microwave','Keurig','Luxurious robes','Wi-Fi','Cable TV','Free parking'],
  imgs=['roomannexone-3','roomannexone','roomannexone1','roomannexone7','roomannexone2','roomannexone4','roomannexone6','roomannexone-5'],card='roomannexone-3',portrait=['roomannexone2','roomannexone4','roomannexone6','roomannexone-5'],
  vfy='Annex 201: old site says both "Outdoor Patio" and "Rooftop Deck", and lists both a glass/oversized shower and a full bath with tub. Outdoor space and bathroom details left out of the copy until confirmed.'),
 dict(slug='annex-two',num='202',name='Annex 202',short='Annex 202',bld='annex',sleeps=2,bed='Queen bed',
  summary='Queen bed with a sitting area and a small desk area. Bathroom with glass shower.',
  desc=['Annex 202 sleeps two, with a queen bed, a sitting area and a small desk area.','The bathroom has a glass shower.'],
  facts=['Queen bed','Sitting area','Small desk area','Bathroom with glass shower','Mini-fridge','Keurig','Safe for valuables','Luxurious robes','Wi-Fi','Cable TV','Free parking'],
  imgs=['roomannextwo1'],card='roomannextwo1',
  vfy='Annex 202: the old rooms page says "oversized shower", the room page says "glass shower". Used "glass shower"; confirm.'),
 dict(slug='annex-three',num='203',name='Annex 203',short='Annex 203',bld='annex',sleeps=2,bed='Queen bed',
  summary='Queen bed with a sitting area and a small desk area. Bathroom with glass shower.',
  desc=['Annex 203 sleeps two, with a queen bed, a sitting area and a small desk area.','The bathroom has a glass shower.'],
  facts=['Queen bed','Sitting area','Small desk area','Bathroom with glass shower','Mini-fridge','Keurig','Safe for valuables','Luxurious robes','Wi-Fi','Cable TV','Free parking'],
  imgs=['roomannexthree1'],card='roomannexthree1',
  vfy='Annex 203: same shower wording conflict as Annex 202 (oversized vs glass). Used "glass shower"; confirm.'),
 dict(slug='the-carriage-house-101',num='101',name='Carriage House 101',short='Carriage House 101',bld='carriage',sleeps=2,bed='Queen bed',
  summary='Full studio with a queen bed, kitchen, dining area and a small office area with desk.',
  desc=['Carriage House 101 is set up like a modern studio apartment and sleeps two. It has a queen bed, a dining area, a kitchen with all kitchenware included, and a small office area with a desk.','The bathroom has a glass shower. The studio suits extended stays.'],
  facts=['Full studio','Queen bed','Kitchen (all kitchenware included)','Dining area','Small office area with desk','Bathroom with glass shower','Mini-fridge','Microwave','Keurig','Safe for valuables','Luxurious robes','Wi-Fi','Cable TV','Free parking'],
  imgs=['carriage101-1','carriagehouseexterior'],card='carriage101-1'),
 dict(slug='the-carriage-house-102',num='102',name='Carriage House 102 (ADA)',short='Carriage House 102 (ADA)',bld='carriage',sleeps=2,bed='Queen bed',
  summary='Our ADA room: a full studio with a queen bed, kitchen, dining area and an accessible shower with bench.',
  desc=['Carriage House 102 is our ADA room. It is set up like a modern studio apartment and sleeps two, with a queen bed, a dining area and a kitchen with all kitchenware included.','The bathroom has a handicap-accessible shower with a bench.'],
  facts=['ADA room','Full studio','Queen bed','Kitchen (all kitchenware included)','Dining area','Handicap-accessible shower with bench','Mini-fridge','Microwave','Keurig','Safe for valuables','Luxurious robes','Wi-Fi','Cable TV','Free parking'],
  imgs=['roomcarriagehouse102-3','carriagehouseexterior'],card='roomcarriagehouse102-3',
  vfy='Carriage House 102: old site shows both "Outdoor Patio" and "Rooftop Deck" on some Carriage House rooms; outdoor space left out of the copy. Also confirm ADA features beyond the accessible shower with bench, and service-animal wording (old site: ADA/Service Pet compliant room).'),
 dict(slug='carriage-house-103',num='103',name='Carriage House 103',short='Carriage House 103',bld='carriage',sleeps=2,bed='Queen bed',
  summary='Full studio with a queen bed, kitchen and dining area. Recently renovated bathroom with glass shower.',
  desc=['Carriage House 103 is set up like a modern studio apartment and sleeps two. It has a queen bed, a dining area and a kitchen with all kitchenware included.','The bathroom has a glass shower. The studio suits extended stays.'],
  facts=['Full studio','Queen bed','Kitchen (all kitchenware included)','Dining area','Bathroom with glass shower','Mini-fridge','Microwave','Keurig','Safe for valuables','Luxurious robes','Wi-Fi','Cable TV','Free parking'],
  imgs=['carriage103-6','carriagehouseexterior'],card='carriage103-6',
  vfy='Carriage House 103: old site lists both "Outdoor Patio" and "Rooftop Deck"; outdoor space left out of the copy until confirmed.'),
 dict(slug='carriage-house-104',num='104',name='Carriage House 104',short='Carriage House 104',bld='carriage',sleeps=2,bed='Queen bed',
  summary='Full studio with a queen bed, kitchen, small sitting area and dining area. Glass shower.',
  desc=['Carriage House 104 is set up like a modern studio apartment and sleeps two. It has a queen bed, a sitting area, a dining area and a kitchen with all kitchenware included.','The bathroom has a glass shower. The studio suits extended stays.'],
  facts=['Full studio','Queen bed','Kitchen (all kitchenware included)','Sitting area and dining area','Bathroom with glass shower','Mini-fridge','Microwave','Keurig','Safe for valuables','Luxurious robes','Wi-Fi','Cable TV','Free parking'],
  imgs=['carriage104-5','carriagehouseexterior'],card='carriage104-5'),
 dict(slug='carriage-house-105',num='105',name='Carriage House Suite 105',short='Carriage House Suite 105',bld='carriage',sleeps=4,bed='King bed',
  summary='One-bedroom suite with a king bed, living room with sofa bed, kitchen and a glass shower.',
  desc=['Carriage House Suite 105 is set up like a modern one-bedroom apartment and sleeps four. It has a king bed, a sitting area, a living room with a sofa bed, and a kitchen with all kitchenware included.','The bathroom has a glass shower. The suite suits extended stays.'],
  facts=['1-bedroom suite','King bed','Living room with sofa bed','Kitchen (all kitchenware included)','Bathroom with glass shower','Mini-fridge','Microwave','Keurig','Safe for valuables','Luxurious robes','Wi-Fi','Cable TV','Free parking'],
  imgs=['roomcarriagehouse105-3','carriagehouseexterior'],card='roomcarriagehouse105-3',
  vfy='Carriage House 105: old site lists both "Outdoor Patio" and "Rooftop Deck"; outdoor space left out of the copy until confirmed.'),
]
BLD={
 'historic':dict(key='historic',name='Historic Hotel',addr='10 Cottage Ave',rooms='301-307',blurb='The 1911 red brick building on Washington Ave / Cottage Ave, with the named rooms and an elevator. The restaurant is on the main floor.'),
 'annex':dict(key='annex',name='Annex',addr='36 Railroad Ave',rooms='201-203',blurb='A separate building on Railroad Ave with three rooms, 201 to 203.'),
 'carriage':dict(key='carriage',name='Carriage House',addr='30 Railroad Ave',rooms='101-105',blurb='A separate building on Railroad Ave with studios and a one-bedroom suite, 101 to 105. Room 102 is the ADA room. Dogs are welcome here only.'),
}
for r in ROOMS: r['path']=f'/accommodation/{r["slug"]}/'
def disp(r): return f'{r["name"]}, Room {r["num"]}' if r['bld']=='historic' else r['name']

# ---------- layout ----------
NAV=[('/rooms/','Rooms'),('/about/','About'),('/restaurant/','Restaurant'),('/around-town/','Around Town'),('/gallery/','Gallery'),('/contact-directions/','Contact')]
SEO=[('/hotel-near-chevron-richmond/','Hotel near Chevron, Richmond'),('/extended-stay-richmond-ca/','Extended stay in Richmond, CA'),('/hotel-near-kaiser-richmond/','Hotel near Kaiser, Richmond'),
 ('/group-rooms-east-bay/','Group rooms in the East Bay'),('/historic-hotel-point-richmond/','Historic hotel in Point Richmond'),('/fireplace-rooms-bay-area/','Fireplace rooms'),('/dog-friendly-hotel-point-richmond/','Dog-friendly hotel')]

def header(path):
    links=''
    for h,t in NAV:
        cur=path.startswith(h) or (h=='/rooms/' and path.startswith('/accommodation/'))
        ac=' aria-current="page"' if cur else ''
        links+=f'<a href="{h}"{ac}>{t}</a>'

    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="wrap">
<a class="brand" href="/">The Hotel Mac<small>&amp; Suites &middot; Point Richmond</small></a>
<button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">Menu</button>
<nav class="nav" id="site-nav" aria-label="Main">{links}{book("Check availability","nav")}</nav>
</div></header>'''
def sticky():
    return f'''<div class="sticky-bar" role="region" aria-label="Quick booking">{book("Check availability","sticky","book")}<a href="{TEL}" data-track="call_click" data-loc="sticky">Call</a><a href="{SMS}" data-track="text_click" data-loc="sticky">Text</a></div>'''
def footer():
    seo=''.join(f'<li><a href="{h}">{t}</a></li>' for h,t in SEO)
    nav=''.join(f'<li><a href="{h}">{t}</a></li>' for h,t in [('/rooms/','Rooms & suites')]+NAV[1:])
    return f'''<footer class="site-footer"><div class="wrap">
<div class="fgrid">
<div><div class="fbrand">{SITE}</div><p>10 Cottage Ave<br>Point Richmond, CA 94801</p>
<p>Call or text {call(PHONE,"footer")}<br>{mail(EMAIL,"footer")}</p>
<p>Check-in 3 PM &middot; Check-out 11 AM<br>Self check-in &middot; Non-smoking hotel</p></div>
<div><h2>Explore</h2><ul>{nav}</ul></div>
<div><h2>Plan your stay</h2><ul>{seo}</ul></div>
<div><h2>Book</h2><p>Bookings are made through our secure reservation system.</p><p>{book("Check availability","footer")}</p></div>
</div>
<div class="legal"><p>Part of <a href="https://indigo-stays.com" rel="noopener">Indigo Stays</a>, a small collection of stays in Point Richmond and Sonoma wine country.</p>
<p>BiancoVerde, the restaurant in the Historic Hotel building, is run by a separate business.</p>
<p>&copy; 2026 {SITE}</p></div>
</div></footer>'''

GTM_HEAD="""<script>window.dataLayer = window.dataLayer || []; dataLayer.push({site_version: 'new-2026'});</script>
<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':
new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],
j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
})(window,document,'script','dataLayer','GTM-58499MVM');</script>"""
GTM_BODY='<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=GTM-58499MVM" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>'

def page(path,title,desc,body,og_img='hotel-mac-blue-sky',jsonld=None,preload=None,extra_body_end='',lastmod='2026-11-30',sitemap=True):
    assert len(title)<=60,(path,len(title),title)
    assert len(desc)<=155,(path,len(desc),desc)
    canon=DOMAIN+path
    ogi=best(og_img)[0]; USED.add(og_img)
    ld=''.join(f'<script type="application/ld+json">{json.dumps(j,ensure_ascii=False)}</script>\n' for j in (jsonld or []))
    pl=f'<link rel="preload" as="image" href="/images/{preload}" fetchpriority="high">\n' if preload else ''
    out=f'''<!DOCTYPE html>
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="noindex, nofollow">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{esc(SITE_T)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{DOMAIN}/images/{ogi}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1d2347">
<script>document.documentElement.className='js';</script>
{GTM_HEAD}
{pl}<link rel="stylesheet" href="/styles.css">
{ld}</head>
<body>
{GTM_BODY}
{header(path)}
<main id="main">
{body}
</main>
{footer()}
{sticky()}
{extra_body_end}<script src="/main.js" defer></script>
</body>
</html>
'''
    fp=os.path.join(ROOT,path.lstrip('/'))
    if path.endswith('.html'): fn=fp
    else: os.makedirs(fp,exist_ok=True); fn=os.path.join(fp,'index.html')
    open(fn,'w').write(out)
    if sitemap: PAGES.append((path,lastmod))

def pagehero(h1,sub,eyebrow='',crumbs=''):
    e=f'<p class="eyebrow">{eyebrow}</p>' if eyebrow else ''
    return f'<div class="page-hero"><div class="wrap">{crumbs}{e}<h1>{h1}</h1><p>{sub}</p></div></div>'

def faq_item(q,a,open_=False):
    return f'<details class="faq"{" open" if open_ else ""}><summary>{q}</summary><div class="ans">{a}</div></details>'

FAQS=[
 ('Is the Hotel Mac one building?',f'<p>No. The hotel has 15 rooms across three buildings in Point Richmond: the Historic Hotel (rooms 301-307), the Annex (201-203, 36 Railroad Ave) and the Carriage House (101-105, 30 Railroad Ave). Your room page and your arrival message tell you which building you are in. See <a href="/contact-directions/#buildings">three buildings, one hotel</a>.</p>'),
 ('How does check-in work?',f'<p>Check-in is at 3 PM and check-out is at 11 AM. We use self check-in. Your arrival details (which building, which entrance and how to get in) are sent on the day of arrival. Questions before then? {contactline("faq")}</p>'),
 ('Where do I park?',f'<p>Guests park in our gated lot at 21 Washington Ave. Spaces are limited on event nights.</p>'),
 ('Are dogs allowed?',f'<p>Dogs are allowed only in the Carriage House rooms (101-105), not in the Historic Hotel building. A pet fee applies, so please call or text before you book. Room 102 is our ADA room. See the <a href="/dog-friendly-hotel-point-richmond/">dog-friendly page</a>.</p>'),
 ('Will I hear the trains?',f'<p>The hotel is near the rail line, so you may hear trains. We provide earplugs in the rooms. If a quiet night matters a lot to you, call or text us and we will help you choose a room.</p>'),
 ('Is there an elevator?',f'<p>Yes, the Historic Hotel building has an elevator.</p>'),
 ('Is the restaurant part of the hotel?',f'<p>BiancoVerde is in the Historic Hotel building but is run by a separate business. For its hours and reservations, call <a href="{BV_TEL}" data-track="call_click" data-loc="faq">{BV_PHONE}</a>. See the <a href="/restaurant/">restaurant page</a>.</p>'),
 ('Is smoking allowed?',f'<p>No. The Hotel Mac is a non-smoking hotel.</p>'),
 ('Do you offer group, business or extended-stay rates?',f'<p>Yes. Business, nonprofit and group rates are available on request, and we quote longer stays by phone or email. {contactline("faq")}</p>'),
]

def cta_block(title='Ready to book?',sub='Check live availability and rates in our secure reservation system.',loc='page'):
    return f'<div class="cta"><h2>{title}</h2><p>{sub}</p><div class="btn-row">{book("Check availability",loc)}<a class="btn btn-line" href="{TEL}" data-track="call_click" data-loc="{loc}">Call {PHONE}</a><a class="btn btn-line" href="{SMS}" data-track="text_click" data-loc="{loc}">Text us</a></div></div>'

# ---------- diagram ----------
DIAGRAM='''<figure class="diagram"><svg viewBox="0 0 640 420" role="img" aria-labelledby="dt dd" xmlns="http://www.w3.org/2000/svg">
<title id="dt">Schematic of the three Hotel Mac buildings</title>
<desc id="dd">The Historic Hotel is on Washington Ave and Cottage Ave. The Annex and the Carriage House are on Railroad Ave. The gated guest parking lot is at 21 Washington Ave. Not to scale.</desc>
<rect width="640" height="420" fill="#faf4e4"/>
<rect x="0" y="34" width="640" height="34" fill="#e3d6b4"/>
<text x="320" y="57" text-anchor="middle" font-family="Georgia,serif" font-size="16" fill="#1d2347" letter-spacing="2">WASHINGTON AVE / COTTAGE AVE</text>
<rect x="150" y="92" width="340" height="112" rx="4" fill="#1d2347"/>
<rect x="150" y="92" width="340" height="8" fill="#b8903a"/>
<text x="320" y="138" text-anchor="middle" font-family="Georgia,serif" font-size="24" fill="#faf4e4">Historic Hotel</text>
<text x="320" y="164" text-anchor="middle" font-family="Arial,sans-serif" font-size="15" fill="#d9bb74">Rooms 301-307 &#183; Elevator</text>
<text x="320" y="186" text-anchor="middle" font-family="Arial,sans-serif" font-size="14" fill="#faf4e4">10 Cottage Ave</text>
<rect x="520" y="92" width="100" height="112" rx="4" fill="none" stroke="#8a6a21" stroke-width="2" stroke-dasharray="6 5"/>
<text x="570" y="132" text-anchor="middle" font-family="Arial,sans-serif" font-size="13" font-weight="700" fill="#1d2347">Gated</text>
<text x="570" y="150" text-anchor="middle" font-family="Arial,sans-serif" font-size="13" font-weight="700" fill="#1d2347">guest lot</text>
<text x="570" y="172" text-anchor="middle" font-family="Arial,sans-serif" font-size="12" fill="#1d2347">21 Washington</text>
<text x="570" y="188" text-anchor="middle" font-family="Arial,sans-serif" font-size="12" fill="#1d2347">Ave</text>
<rect x="0" y="236" width="640" height="34" fill="#e3d6b4"/>
<text x="320" y="259" text-anchor="middle" font-family="Georgia,serif" font-size="16" fill="#1d2347" letter-spacing="2">RAILROAD AVE</text>
<rect x="60" y="296" width="230" height="96" rx="4" fill="#2a3266"/>
<rect x="60" y="296" width="230" height="8" fill="#b8903a"/>
<text x="175" y="338" text-anchor="middle" font-family="Georgia,serif" font-size="22" fill="#faf4e4">Annex</text>
<text x="175" y="362" text-anchor="middle" font-family="Arial,sans-serif" font-size="14" fill="#d9bb74">Rooms 201-203</text>
<text x="175" y="382" text-anchor="middle" font-family="Arial,sans-serif" font-size="13" fill="#faf4e4">36 Railroad Ave</text>
<rect x="350" y="296" width="230" height="96" rx="4" fill="#2a3266"/>
<rect x="350" y="296" width="230" height="8" fill="#b8903a"/>
<text x="465" y="338" text-anchor="middle" font-family="Georgia,serif" font-size="22" fill="#faf4e4">Carriage House</text>
<text x="465" y="362" text-anchor="middle" font-family="Arial,sans-serif" font-size="14" fill="#d9bb74">Rooms 101-105</text>
<text x="465" y="382" text-anchor="middle" font-family="Arial,sans-serif" font-size="13" fill="#faf4e4">30 Railroad Ave</text>
</svg><figcaption>Schematic only, not a map and not to scale. The Historic Hotel is on Washington Ave / Cottage Ave; the Annex and Carriage House are on Railroad Ave.</figcaption></figure>'''

def buildings_section(h2tag='h2',link=True):
    items=''.join(f'<li><strong>{b["name"]} &middot; rooms {b["rooms"].replace("-","&ndash;")}</strong>{b["addr"]}. {b["blurb"]}</li>' for b in BLD.values())
    more=f'<p><a href="/contact-directions/#buildings">Directions and parking</a></p>' if link else ''
    return f'''<section class="alt" id="buildings"><div class="wrap"><div class="narrow"><p class="eyebrow">Good to know before you arrive</p><{h2tag}>Three buildings, one hotel</{h2tag}><hr class="rule">
<p class="lead">The Hotel Mac has 15 rooms in three buildings in Point Richmond. Guests are sometimes surprised that the hotel is not one building, so here is the layout.</p></div>
<div class="buildings"><div>{DIAGRAM}</div><div><ul class="bl">{items}</ul><p>Gated guest parking is at 21 Washington Ave. Spaces are limited on event nights. Arrival details for your room are sent on the day of arrival.</p>{more}</div></div></div></section>'''

# =============== HOME ===============
def home():
    hero=f'''<section class="hero" style="padding:0">{img("hotel-mac-blue-sky",ALT["hotel-mac-blue-sky"],"100vw",eager=True)}
<div class="wrap"><p class="eyebrow">Point Richmond, California</p><h1>A historic hotel in the heart of Point Richmond</h1>
<p>Built in 1911 and listed in the National Register of Historic Buildings. Fifteen rooms in three buildings, a gated parking lot, and a restaurant on the main floor.</p>
<div class="btn-row">{book("Check availability","hero")}<a class="btn btn-line" href="/rooms/">See the rooms</a></div></div></section>'''
    why=f'''<section><div class="wrap"><div class="center"><p class="eyebrow">Why stay with us</p><h2>Easy to arrive, easy to settle in</h2><hr class="rule"></div>
<div class="grid g4">
<div class="feature"><h3>Walkable Point Richmond</h3><p>A quaint village-style community, within easy reach of the Bay Area. <a href="/around-town/">Around town</a></p></div>
<div class="feature"><h3>Gated guest parking</h3><p>Our gated lot is at 21 Washington Ave. Spaces are limited on event nights.</p></div>
<div class="feature"><h3>Restaurant downstairs</h3><p>BiancoVerde is on the main floor of the Historic Hotel, run by a separate business. <a href="/restaurant/">Read more</a></p></div>
<div class="feature"><h3>Self check-in</h3><p>Arrive from 3 PM. Your arrival details are sent on the day you arrive.</p></div>
</div></div></section>'''
    types=f'''<section class="alt"><div class="wrap"><div class="center"><p class="eyebrow">Our rooms</p><h2>Find the room that suits your stay</h2><hr class="rule"></div>
<div class="grid g3">
<article class="card"><a class="ph" href="/rooms/#historic" tabindex="-1" aria-hidden="true">{img("roombellows-1",ALT["roombellows-1"])}</a><div class="body"><span class="tag">Historic Hotel &middot; 301&ndash;307</span><h3><a href="/rooms/#historic">The named rooms</a></h3><p>Seven rooms and suites with names like the Bellows Suite and the Tally Ho Suite, in the 1911 brick building. The Historic Hotel has an elevator.</p><a class="more" href="/rooms/#historic">See the Historic rooms</a></div></article>
<article class="card"><a class="ph" href="/rooms/#annex" tabindex="-1" aria-hidden="true">{img("roomannexone-3",ALT["roomannexone-3"])}</a><div class="body"><span class="tag">Annex &middot; 201&ndash;203</span><h3><a href="/rooms/#annex">The Annex</a></h3><p>Three rooms in a separate building on Railroad Ave, including Annex Suite 201 with a living area and small dining area.</p><a class="more" href="/rooms/#annex">See the Annex rooms</a></div></article>
<article class="card"><a class="ph" href="/rooms/#carriage-house" tabindex="-1" aria-hidden="true">{img("carriagehouseexterior",ALT["carriagehouseexterior"])}</a><div class="body"><span class="tag">Carriage House &middot; 101&ndash;105</span><h3><a href="/rooms/#carriage-house">The Carriage House</a></h3><p>Studios and a one-bedroom suite with kitchens, set up like modern apartments and good for longer stays. Dogs are welcome in this building.</p><a class="more" href="/rooms/#carriage-house">See the Carriage House rooms</a></div></article>
</div></div></section>'''
    around=f'''<section><div class="wrap"><div class="split"><div>{img("bar-10",ALT["bar-10"],"(min-width:860px) 540px, 92vw")}</div>
<div><p class="eyebrow">Around town</p><h2>A village within reach of the whole Bay Area</h2><hr class="rule"><p>Point Richmond is a quaint, village-style community with easy access to the Bay Area. Walk out the door and explore, then come back to a quiet room and a restaurant on the main floor.</p>
<p><a class="btn btn-line" href="/around-town/">Explore Point Richmond</a></p></div></div></div></section>'''
    groups=f'''<section class="dark"><div class="wrap"><div class="center"><p class="eyebrow">Groups &amp; business</p><h2>Crews, teams, retreats and longer stays</h2><hr class="rule"></div>
<div class="grid g3">
<div class="feature"><h3>Work crews</h3><p>Gated parking and multi-night stays. <a href="/hotel-near-chevron-richmond/">Hotel near Chevron</a></p></div>
<div class="feature"><h3>Extended stays</h3><p>Studios with kitchens for weeks at a time. <a href="/extended-stay-richmond-ca/">Extended stay in Richmond</a></p></div>
<div class="feature"><h3>Groups &amp; retreats</h3><p>Fifteen rooms across three buildings. <a href="/group-rooms-east-bay/">Group rooms in the East Bay</a></p></div>
</div><p class="center" style="margin-top:1.6rem">Business, nonprofit and group rates are available on request. {contactline("home")}</p></div></section>'''
    faq=f'''<section><div class="wrap narrow"><div class="center"><p class="eyebrow">Quick answers</p><h2>Before you book</h2><hr class="rule"></div>
{"".join(faq_item(q,a) for q,a in FAQS[:5])}
<p><a href="/contact-directions/#faq">More questions and answers</a></p></div></section>'''
    body=hero+why+buildings_section()+types+around+groups+faq
    ld=[{"@context":"https://schema.org","@type":"Hotel","name":SITE_T,"url":DOMAIN+"/","telephone":"+1-510-253-5088",
     "address":{"@type":"PostalAddress","streetAddress":"10 Cottage Ave","addressLocality":"Point Richmond","addressRegion":"CA","postalCode":"94801","addressCountry":"US"},
     "checkinTime":"15:00","checkoutTime":"11:00","petsAllowed":True,"numberOfRooms":15,
     "image":DOMAIN+"/images/"+best('hotel-mac-blue-sky')[0]}]
    page('/',"Hotel Mac & Suites | Historic Hotel, Point Richmond CA","Historic 1911 hotel in Point Richmond, CA. 15 rooms in three buildings, gated parking, self check-in and a restaurant on the main floor.",body,jsonld=ld,preload=best('hotel-mac-blue-sky')[0] if False else None)

# =============== ROOMS INDEX ===============
def room_card(r):
    return f'''<article class="card"><a class="ph" href="{r["path"]}" tabindex="-1" aria-hidden="true">{img(r["card"],ALT[r["card"]])}</a><div class="body"><span class="tag">Room {r["num"]} &middot; sleeps {r["sleeps"]}</span><h3><a href="{r["path"]}">{r["name"]}</a></h3><p>{r["summary"]}</p><a class="more" href="{r["path"]}">Room details</a></div></article>'''
def rooms_index():
    out=pagehero('Rooms &amp; suites','Fifteen rooms across three buildings in Point Richmond. Choose by building, then check availability.','The Hotel Mac')
    out+='<section><div class="wrap"><div class="notice"><p><strong>Three buildings, one hotel.</strong> The Historic Hotel (301&ndash;307) is on Washington Ave / Cottage Ave. The Annex (201&ndash;203) and Carriage House (101&ndash;105) are separate buildings on Railroad Ave. <a href="/contact-directions/#buildings">See the layout</a>.</p></div>'
    ids={'historic':'historic','annex':'annex','carriage':'carriage-house'}
    for k,b in BLD.items():
        rs=[r for r in ROOMS if r['bld']==k]
        out+=f'<h2 id="{ids[k]}" style="margin-top:2.6rem">{b["name"]} <span style="font-size:.6em;color:var(--brass-d)">rooms {b["rooms"].replace("-","&ndash;")}</span></h2><p>{b["addr"]}. {b["blurb"]}</p><div class="grid g3">{"".join(room_card(r) for r in rs)}</div>'
    out+=f'<p style="margin-top:2rem">Carriage House stays of five nights or more may qualify for a discounted rate. {verify("/rooms/","Old site says Carriage House suites have a discounted rate on stays of five nights or more. Confirm this still applies and whether to keep the sentence.")} Business, nonprofit and group rates are available on request. {contactline("rooms")}</p>'
    out+=cta_block()+'</div></section>'
    page('/rooms/','Rooms & Suites | The Hotel Mac & Suites','All 15 rooms at the Hotel Mac in Point Richmond: Historic Hotel suites, Annex rooms and Carriage House studios with kitchens.',out)

# =============== ROOM PAGES ===============
def room_page(i,r):
    b=BLD[r['bld']]; name=disp(r)
    por=set(r.get('portrait',[]))
    figs=''
    for s in r['imgs']:
        lowres=(MAN[s]['orig'][0]<500)
        cls=' class="portrait"' if s in por else (' class="lowres"' if lowres else '')
        figs+=f'<figure{cls}>{img(s,ALT[s],"(min-width:760px) 56vw, 88vw",eager=(s==r["imgs"][0]))}</figure>'
    lowres_first=(MAN[r['imgs'][0]]['orig'][0]<500)
    if lowres_first:
        figs=figs.replace('<img','<img',1)
    where={'historic':f'This room is in the Historic Hotel, 10 Cottage Ave (Washington Ave / Cottage Ave). The building has an elevator. Gated guest parking is at 21 Washington Ave.',
           'annex':f'This room is in the Annex, 36 Railroad Ave, a separate building from the Historic Hotel at 10 Cottage Ave. Gated guest parking is at 21 Washington Ave.',
           'carriage':f'This room is in the Carriage House, 30 Railroad Ave, a separate building from the Historic Hotel at 10 Cottage Ave. Gated guest parking is at 21 Washington Ave. Dogs are welcome in Carriage House rooms.'}[r['bld']]
    extra=''
    if r['slug']=='the-bellows-suite' or r['slug']=='the-country-garden':
        extra=f'<p>This is one of two rooms with a working fireplace (rooms 301 and 303).</p>'
    if r['bld']=='historic':
        extra+=verify(r['path'],f'{r["name"]} = Room {r["num"]}: the name-to-number mapping for the Historic rooms was supplied in the build brief, not found on the old site. Confirm.') if False else ''
    comments=''
    if r['bld']=='historic' and i==0: pass
    if r.get('vfy'): comments+=verify(r['path'],r['vfy'])
    if r['slug']=='the-tally-ho-suite':
        comments+=verify(r['path'],'Tally Ho Suite: old site lists a fireplace, but the owner facts say only rooms 301 and 303 have working fireplaces. Fireplace removed from copy; the room photo appears to show one. Confirm whether it works.')
        REWRITES.append('Tally Ho Suite: fireplace mention removed from the description and facts (owner facts: only 301 and 303 have working fireplaces).')
    if r['bld']=='historic': comments+=f'<!-- VERIFY: room number {r["num"]} for {r["name"]} comes from the build brief mapping -->'
    comments+=verify(r['path'],'"Free parking" is carried over from the old site. Confirm guests still park free in the gated lot.') if i==0 else ''
    if r['bld']=='carriage':
        comments+=verify(r['path'],'Carriage House rooms: kitchenware, kitchen and "discounted rate on stays of five nights or more" are carried over from the old site; confirm still accurate.') if r['slug']=='the-carriage-house-101' else ''
    if (MAN[r['imgs'][0]]['orig'][0]<500):
        comments+=f'<!-- VERIFY: only a 300px thumbnail of this room existed in the crawl; replace with full-size photos -->'
    desc_html=''.join(f'<p>{p}</p>' for p in r['desc'])
    facts=''.join(f'<li>{f}</li>' for f in r['facts'])
    sameb=[x for x in ROOMS if x['bld']==r['bld'] and x is not r]
    rel=''.join(f'<li><a href="{x["path"]}">{x["name"]}</a></li>' for x in sameb)
    idx=ROOMS.index(r); prv=ROOMS[idx-1] if idx>0 else None; nxt=ROOMS[idx+1] if idx<len(ROOMS)-1 else None
    pager='<div class="pager">'+(f'<a href="{prv["path"]}">&larr; {prv["short"]}</a>' if prv else '<span></span>')+(f'<a href="{nxt["path"]}">{nxt["short"]} &rarr;</a>' if nxt else '<span></span>')+'</div>'
    crumbs=f'<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <a href="/rooms/">Rooms</a> / {name}</nav>'
    hero=pagehero(name,f'{b["name"]} &middot; sleeps {r["sleeps"]} &middot; {r["bed"].lower()}',b['name']+' &middot; Room '+r['num'],crumbs)
    body=hero+f'''<section><div class="wrap">{comments}<div class="strip" aria-label="Photos of {esc(name)}" tabindex="0">{figs}</div>
<div class="room-layout"><div class="prose"><h2>About this room</h2>{desc_html}{extra}
<h2>Room facts</h2><ul class="facts">{facts}</ul>
<h2>Where to find it</h2><p>{where}</p><p>Check-in is at 3 PM and check-out is at 11 AM. Self check-in: arrival details are sent on the day of arrival. The hotel is near the rail line, so you may hear trains; earplugs are provided.</p>
<p>More rooms in this building:</p><ul class="related">{rel}</ul>{pager}</div>
<aside class="aside"><h3>Book {esc(name)}</h3><dl class="kv"><dt>Room</dt><dd>{r["num"]}</dd><dt>Building</dt><dd>{b["name"]}, {b["addr"]}</dd><dt>Sleeps</dt><dd>{r["sleeps"]}</dd><dt>Bed</dt><dd>{r["bed"]}</dd></dl>
<p>{book("Check availability","room")}</p><h3>Questions?</h3><p>Call or text {call(PHONE,"room")}, or email {mail(EMAIL,"room")}.</p></div></aside></div></div></section>'''
    ld=[{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
      {"@type":"ListItem","position":1,"name":"Home","item":DOMAIN+"/"},
      {"@type":"ListItem","position":2,"name":"Rooms","item":DOMAIN+"/rooms/"},
      {"@type":"ListItem","position":3,"name":name,"item":DOMAIN+r['path']}]}]
    title=f'{disp(r) if r["bld"]=="historic" else r["name"]} | {SITE_T}'
    if len(title)>60: title=f'{r["short"]} {r["num"] if r["bld"]=="historic" else ""} | {SITE_T}'.replace('  ',' ')
    d=f'{name} at the Hotel Mac in Point Richmond. {r["bed"]}, sleeps {r["sleeps"]}. {b["name"]}, {b["addr"]}.'
    page(r['path'],title,d[:155],body,og_img=r['card'],jsonld=ld)

# =============== ABOUT ===============
def about():
    REWRITES.append('About: history text lightly edited from the old About page. Dropped the sentences about the restaurant having "new owners" and its "seasonal menus / full bar" (restaurant is now a separate business; spec says no menu claims). Kept the 1911, McAfee, Duncan Hines, 1971 fire and 1978 reopening history as stated.')
    body=pagehero('About the Hotel Mac','A 1911 red brick hotel in the heart of Point Richmond, restored to its original purpose.','Our story')+f'''<section><div class="wrap"><div class="split"><div class="prose"><h2>A hotel since 1911</h2>
<p>Built in 1911, the historic Hotel Mac has been restored to its original purpose as a quality hostelry and is listed in the National Register of Historic Buildings. This three-story red brick building is in the heart of Point Richmond, a quaint village-style community with easy access to all of the Bay Area.</p>
<p>The Hotel Mac is a good base for work or play. Our rooms are appointed with robes, a small refrigerator, cable TV, Wi-Fi, free parking and a safe for valuables, and some have a cozy fireplace. Beds are queen size unless the room description says otherwise.</p>
<p>We want every guest to feel looked after, and we look forward to welcoming you.</p>
<div class="btn-row">{book("Check availability","page")}<a class="btn btn-line" href="/rooms/">See the rooms</a></div></div>
<div>{img("the-hotel-mac",ALT["the-hotel-mac"],"(min-width:860px) 540px, 92vw")}</div></div></div></section>
<section class="alt"><div class="wrap narrow prose"><p class="eyebrow">History</p><h2>The history of the Hotel Mac</h2><hr class="rule">
<p>The three-story hotel was originally built in 1911 and was called the Colonial Hotel. When it first opened, it served diners and boarders, many of them employed at Standard Oil.</p>
<p>In the 1930s, M.V. McAfee, a former manager of the Claremont Hotel, bought the hotel and renamed it Hotel Mac. The food in the main dining room was acclaimed by Duncan Hines as one of the exceptional dining establishments in the country.</p>
<p>With the growth of the city and the start of World War II, the Hotel Mac lost its character and most of its following. A fire closed it in 1971.</p>
<p>In early 1978, Bill Burnett and Griff Brazil, with other interested parties, formed a corporation to reopen the Hotel Mac as a fine dining establishment. Great effort and attention to detail went into restoring and renovating the building to its original state. The stained-glass windows were replaced and the existing wine cellar was restocked. After 35 years, Bill and Griff retired.</p>
<p>Today the Historic Hotel has seven named rooms and suites, and the restaurant on the main floor is run by a separate business. <a href="/historic-hotel-point-richmond/">More about staying in the Historic Hotel</a>.</p>
{verify('/about/','About page history is carried over from the old site (dates, names, Duncan Hines). Confirm it is still the story the owner wants told, and add current ownership/renovation history if desired.')}</div></section>
<section><div class="wrap">{cta_block()}</div></section>'''
    page('/about/','About the Hotel Mac | Built 1911, Point Richmond',"The Hotel Mac was built in 1911 as the Colonial Hotel and is listed in the National Register of Historic Buildings. Read its history.",body,og_img='the-hotel-mac')

# =============== RESTAURANT ===============
def restaurant():
    REWRITES.append('Restaurant: old page text (re-open announcement, "fine Italian cuisine", changing menu) replaced with a short neutral intro. No hours or menu stated. Old phone (510) 374-6511 replaced with (510) 292-5991. Old restaurant address (50 Washington Avenue) not used.')
    body=pagehero('BiancoVerde at the Hotel Mac','A restaurant in the Historic Hotel building, run by a separate business.','Restaurant')+f'''<section><div class="wrap"><div class="split"><div class="prose"><h2>Dinner and drinks downstairs</h2>
<p>BiancoVerde is on the main floor of the Historic Hotel at 10 Cottage Ave. It is run by its own business, separate from the hotel, so please contact the restaurant directly for hours, menus and reservations.</p>
<dl class="kv"><dt>Restaurant phone</dt><dd><a href="{BV_TEL}" data-track="call_click" data-loc="page">{BV_PHONE}</a></dd><dt>Website</dt><dd><a href="https://www.biancoverdehotelmac.com/" rel="noopener">biancoverdehotelmac.com</a></dd></dl>
<p>For rooms, call or text the hotel at {call(PHONE,"page")}.</p>
{verify('/restaurant/','Confirm the BiancoVerde website URL (https://www.biancoverdehotelmac.com/ came from the old site) and whether to link it. Hours and menu intentionally not stated.')}
<div class="btn-row">{book("Check availability","page")}</div></div>
<div>{img("bar-2",ALT["bar-2"],"(min-width:860px) 540px, 92vw")}</div></div>
<div class="grid g3" style="margin-top:2.4rem"><div>{img("bar-21",ALT["bar-21"])}</div><div>{img("bar",ALT["bar"])}</div><div>{img("bar-7",ALT["bar-7"])}</div></div>
<p class="cap">Photos of the main-floor restaurant and bar.</p></div></section>'''
    page('/restaurant/','BiancoVerde Restaurant | The Hotel Mac & Suites','BiancoVerde is the restaurant on the main floor of the Hotel Mac, run by a separate business. Phone (510) 292-5991.',body,og_img='bar-21')

# =============== AROUND TOWN ===============
def around():
    REWRITES.append('Around Town: the old page had one sentence and a link to pointrichmond.com. New page uses that link plus facts from About and the spec only; it is deliberately short.')
    body=pagehero('Around Point Richmond','A quaint village-style community with easy access to the whole Bay Area.','Around town')+f'''<section><div class="wrap narrow prose"><h2>Welcome to Point Richmond</h2>
<p>The Hotel Mac sits in the heart of Point Richmond, a quaint village-style community that is easy to walk around and within easy access to all of California's Bay Area.</p>
<p>For what is happening around town, visit <a href="http://www.pointrichmond.com/" rel="noopener">pointrichmond.com</a>.</p>
<h2>Close to the hotel</h2>
<ul><li><strong>Dinner downstairs.</strong> BiancoVerde is on the main floor of the Historic Hotel, run by a separate business. <a href="/restaurant/">Restaurant details</a></li>
<li><strong>Parking.</strong> Our gated guest lot is at 21 Washington Ave. Spaces are limited on event nights.</li>
<li><strong>Getting here.</strong> <a href="/contact-directions/#directions">Directions from Oakland and Marin</a></li></ul>
{verify('/around-town/','Old site had almost no Around Town content. Owner to supply a short list of local places guests ask about (cafes, shops, parks, the Point Richmond shoreline, transit, SF/Oakland/Marin travel times). Nothing was invented.')}
{cta_block('Stay in Point Richmond','Check availability for your dates.','page')}</div></section>'''
    page('/around-town/','Around Point Richmond | The Hotel Mac & Suites','Point Richmond is a quaint village-style community with easy access to the Bay Area. Stay at the historic Hotel Mac in the center of town.',body,og_img='bar-10')

# =============== GALLERY ===============
GAL=['hotel-mac-blue-sky','carriagehouseexterior','the-hotel-mac','bar-10','roombellows-1','roomcountrygarden','roomhighcliff1','roomhmswanderer1','roomannexone-3','roomtallyho2','roomraffles','bar-21','roomcountrygarden1','roomannexone','roombellows-3','bar-2','roomhighcliff','bellows-king','bar','roomhmswanderer','bar-7','roomannexone7','coventry-bed','roomcarriagehouse105-3']
def gallery():
    btns=''
    for s in GAL:
        big=best(s); sm=MAN[s]['variants']['800']; USED.add(s)
        btns+=f'<button type="button" data-full="/images/{big[0]}" data-alt="{esc(ALT[s])}"><img src="/images/{sm[0]}" width="{sm[1]}" height="{sm[2]}" alt="{esc(ALT[s])}" loading="lazy" decoding="async"></button>'
    lb='<dialog id="lb" aria-label="Photo viewer"><button type="button" data-close>Close</button><img alt="" width="1600" height="1067"><p></p></dialog>'
    body=pagehero('Photo gallery','The hotel, the rooms and the restaurant on the main floor.','Gallery')+f'<section><div class="wrap"><div class="gal">{btns}</div>{verify("/gallery/","Gallery uses only photos that existed in the crawl. Several newer/larger room photos referenced by the old gallery were not in the crawl.")}<div class="center" style="margin-top:1.5rem">{book("Check availability","page")}</div></div></section>'
    page('/gallery/','Photo Gallery | The Hotel Mac & Suites','Photos of the historic Hotel Mac in Point Richmond: the brick building, Historic Hotel suites, Annex rooms, Carriage House and the restaurant.',body,extra_body_end=lb)

# =============== CONTACT ===============
def contact():
    REWRITES.append('Contact & Directions: directions from Oakland and Marin kept from the old site (lightly reworded); email and phone corrected per owner facts; old restaurant phone removed; FAQ is new and uses only owner facts.')
    faq=''.join(faq_item(q,a) for q,a in FAQS)
    body=pagehero('Contact &amp; directions','Call or text anytime. Here is how to find us, where to park and what to expect.','Contact')+f'''<section><div class="wrap"><div class="grid g3">
<div class="feature"><h3>Call or text</h3><p style="font-size:1.15rem">{call(PHONE,"page")}</p><p>Calls and texts: <a href="{SMS}" data-track="text_click" data-loc="page">send a text</a></p></div>
<div class="feature"><h3>Email</h3><p>{mail(EMAIL,"page")}</p></div>
<div class="feature"><h3>Main address</h3><p>10 Cottage Ave<br>Point Richmond, CA 94801<br><a href="https://www.google.com/maps/search/?api=1&amp;query=10+Cottage+Ave+Point+Richmond+CA+94801" rel="noopener">Open in Google Maps</a></p></div></div>
<div class="btn-row">{book("Check availability","page")}</div></div></section>
{buildings_section(link=False)}
<section id="directions"><div class="wrap narrow prose"><h2>Directions</h2>
<p><strong>From Oakland:</strong> take I-580 West to the Point Richmond / Richmond Parkway exit. Turn left at the bottom of the exit ramp, left on Tewksbury, then right on Washington.</p>
<p><strong>From Marin:</strong> cross the Richmond&ndash;San Rafael Bridge and take the first exit (Point Richmond / Richmond Parkway). Take the first right and then a quick left onto Tewksbury, then right on Washington.</p>
{verify('/contact-directions/','Directions (from Oakland and Marin) are carried over from the old site. Re-drive or check against current maps before launch; add directions from SF and from the south if wanted.')}
<h2>Parking, check-in and check-out</h2>
<dl class="kv"><dt>Guest parking</dt><dd>Gated lot at 21 Washington Ave. Spaces are limited on event nights.</dd><dt>Check-in</dt><dd>3 PM, self check-in. Arrival details (building, entrance and access information) are sent on the day of arrival.</dd><dt>Check-out</dt><dd>11 AM</dd><dt>Smoking</dt><dd>Non-smoking hotel</dd></dl>
<h2>The restaurant</h2><p>BiancoVerde is in the Historic Hotel building and is run by a separate business. Call it at <a href="{BV_TEL}" data-track="call_click" data-loc="page">{BV_PHONE}</a>.</p></div></section>
<section class="alt" id="faq"><div class="wrap narrow"><div class="center"><p class="eyebrow">FAQ</p><h2>Good to know</h2><hr class="rule"></div>{faq}
{cta_block("Still have a question?","Call or text and a real person will help.","page")}</div></section>'''
    page('/contact-directions/','Contact & Directions | The Hotel Mac & Suites','Call or text (510) 253-5088. 10 Cottage Ave, Point Richmond. Directions, gated parking, check-in, dogs, train noise and other FAQs.',body,og_img='the-hotel-mac')

# =============== SEO LANDING PAGES ===============
def seo_page(path,title,desc,h1,sub,sections,verifies,rel,og='hotel-mac-blue-sky',cta=('Ready to book?','Check availability, or call or text for multi-room and longer stays.'),imgs=None):
    out=pagehero(h1,sub,'Hotel Mac &amp; Suites, Point Richmond')
    html_=''
    for h,paras in sections:
        html_+=f'<h2>{h}</h2>'+''.join(p if p.startswith(('<ul','<!--')) else f'<p>{p}</p>' for p in paras)
    for v in verifies: html_+=verify(path,v)
    relh=''.join(f'<li><a href="{h}">{t}</a></li>' for h,t in rel)
    media=''
    if imgs: media='<div class="grid g3" style="margin-top:2rem">'+''.join(f'<div>{img(s,ALT[s])}</div>' for s in imgs)+'</div>'
    out+=f'<section><div class="wrap narrow prose">{html_}{media}{cta_block(cta[0],cta[1],"page")}<h2 style="margin-top:2rem;font-size:1.2rem">Related</h2><ul class="related">{relh}</ul></div></section>'
    page(path,title,desc,out,og_img=og)
    return out

COMMON_REL=[('/rooms/','All rooms'),('/contact-directions/','Contact &amp; directions'),('/contact-directions/#faq','FAQ')]
def seo_all():
    # 1 Chevron
    seo_page('/hotel-near-chevron-richmond/','Hotel Near Chevron Richmond | The Hotel Mac & Suites','Rooms for crews and contractors working near Richmond. Gated parking, studios with kitchens, multi-night and weekly stays. Rates on request.',
     'Hotel near Chevron in Richmond, CA','A base for crews and contractors: gated parking, kitchens and weekly stays.',
     [('A hotel for crews and contractors',['If you are working at the Chevron refinery in Richmond, you need a room that is easy to book, easy to park at and comfortable after a long shift. The Hotel Mac &amp; Suites is a 15-room hotel at 10 Cottage Ave in Point Richmond, California, with its own gated guest parking lot.',verify_inline('/hotel-near-chevron-richmond/','Add the drive time from the hotel to the Chevron Richmond refinery (and which gate), e.g. "about X minutes by car". Not stated anywhere; left out.')]),
      ('Multi-night and weekly stays',['We take stays of several nights and stays of several weeks. Business, nonprofit and group rates are available on request, so call or text for a quote instead of booking night by night. We will talk through your dates, the number of rooms and anything you need.',f'{contactline("page")}']),
      ('Rooms that work for a crew',['The <a href="/rooms/#carriage-house">Carriage House</a> has five rooms (101&ndash;105): studios with a queen bed, a kitchen with all kitchenware included, a microwave and a mini-fridge, plus a one-bedroom suite with a king bed and a sofa bed. They are set up like modern apartments, which helps on longer jobs. Carriage House suites have a discounted rate on stays of five nights or more.',
       'The <a href="/rooms/#annex">Annex</a> has three rooms (201&ndash;203), with a small desk area in 202 and 203 for paperwork. Annex Suite 201 sleeps four. The <a href="/rooms/#historic">Historic Hotel</a> has seven named rooms, including suites that sleep four.']),
      ('Parking',['Guests park in our gated lot at 21 Washington Ave. Spaces are limited on event nights, so tell us early if several vehicles are coming.',verify_inline('/hotel-near-chevron-richmond/','Confirm whether work trucks, vans or trailers fit in the gated lot, any height/length limits, and how many vehicles per room.')]),
      ('Check-in and what to expect',['Check-in is at 3 PM and check-out is at 11 AM. We use self check-in, and your arrival details are sent on the day you arrive. The hotel is near the rail line, so you may hear trains. Earplugs are provided. It is a non-smoking hotel.']),
     ],
     ['Chevron drive time and gate not stated; owner to supply.','Gated lot vehicle size limits (work trucks/trailers) not stated.','Confirm weekly rate availability, minimum stay and housekeeping frequency for long stays before quoting on the site.','Confirm whether crews arriving late/after hours can self check-in (page only says arrival details are sent on the day of arrival).'],
     [('/extended-stay-richmond-ca/','Extended stay in Richmond, CA'),('/group-rooms-east-bay/','Group rooms in the East Bay')]+COMMON_REL,
     imgs=['carriagehouseexterior'])
    # 2 Extended stay
    seo_page('/extended-stay-richmond-ca/','Extended Stay Richmond CA | The Hotel Mac & Suites','Studios with full kitchens and a one-bedroom suite for multi-week stays in Point Richmond. Call, text or email for a quote.',
     'Extended stay in Richmond, CA','Studios with kitchens in the Carriage House, quoted by phone or email.',
     [('Stay for weeks, not just nights',['The Hotel Mac &amp; Suites in Point Richmond has rooms set up for longer stays. If you need a place for several weeks, whether for work, a move, a project or a long visit, tell us your dates and we will quote you directly. For multi-week stays, call, text or email for a quote.',f'{contactline("page")}']),
      ('Carriage House studios and suite',['The Carriage House (30 Railroad Ave) has five rooms, 101 to 105. Rooms 101 to 104 are full studios, set up like modern studio apartments, with a queen bed, a dining area, a kitchen with all kitchenware included, a microwave, a mini-fridge, a Keurig, Wi-Fi and cable TV. Room 105 is a one-bedroom suite with a king bed, a living room with a sofa bed and a kitchen, and sleeps four.',
       'Room 101 also has a small office area with a desk. Room 102 is our ADA room. Dogs are welcome in the Carriage House; a pet fee applies.']),
      ('Other rooms for longer stays',['The Annex (36 Railroad Ave) has three rooms, 201 to 203. Annex Suite 201 sleeps four, with a living area, a small dining area and a kitchenette. Rooms 202 and 203 each have a queen bed and a small desk area. The Historic Hotel (10 Cottage Ave) has seven named rooms and suites, but the full kitchens are in the Carriage House.',verify_inline('/extended-stay-richmond-ca/','Confirm the Historic rooms and Annex 202/203 have no kitchen beyond a mini-fridge (old site lists mini-fridge/Keurig only).')]),
      ('Practical details',['Check-in is at 3 PM and check-out is at 11 AM, with self check-in. Arrival details are sent on the day of arrival. Guests park in our gated lot at 21 Washington Ave; spaces are limited on event nights. Carriage House suites have a discounted rate on stays of five nights or more. Business, nonprofit and group rates are available on request.',
       'The hotel is near the rail line and earplugs are provided. Point Richmond is a walkable village-style community with easy access to the Bay Area.']),
     ],
     ['Weekly/monthly rate structure, minimum stay and deposit terms.','Housekeeping frequency and linen change for long stays; laundry access (not stated on the old site).','Whether utilities/Wi-Fi are included in long-stay quotes (Wi-Fi listed as a room feature).','Any local lodging-tax rules that change after 30 days, if the owner wants to mention them.'],
     [('/hotel-near-chevron-richmond/','Hotel near Chevron'),('/hotel-near-kaiser-richmond/','Hotel near Kaiser'),('/dog-friendly-hotel-point-richmond/','Dog-friendly hotel')]+COMMON_REL,
     imgs=['roomcarriagehouse105-3','carriage101-1'])
    # 3 Kaiser
    seo_page('/hotel-near-kaiser-richmond/','Hotel Near Kaiser Richmond | The Hotel Mac & Suites','A quiet-as-possible place to stay for patient visitors and hospital staff in Richmond. Gated parking, self check-in, honest note on train noise.',
     'Hotel near Kaiser in Richmond, CA','For visitors and staff: easy parking, self check-in and an honest word on train noise.',
     [('A room for hospital visitors and staff',['If you are visiting a patient or working a rotation at Kaiser in Richmond, you want a room that is simple to book and easy to get into at any hour. The Hotel Mac &amp; Suites is a 15-room hotel at 10 Cottage Ave in Point Richmond.',verify_inline('/hotel-near-kaiser-richmond/','Add the distance/drive time to Kaiser Permanente Richmond Medical Center and confirm the facility name. Not stated; left out.')]),
      ('An honest note about quiet',['The hotel is near the rail line, so you may hear trains. We provide earplugs in the rooms. If a quiet night matters, call or text before you book and we will talk through the rooms. We will not promise silence, but we will help you choose well.']),
      ('Rooms for short visits and longer stays',['Our <a href="/rooms/#historic">Historic Hotel</a> rooms (301&ndash;307) are in a 1911 brick building with an elevator. Most are queen rooms with a sitting area; the suites sleep four. The <a href="/rooms/#carriage-house">Carriage House</a> has studios with kitchens, which can help on a longer stay. Room 102 is our ADA room, with a handicap-accessible shower with a bench.',
       'For staff on assignment, we quote multi-week stays directly. Business rates are available on request.']),
      ('What your room includes',['Rooms across the hotel have Wi-Fi, cable TV, a mini-fridge, robes and a safe for valuables, and most have a Keurig. Rooms with a sitting area give a visitor somewhere to rest between visits. The Carriage House studios add a kitchen with all kitchenware included, so you can make your own meals if you are staying a while.']),
      ('Easy arrival',['Check-in is at 3 PM and check-out is at 11 AM. We use self check-in, and your arrival details are sent on the day of arrival. Guests park in our gated lot at 21 Washington Ave, with limited spaces on event nights. It is a non-smoking hotel.',f'Questions about a special situation? {contactline("page")}']),
     ],
     ['Distance/drive time to Kaiser Richmond Medical Center, and the exact facility name to reference.','Whether the hotel offers any hospital-visitor or medical-stay rate (none stated; no rate mentioned on the page).','Which rooms are furthest from the rail line, if the owner wants to recommend quieter rooms (not stated; page only says to call).','Shuttle/transit options to the hospital, if any.'],
     [('/extended-stay-richmond-ca/','Extended stay in Richmond, CA'),('/rooms/','All rooms')]+COMMON_REL[1:],
     imgs=['roomhighcliff1'])
    # 4 Group
    seo_page('/group-rooms-east-bay/','Group Rooms East Bay | The Hotel Mac & Suites','Book a block of rooms for retreats, boards and teams. 15 rooms in three buildings in Point Richmond. Group and nonprofit rates on request.',
     'Group rooms in the East Bay','Fifteen rooms in three buildings for retreats, boards and teams.',
     [('A small hotel for a group that wants to stay together',['The Hotel Mac &amp; Suites in Point Richmond has 15 rooms across three buildings: the Historic Hotel (rooms 301&ndash;307), the Annex (201&ndash;203) and the Carriage House (101&ndash;105). That is enough for a leadership retreat, a board weekend or a small team off-site, with your group staying together in one village-style neighborhood.',verify_inline('/group-rooms-east-bay/','Maximum group size / whether the hotel can be booked in full, and any buyout rate. Not stated; left out.')]),
      ('Rates on request',['Group, business and nonprofit rates are available on request. Please call, text or email with your dates and the number of rooms and we will send a quote.',f'{contactline("page")}']),
      ('Mixed room types',['The Historic Hotel has seven named rooms: five queen rooms and two suites (the Bellows Suite and the Tally Ho Suite) that sleep four. The Annex has Annex Suite 201 (sleeps four) and two queen rooms. The Carriage House has four studios with kitchens and a one-bedroom suite that sleeps four. See <a href="/rooms/">all rooms</a>.',
       'Because the rooms are spread across three buildings, we suggest you tell your group early which building they are in. See the <a href="/contact-directions/#buildings">three-building layout</a>.']),
      ('Planning your group',['Send us your dates, how many rooms you need and the bed types you prefer, and we will suggest rooms. Because check-in is self check-in, guests can arrive at different times and still find their way. Tell us if anyone needs the ADA room (102) or the elevator in the Historic Hotel, and we will plan around it.']),
      ('Getting in and getting around',['Check-in is at 3 PM, check-out is at 11 AM, and check-in is self check-in with arrival details sent on the day of arrival. Our gated guest lot is at 21 Washington Ave, and spaces are limited on event nights, so share your vehicle count with us. BiancoVerde, the restaurant in the Historic Hotel building, is run by a separate business; call <a href="'+BV_TEL+'" data-track="call_click" data-loc="page">'+BV_PHONE+'</a> to ask about group dining.',
       'The hotel is near the rail line and earplugs are provided. Dogs are allowed only in the Carriage House.']),
     ],
     ['Meeting space: none is mentioned on the old site, so no meeting room is claimed. Owner to confirm whether any space can be used for sessions.','Full-hotel buyout availability and rate.','Cancellation/deposit terms for group blocks.','Whether the restaurant takes group bookings (page only gives its phone).'],
     [('/hotel-near-chevron-richmond/','Hotel near Chevron'),('/historic-hotel-point-richmond/','Historic hotel in Point Richmond')]+COMMON_REL,
     imgs=['carriagehouseexterior'])
    # 5 Historic
    seo_page('/historic-hotel-point-richmond/','Historic Hotel Point Richmond | The Hotel Mac & Suites','Stay in a 1911 red brick hotel on the National Register of Historic Buildings. Seven named rooms, an elevator and a restaurant downstairs.',
     'Historic hotel in Point Richmond','A 1911 red brick hotel with seven named rooms and a restaurant on the main floor.',
     [('A 1911 hotel, still doing its job',['The Hotel Mac was built in 1911 as the Colonial Hotel and is listed in the National Register of Historic Buildings. The three-story red brick building sits in the heart of Point Richmond, a quaint village-style community with easy access to the Bay Area. It serves as a hotel again, in the role it was built for.']),
      ('A little history',['Early guests were diners and boarders, many working at Standard Oil. In the 1930s, M.V. McAfee, a former manager of the Claremont Hotel, bought it and renamed it Hotel Mac. A fire closed it in 1971. In 1978, a group formed to reopen it and restore it to its original state, including replacing the stained-glass windows and restocking the wine cellar. Read the full <a href="/about/">history of the Hotel Mac</a>.']),
      ('The named rooms',['The Historic Hotel has seven rooms, 301 to 307, each with its own name: <a href="/accommodation/the-bellows-suite/">the Bellows Suite</a>, <a href="/accommodation/the-hms-wanderer/">the HMS Wanderer</a>, <a href="/accommodation/the-country-garden/">the Country Garden</a>, <a href="/accommodation/the-coventry/">the Coventry</a>, <a href="/accommodation/the-highcliff/">the Highcliff</a>, <a href="/accommodation/the-raffles/">the Raffles</a> and <a href="/accommodation/the-tally-ho-suite/">the Tally Ho Suite</a>. Rooms have robes, a mini-fridge, cable TV, Wi-Fi and a safe for valuables. The building has an elevator. Rooms 301 and 303 have working fireplaces.',verify_inline('/historic-hotel-point-richmond/','Historic room numbers (Bellows 301 ... Tally Ho 307) come from the build brief. Confirm.')]),
      ('What to expect in the rooms',['Most Historic rooms have a queen bed and a sitting area, and several have a vaulted window. The Raffles and the Tally Ho Suite have an office area with a desk. The Bellows Suite and the Tally Ho Suite have a king bed, a living room with a sofa bed and pocket doors, and sleep four. Every full bath has a bathtub and shower, and the Tally Ho Suite also has a Jacuzzi tub.']),
      ('Restaurant downstairs',['BiancoVerde is on the main floor of the Historic Hotel. It is run by a separate business, so call <a href="'+BV_TEL+'" data-track="call_click" data-loc="page">'+BV_PHONE+'</a> for hours and reservations.']),
      ('Good to know',['The Annex (201&ndash;203) and the Carriage House (101&ndash;105) are separate buildings on Railroad Ave. If you want the historic building itself, choose a room numbered 301&ndash;307. Check-in is at 3 PM, with self check-in. The hotel is near the rail line, so you may hear trains; earplugs are provided.']),
     ],
     ['Any additional history (current ownership, renovation dates, National Register listing details) the owner wants stated.','Historic room numbers mapping (see room pages).','Whether the building has any accessibility limits beyond the elevator (not stated).'],
     [('/about/','About &amp; history'),('/restaurant/','Restaurant'),('/fireplace-rooms-bay-area/','Fireplace rooms')]+COMMON_REL[:1],
     og='the-hotel-mac',imgs=['bar-10','roomhighcliff1'])
    # 6 Fireplace
    seo_page('/fireplace-rooms-bay-area/','Fireplace Rooms Bay Area | The Hotel Mac & Suites','Two rooms at the historic Hotel Mac have working fireplaces: the Bellows Suite (301) and the Country Garden (303). Point Richmond.',
     'Fireplace rooms in the Bay Area','Two rooms with working fireplaces, in a 1911 Point Richmond hotel.',
     [('Two rooms with working fireplaces',['If you want a fireplace on your stay, the Hotel Mac has two rooms with working fireplaces: room 301 and room 303. Both are in the Historic Hotel at 10 Cottage Ave in Point Richmond. No other room at the hotel has a working fireplace, so please choose one of these two if a fireplace matters to you.']),
      ('The Bellows Suite, room 301',['<a href="/accommodation/the-bellows-suite/">The Bellows Suite</a> sleeps four. The king bed can be separated from the living area with pocket doors, and the living room has a sofa bed and a fireplace. The full bath has a bathtub and shower. There is also a microwave, a mini-fridge and a Keurig.']),
      ('The Country Garden, room 303',['<a href="/accommodation/the-country-garden/">The Country Garden</a> sleeps two, with a queen bed and a sitting area next to the fireplace. The full bath has a bathtub and shower, and the room has a mini-fridge and a Keurig.']),
      ('Which one to choose',['Choose the Bellows Suite if you are up to four people, or want a separate living room: it sleeps four. Choose the Country Garden for two people who want a sitting area by the fire. Both are in the 1911 Historic Hotel, and the building has an elevator.']),
      ('A note on other rooms',['The HMS Wanderer has a fireplace that is decorative only. If you want a fire to sit by, book 301 or 303.',verify_inline('/fireplace-rooms-bay-area/','Confirm the fuel/type of the working fireplaces (gas or wood), any seasonal restrictions, and whether the Tally Ho Suite fireplace (shown on the old site) is working or decorative.')]),
      ('Booking and arrival',['Use the button below to check availability, then look for the Bellows Suite or the Country Garden, or call or text and we will check for you. Check-in is at 3 PM, check-out is at 11 AM, with self check-in. Gated guest parking is at 21 Washington Ave. The hotel is near the rail line, so you may hear trains; earplugs are provided.']),
     ],
     ['Fireplace type (gas/wood) and any rules for guests.','Whether the booking engine lists rooms by name so guests can pick 301 or 303 directly.','Tally Ho Suite (307) fireplace status.'],
     [('/historic-hotel-point-richmond/','Historic hotel in Point Richmond'),('/rooms/','All rooms')]+COMMON_REL[1:],
     og='roombellows-1',imgs=['roombellows-1','roomcountrygarden'])
    # 7 Dog
    seo_page('/dog-friendly-hotel-point-richmond/','Dog-Friendly Hotel Point Richmond | Hotel Mac','Dogs are welcome in the Carriage House rooms at the Hotel Mac in Point Richmond. Studios with kitchens. A pet fee applies; call or text.',
     'Dog-friendly hotel in Point Richmond','Dogs are welcome in the five Carriage House rooms. Please call or text first.',
     [('Where dogs can stay',['Dogs are allowed only in the Carriage House rooms, 101 to 105, at 30 Railroad Ave. They are not allowed in the Historic Hotel building. A pet fee applies. Please call or text before you book so we can confirm the details with you.',f'{contactline("page")}']),
      ('The Carriage House',['The Carriage House is a separate building from the main hotel. Rooms 101 to 104 are full studios set up like modern studio apartments, each with a queen bed, a dining area, a kitchen with all kitchenware included, a microwave, a mini-fridge, Wi-Fi and cable TV. Room 105 is a one-bedroom suite with a king bed and a sofa bed that sleeps four. Room 102 is our ADA room.',
       'A kitchen can make a stay with a dog easier, and the studios suit longer stays too. Carriage House suites have a discounted rate on stays of five nights or more.',verify_inline('/dog-friendly-hotel-point-richmond/','Pet fee amount, maximum number/size of dogs, breed restrictions, whether dogs may be left alone in rooms, and the service-animal policy. Only "dogs allowed in Carriage House only, a pet fee applies" is confirmed.')]),
      ('Choosing a room',['Room 101 has a small office area with a desk. Room 102 is the ADA room, with an accessible shower and bench. Rooms 103 and 104 are studios with a queen bed, a dining area and a kitchen. Room 105 is the one-bedroom suite with a king bed, a living room with a sofa bed and a kitchen. Tell us which you would like when you call or text, and mention your dog.']),
      ('Getting here',['Guests park in our gated lot at 21 Washington Ave, with limited spaces on event nights. Check-in is at 3 PM and check-out is at 11 AM, with self check-in; arrival details are sent on the day of arrival. Because the Carriage House and the Historic Hotel are different buildings, your message will tell you where to go.']),
      ('Good to know',['The hotel is near the rail line, so you may hear trains. Earplugs are provided. The Hotel Mac is a non-smoking hotel. BiancoVerde, the restaurant in the Historic Hotel building, is run by a separate business.']),
     ],
     ['Pet fee amount and whether it is per night or per stay.','Number/size/breed limits for dogs.','Service animal policy wording (old site says room 102 is "ADA/Service Pet compliant").','Nearby dog walking spots (nothing stated; none added).'],
     [('/rooms/#carriage-house','Carriage House rooms'),('/extended-stay-richmond-ca/','Extended stay in Richmond, CA')]+COMMON_REL[1:],
     og='carriagehouseexterior',imgs=['carriagehouseexterior','roomcarriagehouse105-3'])

def verify_inline(path,msg):
    return verify(path,msg)

# =============== 404 ===============
def notfound():
    body=pagehero('Page not found','That page has moved or does not exist. Try one of these.','404')+f'<section><div class="wrap narrow prose"><ul><li><a href="/rooms/">Rooms &amp; suites</a></li><li><a href="/contact-directions/">Contact &amp; directions</a></li><li><a href="/">Home</a></li></ul><div class="btn-row">{book("Check availability","page")}</div></div></section>'
    page('/404.html','Page Not Found | The Hotel Mac & Suites','The page you were looking for was not found. Find rooms, directions and booking at the Hotel Mac in Point Richmond.',body,sitemap=False)

def write_support():
    # sitemap
    urls=''.join(f'  <url><loc>{DOMAIN}{p}</loc><lastmod>{lm}</lastmod></url>\n' for p,lm in PAGES)
    open(f'{ROOT}/sitemap.xml','w').write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
    open(f'{ROOT}/robots.txt','w').write('User-agent: *\nDisallow: /\n')
    open(f'{ROOT}/README.md','w').write(README)

README='''# The Hotel Mac & Suites: static website

Plain HTML, one `styles.css`, a small `main.js`. No framework, no build step, no npm. Bookings still go to the existing OnRes booking engine.
This is the preview build: it is hidden from search engines until launch.

## Preview locally

```
cd hotelmac-site
python3 -m http.server 8000
# open http://localhost:8000/
```

Links are root-absolute (`/rooms/`), so serve the folder at the root of a host or domain, not in a sub-folder.

## Layout

- `index.html`, `rooms/`, `accommodation/<slug>/` (15 rooms), `about/`, `restaurant/`, `around-town/`, `gallery/`, `contact-directions/`
- 7 SEO pages: `hotel-near-chevron-richmond/`, `extended-stay-richmond-ca/`, `hotel-near-kaiser-richmond/`, `group-rooms-east-bay/`, `historic-hotel-point-richmond/`, `fireplace-rooms-bay-area/`, `dog-friendly-hotel-point-richmond/`
- `images/` (WebP, 800px and up to 1600px wide), `404.html`, `robots.txt`, `sitemap.xml`
- `REVIEW.md`: every VERIFY item and every rewrite, for the owner to check before launch

## Tracking

GTM container `GTM-58499MVM` on every page. `dataLayer.push({site_version:'new-2026'})` runs before GTM. Booking links carry `data-track="booking_click"`; `tel:`/`sms:`/`mailto:` carry `call_click`/`text_click`/`email_click`, each with a `link_location` (`hero`, `nav`, `room`, `sticky`, `footer`, `page`). `utm_*` parameters in the page URL (kept for the browser session) are appended to booking-engine links.

## Launch checklist

1. Resolve the VERIFY items in `REVIEW.md` (search the site for `VERIFY:` comments too) and replace the low-resolution room photos.
2. Flip the preview protection (one line, from the site folder): `printf 'User-agent: *\nAllow: /\nSitemap: https://www.thehotelmac.com/sitemap.xml\n' > robots.txt && grep -rl 'noindex, nofollow' --include='*.html' . | xargs sed -i '/<meta name="robots" content="noindex, nofollow">/d'`
3. Point `thehotelmac.com` / `www` DNS at the new host and confirm HTTPS works.
4. Add redirects on the host if any old WordPress URLs outside this site map are still linked (old `/page/2/` and `/page/3/` blog pagination were not rebuilt).
5. In GTM Preview, confirm the container loads, `site_version = new-2026` is in the dataLayer, and `booking_click`, `call_click`, `text_click`, `email_click` fire.
6. Submit `https://www.thehotelmac.com/sitemap.xml` in Google Search Console and check the booking links open the OnRes engine.
'''

if __name__=='__main__':
    # clean old output pages (keep styles.css, main.js)
    for d in os.listdir(ROOT):
        if d in ('styles.css','main.js','images'): continue
        p=os.path.join(ROOT,d); shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    VERIFY.append(('/accommodation/ (Historic rooms)','Room numbers for the Historic rooms (Bellows 301, HMS Wanderer 302, Country Garden 303, Coventry 304, Highcliff 305, Raffles 306, Tally Ho 307) come from the build brief, not from the old site. Confirm the mapping, and which room is which in the booking engine.'))
    VERIFY.append(('Site-wide','Working fireplaces are stated as rooms 301 and 303 only (owner facts). Old site also listed a fireplace in the Tally Ho Suite; removed from copy.'))
    VERIFY.append(('Site-wide','"Free parking" appears in room facts (old site). Owner facts only say there is a gated guest lot at 21 Washington Ave with limited spaces on event nights; confirm whether parking is free.'))
    VERIFY.append(('Site-wide','Business, nonprofit and group rates are "available on request" with no codes or percentages, per spec. The old site\'s promo-code field is not carried over.'))
    home(); rooms_index()
    for i,r in enumerate(ROOMS): room_page(i,r)
    about(); restaurant(); around(); gallery(); contact(); seo_all(); notfound()
    PAGES.sort()
    write_support()
    # remove unused images
    imgdir=f'{ROOT}/images'; keep=set()
    for s in USED:
        for v in MAN[s]['variants'].values(): keep.add(v[0])
    removed=0
    for f in os.listdir(imgdir):
        if f not in keep: os.remove(os.path.join(imgdir,f)); removed+=1
    # REVIEW.md
    low=sorted(s for s in USED if (MAN[s]['orig'][0]<500))
    seen=set(); vl=[]
    for p,m in VERIFY:
        if (p,m) in seen: continue
        seen.add((p,m)); vl.append(f'- `{p}`: {m}')
    review='# REVIEW: items for the owner before launch\n\nGenerated with the site build. Everything below is something the build could not confirm, rewrote, or skipped.\n\n## 1. VERIFY items (also marked as `<!-- VERIFY: ... -->` in the HTML)\n\n'+'\n'.join(vl)
    review+='\n\n## 2. Copy rewritten from the old site\n\n'+'\n'.join(f'- {x}' for x in REWRITES)
    review+='\n- Room descriptions: lightly reworded from the old room pages (facts unchanged, "Please note: located in a building adjacent" replaced with the building and address from the owner facts). Room facts lists are taken from each old page\'s "Room Facilities" and description.\n- Old homepage and Rooms-page text is not reused as-is; cards use the old room summaries, shortened.'
    review+='\n\n## 3. Photos: ownership and quality\n\n- Bar/restaurant photos (`bar*.jpg`, used on Restaurant, Gallery and a few pages) date from 2017 and show the former restaurant operation, including an identifiable patron at the bar. BiancoVerde is now a separate business: confirm the hotel owns/may use these photos and that the interior still looks like this. Not used in schema. Images of people were not checked for releases.\n- The Hotel Mac exterior/sign photos and room photos look like the hotel\'s own professional shots; no stock-looking images were found. Ownership was not verifiable from the crawl.\n- **Low-resolution photos (only a 300px thumbnail was present in the crawl, so they look soft when enlarged):** '+', '.join(f'`{x}`' for x in low)+'. These affect the room pages for Tally Ho Suite, Raffles, Annex 202, Annex 203 and Carriage House 101 to 105. Re-crawl or get originals from the owner; replace the files in `images/` (see `README.md` for sizes) by swapping the WebP files (one 800px and one 1600px version per photo, same file names).\n- The crawl also lacked the larger versions of other photos the old gallery linked to (Tally Ho, Raffles, Annex 202/203 originals). The new Gallery only uses what was available.\n- Alt text was written from what each photo appears to show; please skim for accuracy. The Tally Ho photo appears to show a fireplace; its alt text does not mention one.'
    review+='\n\n## 4. Skipped or not done\n\n- `/page/2/` and `/page/3/` (blog pagination on the old site) not rebuilt, per spec.\n- No booking widget on the site: every "Check availability" button links to the OnRes booking engine (`https://www.onressystems.com/reservations/?property=The-Hotel-Mac`), so there are no date pickers or promo-code fields.\n- No embedded Google Map (speed); a "Open in Google Maps" link is used and a schematic SVG shows the three buildings.\n- No ratings, reviews or awards anywhere, and no rates, drive times or distances (each is a VERIFY item above).\n- Old restaurant phone (510) 374-6511, restaurant address (50 Washington Avenue) and the old email-protection markup were not used. The old Contact page also listed hotel phone 510-253-5088 (kept) and email (replaced with info@thehotelmac.com).\n- Old site slider, WooCommerce, WordPress scripts, shortcodes and tracking were not carried over, except GTM-58499MVM.\n- Redirects: not needed for this site map; if the old site had other URLs (attachments, feeds, `?s=` searches), add redirects at the host.\n'
    open(f'{ROOT}/REVIEW.md','w').write(review)
    print('pages',len(PAGES),'verify',len(vl),'removed imgs',removed)
