import json, os, re, html, shutil
from datetime import datetime
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # repo root
OUT=ROOT+'/site'                    # generated site (what Render publishes)
import sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
MANIFEST_PATH='/home/claude/hm-build/images-manifest.json'
def webp_size(path):
    with open(path,'rb') as source: data=source.read(32)
    if data[:4]!=b'RIFF' or data[8:12]!=b'WEBP': raise ValueError(f'Not WebP: {path}')
    kind=data[12:16]
    if kind==b'VP8 ':
        return int.from_bytes(data[26:28],'little') & 0x3fff, int.from_bytes(data[28:30],'little') & 0x3fff
    if kind==b'VP8L':
        bits=int.from_bytes(data[21:25],'little')
        return (bits & 0x3fff)+1, ((bits>>14)&0x3fff)+1
    if kind==b'VP8X':
        return int.from_bytes(data[24:27],'little')+1, int.from_bytes(data[27:30],'little')+1
    raise ValueError(f'Unsupported WebP: {path}')
def _manifest_from_images():
    # Fallback when the crawl-time manifest is missing: rebuild it from site/images (-800/-1600 pairs).
    man={}
    for f in sorted(os.listdir(OUT+'/images')):
        m=re.match(r'(.+)-(800|1600)\.webp$',f)
        if not m: continue
        w,h=webp_size(os.path.join(OUT,'images',f))
        e=man.setdefault(m.group(1),{'variants':{}}); e['variants'][m.group(2)]=[f,w,h]
    for e in man.values():
        big=e['variants'].get('1600') or e['variants']['800']; e['orig']=[big[1],big[2]]; e['lowres']=big[1]<800
    return man
MAN=json.load(open(MANIFEST_PATH)) if os.path.exists(MANIFEST_PATH) else _manifest_from_images()
DOMAIN='https://www.thehotelmac.com'
BOOK='https://www.onressystems.com/reservations/?property=The-Hotel-Mac'
PHONE='(510) 253-5088'; TEL='tel:+15102535088'; SMS='sms:+15102535088'; EMAIL='info@thehotelmac.com'
BV_PHONE='(510) 292-5991'; BV_TEL='tel:+15102925991'
SITE='The Hotel Mac &amp; Suites'; SITE_T='The Hotel Mac & Suites'
YEAR=datetime.now().year  # static HTML: year of the build, regenerate each January
VERIFY=[]; REWRITES=[]; USED=set(); PAGES=[]  # PAGES: (path,lastmod)
def esc(s): return html.escape(s,quote=True)
def verify(page,msg):
    VERIFY.append((page,msg)); return f'<!-- VERIFY: {msg.replace("--","- -")} -->'

# ---------- link helpers ----------
def book(text='Check availability',loc='page',cls='btn'):
    return f'<a class="{cls}" href="{BOOK}" data-track="booking_click" data-loc="{loc}">{text}</a>'
def booking_reassurance(loc='page'):
    return f'<p class="booking-reassurance">Book direct with the hotel. Questions? Text or call {call(PHONE,loc)}.</p>'
INDIGO='https://indigo-stays.com'
def indigo(path='/',loc='home_section',text='Indigo Stays',cls=''):
    c=f' class="{cls}"' if cls else ''
    return f'<a{c} href="{INDIGO}{path}?utm_source=thehotelmac&amp;utm_medium=referral&amp;utm_campaign={loc}" rel="noopener" data-track="indigo_click" data-loc="{loc}">{text}</a>'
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
'historic-front-dusk':'Front of the Historic Hotel Mac building at dusk, its red brick facade and corner entrance lit up',
'historic-front-evening':'The red brick Historic Hotel building on Washington Ave in the evening',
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
'roomtallyho2':'Living area with sofa, fireplace and built-in shelves in the Tally Ho Suite',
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
'hotel-fine-foods-sign':'Painted "Hotel Mac Fine Foods" sign on the side of the red brick building',
'roomraffles-2':'Queen bed with striped quilt, desk and armoire in the Raffles',
'roomraffles1':'Queen bed with striped quilt beside a desk and lamp in the Raffles',
'roomraffles2':'Bathroom with tub, striped curtain and arched mirror in the Raffles',
'roomtallyho':'King bed with purple bedding between two nightstands in the Tally Ho Suite',
'roomtallyho-1':'King bed and striped wallpaper in the Tally Ho Suite bedroom',
'roomtallyho-2':'Sofa, armchair and fireplace in the Tally Ho Suite living room',
'roomtallyho-3':'Living room fireplace with a view through to the bedroom in the Tally Ho Suite',
'roomtallyho-4':'Hallway from the entry into the Tally Ho Suite living room',
'roomtallyho-5':'Bathroom with jetted tub and vanity in the Tally Ho Suite',
'roomtallyho1':'King bed seen through the bedroom doorway in the Tally Ho Suite',
'roomtallyhobathroom':'Bathroom with glass walk-in shower in the Tally Ho Suite',
'roomannextwo2':'Glass shower and sink in the Annex 202 bathroom',
'roomannextwo4':'Writing desk, armchair and doorway to the bathroom in Annex 202',
'roomannexthree':'Queen bed, armchair and wood cabinet in Annex 203',
'roomannexthree2':'Queen bed and wall mirrors in Annex 203',
'roomannexthree3':'Glass-walled tile shower in the Annex 203 bathroom',
'carriage101':'Queen bed with blue bedding and a desk in Carriage House 101',
'carriage101-2':'Kitchenette with sink, coffee maker and a small dining table in Carriage House 101',
'carriage101-3':'Studio with dresser, TV and dining table in Carriage House 101',
'carriage101-4':'Kitchenette with stove, microwave and open shelving in Carriage House 101',
'roomcarriagehouse102':'Kitchenette and queen bed behind a half wall in Carriage House 102',
'roomcarriagehouse102-1':'Roll-in shower with grab bars and fold-down seat in Carriage House 102',
'roomcarriagehouse102-2':'Kitchenette with sink and microwave next to the bathroom door in Carriage House 102',
'roomcarriagehouse102-4':'Queen bed with red bedding and a TV cabinet in Carriage House 102',
'carriage103':'Kitchenette with stove and microwave by the windows in Carriage House 103',
'carriage103-1':'Queen bed with plaid blanket and French doors in Carriage House 103',
'carriage103-2':'Dresser, TV and dining table looking toward the kitchenette in Carriage House 103',
'carriage103-3':'Dining table and kitchenette with a door to the patio in Carriage House 103',
'carriage103-4':'Bathroom with glass shower in Carriage House 103',
'carriage103-5':'Door open to the private patio in Carriage House 103',
'carriage104-1':'Queen bed with red bedding and a red armchair in Carriage House 104',
'carriage104-2':'Dresser, TV and armchair across from the bed in Carriage House 104',
'carriage104-3':'Studio with kitchenette, dining table and bed in Carriage House 104',
'carriage104-4':'Kitchenette and dining table in Carriage House 104',
'carriage104-6':'Kitchenette, dining table and entry door in Carriage House 104',
'roomcarriagehouse105':'Sofa, coffee table and kitchen in Carriage House Suite 105',
'roomcarriagehouse105-1':'King bed and armchair in the Carriage House Suite 105 bedroom',
'roomcarriagehouse105-2':'Bathroom with glass shower in Carriage House Suite 105',
'roomcarriagehouse105-4':'Bedroom with dresser and TV looking into the kitchen in Carriage House Suite 105',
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
  summary='Queen bed and a sitting area next to a working fireplace. Full bath with bathtub and shower.',
  desc=['The HMS Wanderer sleeps two, with a queen bed and a sitting area next to a working fireplace.','The full bath has a bathtub and shower.'],
  facts=['Queen bed','Sitting area','Working fireplace','Full bath with bathtub and shower','Mini-fridge','Keurig','Safe for valuables','Luxurious robes','Wi-Fi','Cable TV','Free parking'],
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
  imgs=['roomraffles','roomraffles1','roomraffles-2','roomraffles2'],card='roomraffles'),
 dict(slug='the-tally-ho-suite',num='307',name='The Tally Ho Suite',short='Tally Ho Suite',bld='historic',sleeps=4,bed='King bed',
  summary='Separate sleeping area with a king bed, living room with sofa bed and fireplace, small office area and a Jacuzzi tub.',
  desc=['The Tally Ho Suite sleeps four. The king bed can be separated from the living area with pocket doors, and the living room has a sofa bed and a working fireplace. There is also a small office area with a desk.','The full bath has a Jacuzzi bathtub and a large separate glass shower.'],
  facts=['2-room suite','King bed (pocket doors to the living area)','Living room with sofa bed','Working fireplace','Small office area with desk','Jacuzzi tub and large separate glass shower','Mini-fridge','Microwave','Keurig','Safe for valuables','Luxurious robes','Wi-Fi','Cable TV','Free parking'],
  imgs=['roomtallyho','roomtallyho2','roomtallyho-2','roomtallyho-3','roomtallyho-1','roomtallyho1','roomtallyho-4','roomtallyho-5','roomtallyhobathroom'],card='roomtallyho2'),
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
  imgs=['roomannextwo1','roomannextwo4','roomannextwo2'],card='roomannextwo1',
  vfy='Annex 202: the old rooms page says "oversized shower", the room page says "glass shower". Used "glass shower"; confirm.'),
 dict(slug='annex-three',num='203',name='Annex 203',short='Annex 203',bld='annex',sleeps=2,bed='Queen bed',
  summary='Queen bed with a sitting area and a small desk area. Bathroom with glass shower.',
  desc=['Annex 203 sleeps two, with a queen bed, a sitting area and a small desk area.','The bathroom has a glass shower.'],
  facts=['Queen bed','Sitting area','Small desk area','Bathroom with glass shower','Mini-fridge','Keurig','Safe for valuables','Luxurious robes','Wi-Fi','Cable TV','Free parking'],
  imgs=['roomannexthree1','roomannexthree','roomannexthree2','roomannexthree3'],card='roomannexthree1',portrait=['roomannexthree2'],
  vfy='Annex 203: same shower wording conflict as Annex 202 (oversized vs glass). Used "glass shower"; confirm.'),
 dict(slug='the-carriage-house-101',num='101',name='Carriage House 101',short='Carriage House 101',bld='carriage',sleeps=2,bed='Queen bed',
  summary='Full studio with a queen bed, kitchen, dining area and a small office area with desk.',
  desc=['Carriage House 101 is set up like a modern studio apartment and sleeps two. It has a queen bed, a dining area, a kitchen with all kitchenware included, and a small office area with a desk.','The bathroom has a glass shower. The studio suits extended stays.'],
  facts=['Full studio','Queen bed','Kitchen (all kitchenware included)','Dining area','Small office area with desk','Bathroom with glass shower','Mini-fridge','Microwave','Keurig','Safe for valuables','Luxurious robes','Wi-Fi','Cable TV','Free parking'],
  imgs=['carriage101-1','carriage101','carriage101-3','carriage101-2','carriage101-4','carriagehouseexterior'],card='carriage101-1'),
 dict(slug='the-carriage-house-102',num='102',name='Carriage House 102 (ADA)',short='Carriage House 102 (ADA)',bld='carriage',sleeps=2,bed='Queen bed',
  summary='Our ADA room: a full studio with a queen bed, kitchen, dining area and an accessible shower with bench.',
  desc=['Carriage House 102 is our ADA room. It is set up like a modern studio apartment and sleeps two, with a queen bed, a dining area and a kitchen with all kitchenware included.','The bathroom has a handicap-accessible shower with a bench.'],
  facts=['ADA room','Full studio','Queen bed','Kitchen (all kitchenware included)','Dining area','Handicap-accessible shower with bench','Mini-fridge','Microwave','Keurig','Safe for valuables','Luxurious robes','Wi-Fi','Cable TV','Free parking'],
  imgs=['roomcarriagehouse102-3','roomcarriagehouse102-4','roomcarriagehouse102','roomcarriagehouse102-2','roomcarriagehouse102-1','carriagehouseexterior'],card='roomcarriagehouse102-3',
  vfy='Carriage House 102: old site shows both "Outdoor Patio" and "Rooftop Deck" on some Carriage House rooms; outdoor space left out of the copy. Also confirm ADA features beyond the accessible shower with bench, and service-animal wording (old site: ADA/Service Pet compliant room).'),
 dict(slug='carriage-house-103',num='103',name='Carriage House 103',short='Carriage House 103',bld='carriage',sleeps=2,bed='Queen bed',
  summary='Full studio with a queen bed, kitchen and dining area. Recently renovated bathroom with glass shower.',
  desc=['Carriage House 103 is set up like a modern studio apartment and sleeps two. It has a queen bed, a dining area and a kitchen with all kitchenware included.','The bathroom has a glass shower. The studio suits extended stays.'],
  facts=['Full studio','Queen bed','Kitchen (all kitchenware included)','Dining area','Bathroom with glass shower','Mini-fridge','Microwave','Keurig','Safe for valuables','Luxurious robes','Wi-Fi','Cable TV','Free parking'],
  imgs=['carriage103-6','carriage103-1','carriage103-2','carriage103','carriage103-3','carriage103-5','carriage103-4','carriagehouseexterior'],card='carriage103-6',
  vfy='Carriage House 103: old site lists both "Outdoor Patio" and "Rooftop Deck"; outdoor space left out of the copy until confirmed.'),
 dict(slug='carriage-house-104',num='104',name='Carriage House 104',short='Carriage House 104',bld='carriage',sleeps=2,bed='Queen bed',
  summary='Full studio with a queen bed, kitchen, small sitting area and dining area. Glass shower.',
  desc=['Carriage House 104 is set up like a modern studio apartment and sleeps two. It has a queen bed, a sitting area, a dining area and a kitchen with all kitchenware included.','The bathroom has a glass shower. The studio suits extended stays.'],
  facts=['Full studio','Queen bed','Kitchen (all kitchenware included)','Sitting area and dining area','Bathroom with glass shower','Mini-fridge','Microwave','Keurig','Safe for valuables','Luxurious robes','Wi-Fi','Cable TV','Free parking'],
  imgs=['carriage104-1','carriage104-2','carriage104-3','carriage104-4','carriage104-6','carriage104-5','carriagehouseexterior'],card='carriage104-1'),
 dict(slug='carriage-house-105',num='105',name='Carriage House Suite 105',short='Carriage House Suite 105',bld='carriage',sleeps=4,bed='King bed',
  summary='One-bedroom suite with a king bed, living room with sofa bed, kitchen and a glass shower.',
  desc=['Carriage House Suite 105 is set up like a modern one-bedroom apartment and sleeps four. It has a king bed, a sitting area, a living room with a sofa bed, and a kitchen with all kitchenware included.','The bathroom has a glass shower. The suite suits extended stays.'],
  facts=['1-bedroom suite','King bed','Living room with sofa bed','Kitchen (all kitchenware included)','Bathroom with glass shower','Mini-fridge','Microwave','Keurig','Safe for valuables','Luxurious robes','Wi-Fi','Cable TV','Free parking'],
  imgs=['roomcarriagehouse105-1','roomcarriagehouse105-3','roomcarriagehouse105','roomcarriagehouse105-4','roomcarriagehouse105-2','carriagehouseexterior'],card='roomcarriagehouse105-3',
  vfy='Carriage House 105: old site lists both "Outdoor Patio" and "Rooftop Deck"; outdoor space left out of the copy until confirmed.'),
]
BLD={
 'historic':dict(key='historic',name='Historic Hotel',addr='10 Cottage Ave',rooms='301-307',blurb='The 1911 red brick building on Washington Ave / Cottage Ave, with the named rooms and an elevator. The restaurant is on the main floor.'),
 'annex':dict(key='annex',name='Annex',addr='36 Railroad Ave',rooms='201-203',blurb='Three rooms in their own building on Railroad Ave: Annex Suite 201, a king suite that sleeps four with a living area and kitchenette, and rooms 202 and 203, each with a queen bed, a sitting area and a desk.'),
 'carriage':dict(key='carriage',name='Carriage House',addr='30 Railroad Ave',rooms='101-105',blurb='Curated for long stays: larger rooms with kitchenettes, in their own building on Railroad Ave. Four studios and a one-bedroom suite, 101 to 105. Room 102 is the ADA room. Dogs are welcome here only.'),
}
# Distinguishing details for rooms whose old-site text was identical. Every detail comes from this repo's own
# photo descriptions (ALT text) and room records; none is new. Owner to confirm (see docs/content/owner-questions.md).
DISTINCT={
 'the-hms-wanderer':('Queen bed with plaid bedding, a leather armchair and a working fireplace. Full bath with bathtub and shower.','The photos show plaid bedding, a leather armchair and an armoire beside the fireplace.'),
 'the-country-garden':('Queen bed with striped bedding, and a sitting area by the fireplace with built-in shelving. Full bath with bathtub and shower.','The photos show striped bedding and a sitting area with the fireplace and shelving.'),
 'the-coventry':('Queen bed with patterned bedding and a sitting area next to a vaulted window. Full bath with bathtub and shower.','The photos show patterned bedding on the queen bed.'),
 'the-highcliff':('Queen bed, armchair and armoire, with a sitting area next to a vaulted window. Full bath with bathtub and shower.','The photos show an armchair and an armoire beside the queen bed.'),
 'annex-two':('Queen bed with a sitting area and a writing desk by the bathroom door. Bathroom with glass shower.','The photos show a writing desk and armchair near the bathroom door.'),
 'annex-three':('Queen bed with a sitting area, a wood cabinet and wall mirrors. Bathroom with a glass-walled tile shower.','The photos show a wood cabinet, wall mirrors and a glass-walled tile shower.'),
}
for r in ROOMS:
    if r['slug'] in DISTINCT: r['summary'],extra=DISTINCT[r['slug']]; r['desc']=r['desc']+[extra]
for r in ROOMS: r['path']=f'/accommodation/{r["slug"]}/'
# Card (lead) photo chosen by hand from contact sheets of every available photo per room.
# Rule: wide bright bedroom shot with the bed visible, never a bathroom/closet/detail; for fireplace rooms bed + fireplace when a shot has both.
CARD_PHOTO={
 'the-bellows-suite':'bellows-king',            # only clear bed shot; other photos are the living room / bath
 'the-hms-wanderer':'roomhmswanderer-1',        # bed, fireplace and chair in one frame
 'the-country-garden':'roomcountrygarden2',     # fireplace + bed corner; different angle from Raffles (same bedding/carpet)
 'the-coventry':'coventry-bed',                 # was the bathroom; bed shot
 'the-highcliff':'roomhighcliff1',              # bed, wide
 'the-raffles':'roomraffles',                   # only photo
 'the-tally-ho-suite':'roomtallyho',            # king bed
 'annex-one':'roomannexone1',                   # bed with headboard
 'annex-two':'roomannextwo1',                   # bed, wide
 'annex-three':'roomannexthree1',               # bed
 'the-carriage-house-101':'carriage101-1',      # bed, windows, wide
 'the-carriage-house-102':'roomcarriagehouse102-3',  # bed and ADA layout
 'carriage-house-103':'carriage103-6',          # bed, wide
 'carriage-house-104':'carriage104-1',          # bed and armchair
 'carriage-house-105':'roomcarriagehouse105-1', # king bed
}
# Same card crop for all (3:2, object-fit cover); portrait sources get a focal point so the bed is not cut off.
CARD_POS={'bellows-king':'50% 62%','coventry-bed':'50% 66%'}
# Gallery order on each room page: lead, other bedroom angles, sitting area, fireplace, bathroom last.
IMG_ORDER={
 'the-bellows-suite':['bellows-king','roombellows-2','roombellows-1','roombellows-3','roombellows','roombellows1','roombellows3'],
 'the-hms-wanderer':['roomhmswanderer-1','roomhmswanderer1','roomhmswanderer','roomhmswanderer2'],
 'the-country-garden':['roomcountrygarden2','roomcountrygarden-1','roomcountrygarden1','roomcountrygarden','roomcountrygarden3'],
 'the-coventry':['coventry-bed','roomcoventry-1'],
 'the-highcliff':['roomhighcliff1','roomhighcliff','roomhighcliff-1','roomhighcliff2'],
 'annex-one':['roomannexone1','roomannexone-3','roomannexone-5','roomannexone6','roomannexone','roomannexone7','roomannexone2','roomannexone4'],
}
for r in ROOMS:
    r['card']=CARD_PHOTO[r['slug']]
    if r['slug'] in IMG_ORDER: r['imgs']=IMG_ORDER[r['slug']]
    assert r['imgs'][0]==r['card'] or r['slug'] in ('the-carriage-house-101','the-carriage-house-102','carriage-house-103','carriage-house-105','the-raffles','the-tally-ho-suite','annex-two','annex-three'),r['slug']
    if r['card'] not in r['imgs']: r['imgs']=[r['card']]+r['imgs']
    if r['imgs'][0]!=r['card']: r['imgs'].remove(r['card']); r['imgs'].insert(0,r['card'])
for r in ROOMS:
    if r['slug']=='the-bellows-suite': r['portrait']=['bellows-king']

def disp(r): return f'{r["name"]}, Room {r["num"]}' if r['bld']=='historic' else r['name']

# ---------- layout ----------
NAV=[('/rooms/','Rooms'),('/about/','About'),('/restaurant/','Restaurant'),('/around-town/','Around Town'),('/gallery/','Gallery'),('/contact-directions/','Contact')]
SEO=[('/hotel-near-chevron-richmond/','Hotel near Chevron, Richmond'),('/extended-stay-richmond-ca/','Extended stay in Richmond, CA'),('/hotel-near-kaiser-richmond/','Hotel near Kaiser, Richmond'),
 ('/group-rooms-east-bay/','Group rooms in the East Bay'),('/historic-hotel-point-richmond/','Historic hotel in Point Richmond'),('/fireplace-rooms-bay-area/','Fireplace rooms'),('/dog-friendly-hotel-point-richmond/','Dog-friendly hotel'),('/historic-hotel-vs-carriage-house-vs-annex/','Compare our three buildings')]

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
<nav class="nav" id="site-nav" aria-label="Main">{links}{book("Check availability","nav")}{indigo('/','nav','Indigo Stays','nav-indigo')}</nav>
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
<div><h2>Book</h2><p>Bookings are made through our secure reservation system.</p><p>{book("Check availability","footer")}</p>{booking_reassurance('footer')}</div>
</div>
<div class="legal"><p>Part of {indigo('/','footer')}, a small collection of stays in Point Richmond and Sonoma wine country.</p>
<p>BiancoVerde, the restaurant in the Historic Hotel building, is run by a separate business.</p>
<p>&copy; {YEAR} {SITE} &middot; <a href="/privacy/">Privacy</a></p></div>
</div></footer>'''

META_PIXEL_ID = ""  # Meta (Facebook/Instagram) Pixel ID. Empty = no pixel code is output anywhere.
def meta_head():
    if not META_PIXEL_ID: return ''
    i=META_PIXEL_ID
    return ("<script>!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');fbq('init','"+i+"');fbq('track','PageView');</script>\n"
            f'<noscript><img height="1" width="1" style="display:none" alt="" src="https://www.facebook.com/tr?id={i}&amp;ev=PageView&amp;noscript=1"></noscript>')
GTM_HEAD="""<script>window.dataLayer = window.dataLayer || []; dataLayer.push({site_version: 'new-2026'});</script>
@@META@@<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':
new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],
j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
})(window,document,'script','dataLayer','GTM-58499MVM');</script>"""
GTM_BODY='<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=GTM-58499MVM" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>'

def page(path,title,desc,body,og_img='hotel-mac-blue-sky',jsonld=None,preload=None,extra_body_end='',lastmod=None,sitemap=True):
    lastmod=lastmod or datetime.now().strftime('%Y-%m-%d')
    assert len(title)<=60,(path,len(title),title)
    assert len(desc)<=155,(path,len(desc),desc)
    canon=DOMAIN+path
    ogi=best(og_img)[0]; USED.add(og_img)
    jl=list(jsonld or [])
    if path!='/' and not any(j.get('@type')=='BreadcrumbList' for j in jl):
        crumb=re.split(r' \| | &mdash; ',title)[0]
        jl.append({'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[
          {'@type':'ListItem','position':1,'name':'Home','item':DOMAIN+'/'},
          {'@type':'ListItem','position':2,'name':html.unescape(crumb),'item':canon}]})
    ld=''.join(f'<script type="application/ld+json">{json.dumps(j,ensure_ascii=False)}</script>\n' for j in jl)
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
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/favicon-32.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<script>document.documentElement.className='js';</script>
{GTM_HEAD.replace('@@META@@',(meta_head()+chr(10)) if META_PIXEL_ID else '')}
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
    fp=os.path.join(OUT,path.lstrip('/'))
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
 ('Where do I park?',f'<p>Guests park in our gated lot at 21 Washington Ave. Plenty of street parking nearby too.</p>'),
 ('Are dogs allowed?',f'<p>Dogs are allowed only in the Carriage House rooms (101-105), not in the Historic Hotel building. A pet fee applies, so please call or text before you book. Room 102 is our ADA room. See the <a href="/dog-friendly-hotel-point-richmond/">dog-friendly page</a>.</p>'),
 ('Will I hear the trains?',f'<p>The hotel is near the rail line, so you may hear trains. We provide earplugs in the rooms. If a quiet night matters a lot to you, call or text us and we will help you choose a room.</p>'),
 ('Is there an elevator?',f'<p>Yes, the Historic Hotel building has an elevator.</p>'),
 ('Is the restaurant part of the hotel?',f'<p>BiancoVerde is in the Historic Hotel building but is run by a separate business. For its hours and reservations, call <a href="{BV_TEL}" data-track="call_click" data-loc="faq">{BV_PHONE}</a>. See the <a href="/restaurant/">restaurant page</a>.</p>'),
 ('Is smoking allowed?',f'<p>No. The Hotel Mac is a non-smoking hotel.</p>'),
 ('Do you offer group, business or extended-stay rates?',f'<p>Yes. Business, nonprofit and group rates are available on request, and we quote longer stays by phone or email. {contactline("faq")}</p>'),
]

def cta_block(title='Ready to book?',sub='Check live availability and rates in our secure reservation system.',loc='page'):
    return f'<div class="cta"><h2>{title}</h2><p>{sub}</p><div class="btn-row">{book("Check availability",loc)}<a class="btn btn-line" href="{TEL}" data-track="call_click" data-loc="{loc}">Call {PHONE}</a></div>{booking_reassurance(loc)}</div>'

# ---------- illustrated street map + building cards ----------
from urllib.parse import quote_plus
def maps_url(addr): return 'https://www.google.com/maps/search/?api=1&amp;query='+quote_plus(addr+', Point Richmond, CA 94801')

def pin(n,x,y,label,addr,kind='bld'):
    fill='#b8903a' if kind=='park' else '#1d2347'; txt='#1d2347' if kind=='park' else '#faf4e4'
    return (f'<a href="{maps_url(addr)}" rel="noopener" class="pin" aria-label="{label}, {addr}: open in Google Maps"><title>{label}, {addr}</title>'
            f'<g transform="translate({x} {y}) scale(1.22)"><ellipse cx="0" cy="1" rx="9" ry="3" fill="#1d2347" opacity=".18"/>'
            f'<path d="M0 0 C-7 -11 -16 -17 -16 -27 a16 16 0 1 1 32 0 C16 -17 7 -11 0 0Z" fill="{fill}" stroke="#faf4e4" stroke-width="2.5"/>'
            f'<circle cx="0" cy="-27" r="11.5" fill="none" stroke="{"#1d2347" if kind=="park" else "#d9bb74"}" stroke-width="1.5"/>'
            f'<text x="0" y="-21.5" text-anchor="middle" font-family="Georgia,serif" font-size="16" font-weight="700" fill="{txt}">{n}</text></g></a>')
def tag(x,y,t,anchor='middle',w=None,size=15.5):
    w=w or int(len(t)*size*0.56+14)
    rx={'middle':x-w/2,'end':x-w+7,'start':x-7}[anchor]
    return (f'<g><rect x="{rx:.0f}" y="{y-16}" width="{w}" height="24" rx="12" fill="#fffdf7" stroke="#d9c99a"/>'
            f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="system-ui,Arial,sans-serif" font-size="{size}" font-weight="700" fill="#1d2347">{t}</text></g>')

def tree(x,y,r=9): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="#c3c99f"/><circle cx="{x-2}" cy="{y-2}" r="{r*0.55:.1f}" fill="#d3d8b3"/>'

def map_svg():
    v1=verify('/contact-directions/','Illustrated map: exact positions of Annex and Carriage House on the Washington/Railroad block (Carriage House, 30, drawn slightly north of the Annex, 36). Drawn from a satellite view; check the placement.')
    v2=verify('/contact-directions/','Illustrated map: exact position of the gated guest lot at 21 Washington Ave on the Washington side of the Annex / Carriage House block. Check the placement.')
    v3='<!-- VERIFY: walking path hotel corner to Railroad Ave, label would be "about 2 min walk". NOT shown on the page; confirm the real time before adding any time or distance. -->'
    trees=''.join(tree(x,y,r) for x,y,r in [(506,150,10),(508,100,9),(486,336,12),(440,384,11),(420,436,10),(380,500,10),(470,490,11),(300,298,9),(232,288,8),(40,200,9),(18,128,8),(105,238,9),(225,12,9),(120,28,8),(30,330,9),(335,222,8)])
    ties=''
    return f'''<svg viewBox="0 0 680 600" role="img" aria-labelledby="mt md" xmlns="http://www.w3.org/2000/svg" class="map">
<title id="mt">Illustrated street map of the three Hotel Mac buildings</title>
<desc id="md">Cottage Avenue runs from the upper left to the lower right. Washington Avenue crosses it and runs up to the right toward Railroad Avenue. The Historic Hotel, 10 Cottage Ave, is on the north corner of Cottage and Washington. The Annex, 36 Railroad Ave, and the Carriage House, 30 Railroad Ave, are on the block between Washington and Railroad Avenue. Gated guest parking is at 21 Washington Ave. The rail line runs just east of Railroad Avenue. Masquers Playhouse is one block south of the hotel.</desc>
{v1}{v2}{v3}
<rect width="680" height="600" fill="#f4ead0"/>
<g transform="translate(0 56)">
<!-- neighbouring buildings -->
<g fill="#eadfbf" stroke="#d5c28f" stroke-width="1.5">
<polygon points="215,-60 335,-60 340,38 286,92 244,62"/>
<polygon points="-20,150 52,176 100,232 86,300 -20,300"/>
<polygon points="318,128 378,98 404,150 352,184"/>
<polygon points="226,168 322,140 340,196 296,246 256,278 214,222"/>
<polygon points="-20,330 58,330 84,520 -20,520"/>
<polygon points="306,340 400,340 400,520 306,520"/>
<polygon points="440,420 520,420 500,520 420,520"/>
</g>
<!-- Masquers Playhouse -->
<g><polygon points="140,314 262,310 286,470 148,470" fill="#e6d3a2" stroke="#b8903a" stroke-width="1.8"/><rect x="140" y="314" width="122" height="7" fill="#b8903a"/>
<text x="212" y="372" text-anchor="middle" font-family="Georgia,serif" font-size="16.5" font-weight="600" fill="#1d2347">Masquers</text><text x="212" y="390" text-anchor="middle" font-family="Georgia,serif" font-size="16.5" font-weight="600" fill="#1d2347">Playhouse</text></g>
<!-- rail line -->
<g><path d="M672,-20 L520,520" stroke="#8a6a21" stroke-width="14" stroke-dasharray="2.4 6.2" fill="none" opacity=".75"/>
<path d="M668,-20 L516,520" stroke="#4a4f6e" stroke-width="2" fill="none"/><path d="M676,-20 L524,520" stroke="#4a4f6e" stroke-width="2" fill="none"/></g>
<!-- roads: casing then fill -->
<g fill="none" stroke-linecap="butt" stroke-linejoin="round">
<g stroke="#d3c18c" stroke-width="31"><path d="M-14,392 L395,24 Q480,6 590,10"/><path d="M-26,48 L214,312"/><path d="M590,-20 L451,520"/><path d="M130,330 L62,520" stroke-width="22"/></g>
<g stroke="#fffdf7" stroke-width="26"><path d="M-14,392 L395,24 Q480,6 590,10"/><path d="M-26,48 L214,312"/><path d="M590,-20 L451,520"/><path d="M130,330 L62,520" stroke-width="17"/></g>
<g stroke="#e6d9b0" stroke-width="1.4" stroke-dasharray="9 9"><path d="M-14,392 L395,24 Q480,6 590,10"/><path d="M-26,48 L214,312"/><path d="M590,-20 L451,520"/></g>
</g>
{trees}
<!-- street names -->
<defs><path id="pw" d="M214,193 L380,40"/><path id="pc" d="M-2,74 L112,198"/><path id="pr" d="M517,262 L558,112"/><path id="pp" d="M90,440 L110,360"/><path id="pt" d="M556,200 L520,330"/></defs>
<g font-family="Georgia,serif" font-size="15.5" font-weight="600" fill="#1d2347" letter-spacing="2">
<text dy="4.5"><textPath href="#pw" startOffset="50%" text-anchor="middle">WASHINGTON AVE</textPath></text>
<text dy="4.5"><textPath href="#pc" startOffset="50%" text-anchor="middle">COTTAGE AVE</textPath></text>
<text dy="4.5"><textPath href="#pr" startOffset="50%" text-anchor="middle">RAILROAD AVE</textPath></text>
<text dy="4" font-size="12.5" letter-spacing="1.4"><textPath href="#pp" startOffset="50%" text-anchor="middle">PARK PL</textPath></text>
</g>
<text font-family="system-ui,Arial,sans-serif" font-size="12.5" font-weight="700" fill="#6b4f12" letter-spacing="2" dy="-12"><textPath href="#pt" startOffset="50%" text-anchor="middle">RAIL LINE</textPath></text>
<!-- guest lot -->
<g><polygon points="404,56 474,40 498,92 430,110" fill="#e3d7b6" stroke="#8a6a21" stroke-width="2.2" stroke-dasharray="7 5"/>
<path d="M418,58 L440,106 M432,54 L454,102 M446,50 L468,98 M460,46 L482,94" stroke="#fffdf7" stroke-width="2" opacity=".85"/></g>
<!-- Annex and Carriage House -->
<g transform="rotate(15.7 436 210)"><rect x="384" y="178" width="104" height="64" rx="3" fill="#2a3266" stroke="#1d2347" stroke-width="2"/><rect x="384" y="178" width="104" height="8" fill="#b8903a"/></g>
<g transform="rotate(15.7 432 275)"><rect x="384" y="246" width="96" height="58" rx="3" fill="#2a3266" stroke="#1d2347" stroke-width="2"/><rect x="384" y="246" width="96" height="8" fill="#b8903a"/></g>
<!-- Historic Hotel -->
<polygon points="64,116 119,65 207,161 152,212" fill="#1d2347" stroke="#1d2347" stroke-width="2" stroke-linejoin="round"/>
<polygon points="64,116 119,65 126,72 71,123" fill="#b8903a"/>
<!-- walking path -->
<path d="M180,190 L199,210 L214,222 L395,52 Q470,34 548,38 L537,128 L515,214 L503,262" fill="none" stroke="#8a6a21" stroke-width="3.2" stroke-dasharray="1 7.5" stroke-linecap="round" stroke-linejoin="round"/>
<!-- labels -->
{tag(126,46,"Historic Hotel","middle")}
{tag(364,196,"Carriage House","end")}
{tag(364,282,"Annex","end")}
{tag(452,128,"Guest parking","middle")}
<!-- pins -->
{pin(1,136,158,"Historic Hotel","10 Cottage Ave")}
{pin(3,436,214,"Carriage House","30 Railroad Ave")}
{pin(2,432,282,"Annex","36 Railroad Ave")}
{pin("P",452,92,"Gated guest parking","21 Washington Ave","park")}
</g>
<!-- compass -->
<g transform="translate(54 54) scale(1.2)"><circle r="23" fill="#fffdf7" stroke="#b8903a" stroke-width="2"/><polygon points="0,-17 6,6 0,2 -6,6" fill="#1d2347"/><polygon points="0,17 6,-6 0,-2 -6,-6" fill="#d9bb74" opacity=".9"/><text y="-28" text-anchor="middle" font-family="Georgia,serif" font-size="15" font-weight="700" fill="#1d2347">N</text></g>
</svg>'''

CARDS=[
 dict(n='1',key='historic',name='Historic Hotel',rooms='301&ndash;307',addr='10 Cottage Ave',img=('historic-front-dusk',None),
      facts=['Built in 1911, with an elevator','Seven named rooms. Fireplaces in 301, 302, 303 and 307','BiancoVerde restaurant on the main floor (a separate business)']),
 dict(n='2',key='annex',name='Annex',rooms='201&ndash;203',addr='36 Railroad Ave',img=('roomannexone','A room in the Annex: sitting area with sofa in Annex Suite 201'),
      facts=['Annex Suite 201: king suite that sleeps four, with a living area and kitchenette','Rooms 202 and 203: queen bed, sitting area and a desk']),
 dict(n='3',key='carriage',name='Carriage House',rooms='101&ndash;105',addr='30 Railroad Ave',img=('carriagehouseexterior',None),
      facts=['Curated for long stays: larger rooms with kitchenettes','Four studios and a one-bedroom suite; room 102 is the ADA room','Dogs are welcome here only']),
]
# ---------- "Which building is mine?" 3D finder ----------
# Ported from the ChatGPT prototype (Hotel-Mac-Entrance.html, Dec 2026). Footprints are in the
# ground-plan coordinates of FINDER_GROUND: [x, y, width, depth, height, angle_deg, colour].
FINDER_SITES=[
 dict(key='historic',name='Historic Hotel',addr='10 Cottage Ave',rooms='301-307',geo=[96,243,179,72,59,43,'#a5513b']),
 dict(key='carriage',name='Carriage House',addr='30 Railroad Ave',rooms='101-105',geo=[470,351,125,57,42,11.5,'#bdb8ac']),
 dict(key='annex',name='Annex',addr='36 Railroad Ave',rooms='201-203',geo=[447,411,118,33,25,11.5,'#908d7f']),
 dict(key='parking',name='Guest parking',addr='21 Washington Ave',rooms='Gated lot',geo=[494,208,0,0,0,0,'#193844']),
]
FINDER_GROUND=('<g transform="translate(-309 -110)">'
 '<g fill="#dfd4b7" stroke="#d3c39f" stroke-width="2"><path d="M400 260l82 -80 105 105 -78 80Z M487 170l47 -50 111 108 -47 45Z M516 535l40 -44 91 24 -16 65Z M579 464l67 -70 32 8 -21 80Z M685 357l68 14 -7 30 -68 -14Z M819 228l76 13 -11 39 -75 -14Z M464 580l39 -35 108 68 -115 15Z"/></g>'
 '<defs><path id="fw-wash" d="M347 631L810 127"/><path id="fw-cott" d="M141 206L422 475"/><path id="fw-rail" d="M872 611L984 103"/></defs>'
 '<g stroke="#fffcf6" fill="none" stroke-width="42"><use href="#fw-wash"/><use href="#fw-cott"/><use href="#fw-rail"/></g>'
 '<g fill="#49483b" font-size="16" letter-spacing="1.5" font-family="Georgia,serif"><text dy="5"><textPath href="#fw-wash" startOffset="44%">WASHINGTON AVE</textPath></text><text dy="5"><textPath href="#fw-cott" startOffset="46%">COTTAGE AVE</textPath></text><text dy="5"><textPath href="#fw-rail" startOffset="16%">RAILROAD AVE</textPath></text></g>'
 '<path d="M749 271L878 299 864 366 734 338Z" fill="#d3c9b0" stroke="#8e7745" stroke-dasharray="6 3" stroke-width="3"/>'
 '<g fill="#a4b08a"><circle cx="702" cy="311" r="13"/><circle cx="723" cy="390" r="9"/><circle cx="688" cy="446" r="10"/><circle cx="844" cy="516" r="9"/><circle cx="856" cy="427" r="12"/><circle cx="467" cy="193" r="12"/></g>'
 '</g>')
def finder():
    v=verify('/contact-directions/','3D building finder: guest entry at 10 Cottage Ave confirmed by owner (Dec 17 2026). Building footprints, heights and the exact dot position are approximate, traced from a 2024 aerial by the ChatGPT prototype.')
    groups=[('historic','Historic Hotel'),('annex','Annex'),('carriage','Carriage House')]
    opts=''.join('<optgroup label="'+lab+'">'+''.join(f'<option value="{r["num"]}" data-b="{k}">Room {r["num"]} &middot; {esc(r["short"])}</option>' for r in sorted(ROOMS,key=lambda r:r['num']) if r['bld']==k)+'</optgroup>' for k,lab in groups)
    data=json.dumps([dict(key=f['key'],name=f['name'],addr=f['addr'],rooms=f['rooms'],maps=maps_url(f['addr']).replace('&amp;','&'),geo=f['geo']) for f in FINDER_SITES])
    return (f'<figure class="diagram finder" id="finder" data-sites="{esc(data)}">'
      f'<div class="finder-bar"><label for="finder-room">Pick your room number</label><select id="finder-room"><option value="">Room number</option>{opts}</select></div>'
      f'<div class="finder-ctl" hidden><button type="button" data-f="reset">Overview</button><button type="button" data-f="flat" aria-pressed="false">2D view</button>'
      f'<button type="button" data-f="left" aria-label="Turn left">&#8630;</button><button type="button" data-f="right" aria-label="Turn right">&#8631;</button>'
      f'<button type="button" data-f="in" aria-label="Zoom in">+</button><button type="button" data-f="out" aria-label="Zoom out">&minus;</button></div>'
      f'<div class="finder-stage">{map_svg()}</div>'
      f'<template id="finder-ground">{FINDER_GROUND}</template>'
      f'<div class="finder-info" aria-live="polite"></div>'
      f'<figcaption>Illustrated map; shapes and heights are approximate. Drag to turn it. Your arrival message has the exact door and parking instructions.</figcaption>{v}</figure>')

def bcard(c):
    slug,alt=c['img']; alt=alt or ALT[slug]
    note='<span class="ph-note">A room in the Annex</span>' if c['key']=='annex' else ''
    facts=''.join(f'<li>{f}</li>' for f in c['facts'])
    return (f'<article class="bcard" id="bld-{c["key"]}"><div class="bph">{img(slug,alt,"(min-width:900px) 200px, 40vw")}{note}</div>'
            f'<div class="bbody"><div class="bhead"><span class="badge" aria-hidden="true">{c["n"]}</span><div><h3>{c["name"]}</h3><p class="brooms">Rooms {c["rooms"]}</p></div></div>'
            f'<ul class="bfacts">{facts}</ul>'
            f'<a class="bmap" href="{maps_url(c["addr"])}" rel="noopener">Open in Google Maps<span class="sr"> for {c["name"]}, {c["addr"]}</span></a></div></article>')

def buildings_section(h2tag='h2',link=True):
    more=' <a href="/contact-directions/#buildings">Directions and parking</a>' if link else ''
    cards=''.join(bcard(c) for c in CARDS)
    return f'''<section class="alt" id="buildings"><div class="wrap"><div class="narrow"><p class="eyebrow">Good to know before you arrive</p><{h2tag}>Where's my room?</{h2tag}><hr class="rule">
<p class="lead">Your room may be in one of three nearby buildings. We'll send your exact door, parking, and self-check-in instructions on arrival day.</p></div>
<div class="buildings">{finder()}
<div class="bcards">{cards}</div></div>
<div class="pstrip"><p><span class="pbadge" aria-hidden="true">P</span><span><strong>Gated guest lot at 21 Washington Ave.</strong> Plenty of street parking nearby too.</span></p><p>Arrival details for your building are sent on the day you arrive.{more}</p></div></div></section>'''


# ---------- structured data (schema.org JSON-LD) ----------
# One consistent entity graph: Hotel (#hotel) <- HotelRoom (<room path>#room) ; Restaurant (/restaurant/#restaurant) is containedInPlace the hotel.
# Coordinates: U.S. Census Geocoder match for "10 Cottage Ave, Point Richmond, CA 94801" (see docs/content/sources.md). No ratings, prices, stars, awards or availability.
HOTEL_ID=DOMAIN+'/#hotel'; RESTAURANT_ID=DOMAIN+'/restaurant/#restaurant'
HOTEL_GEO=(37.9273,-122.3848)
AMENITY_OK={'Fireplace','Working fireplace','Mini-fridge','Microwave','Keurig','Safe for valuables','Luxurious robes','Wi-Fi','Cable TV','Kitchen (all kitchenware included)','Small dining area and kitchenette','Dining area','Small office area with desk','Office area with desk'}
def _feat(name,value=True): return {"@type":"LocationFeatureSpecification","name":name,"value":value}
def hotel_ld(full=True):
    n={"@context":"https://schema.org","@type":"Hotel","@id":HOTEL_ID,"name":SITE_T,"url":DOMAIN+"/",
     "telephone":"+1-510-253-5088","email":EMAIL,
     "image":DOMAIN+"/images/"+best('hotel-mac-blue-sky')[0],
     "address":{"@type":"PostalAddress","streetAddress":"10 Cottage Ave","addressLocality":"Point Richmond","addressRegion":"CA","postalCode":"94801","addressCountry":"US"},
     "geo":{"@type":"GeoCoordinates","latitude":HOTEL_GEO[0],"longitude":HOTEL_GEO[1]},
     "hasMap":maps_url('10 Cottage Ave').replace('&amp;','&'),
     "checkinTime":"15:00","checkoutTime":"11:00","numberOfRooms":15,
     "petsAllowed":"Dogs are allowed in Carriage House rooms only; a pet fee applies.",
     "amenityFeature":[_feat("Gated guest parking lot"),_feat("Elevator in the Historic Hotel building"),_feat("Self check-in"),_feat("Wi-Fi in rooms"),_feat("Working fireplaces in rooms 301, 302, 303 and 307"),_feat("Non-smoking hotel")],
     "containsPlace":[{"@id":DOMAIN+r['path']+'#room'} for r in ROOMS]}
    return n
def room_ld(r):
    bed=[{"@type":"BedDetails","typeOfBed":r['bed'],"numberOfBeds":1}]
    if any('sofa bed' in f.lower() for f in r['facts']): bed.append({"@type":"BedDetails","typeOfBed":"Sofa bed","numberOfBeds":1})
    am=[_feat(f) for f in r['facts'] if f in AMENITY_OK]
    n={"@context":"https://schema.org","@type":"HotelRoom","@id":DOMAIN+r['path']+'#room',"name":disp(r),"url":DOMAIN+r['path'],
     "description":' '.join(r['desc']),"image":DOMAIN+"/images/"+best(r['card'])[0],
     "occupancy":{"@type":"QuantitativeValue","maxValue":r['sleeps'],"unitText":"guests"},"bed":bed,
     "containedInPlace":{"@id":HOTEL_ID}}
    if am: n["amenityFeature"]=am
    return n
def restaurant_ld():
    return {"@context":"https://schema.org","@type":"Restaurant","@id":RESTAURANT_ID,"name":"BiancoVerde","url":"https://www.biancoverdehotelmac.com/",
     "telephone":"+1-510-292-5991","containedInPlace":{"@id":HOTEL_ID},
     "description":"A restaurant in the Historic Hotel building, run by a business separate from the hotel."}
def _plain(h):
    t=html.unescape(re.sub(r'<[^>]+>','',h.replace('</p>',' ')))
    return re.sub(r'\s+',' ',t).strip()
def faq_ld(items):
    return {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":_plain(q),"acceptedAnswer":{"@type":"Answer","text":_plain(a)}} for q,a in items]}

# =============== HOME ===============
def reviews_section():
    with open(os.path.join(os.path.dirname(__file__),'reviews.json'),encoding='utf-8') as source:
        reviews=json.load(source)
    if not reviews: return ''
    from urllib.parse import urlparse
    items=[]
    for review in reviews:
        assert set(review)=={'source','reviewer','rating','date','text','url','topics'}
        assert isinstance(review['rating'],int) and 1<=review['rating']<=5
        assert isinstance(review['topics'],list) and all(isinstance(t,str) for t in review['topics'])
        assert urlparse(review['url']).scheme=='https'
        quote=esc(review['text']); attribution=esc(review['reviewer'])
        source=esc(review['source']); date=esc(datetime.strptime(review['date'],'%Y-%m').strftime('%B %Y'))
        url=esc(review['url']); rating=review['rating']
        items.append(f'<li class="review-item"><blockquote><p>{quote}</p><footer>{attribution} &middot; <a href="{url}" rel="noopener">{source}</a> &middot; {rating}/5 &middot; {date}</footer></blockquote></li>')
    dots=''.join(f'<button type="button" aria-label="Show review {i+1}" data-review-dot="{i}"></button>' for i in range(len(items)))
    return f'''<section class="reviews-section" aria-labelledby="reviews-heading"><div class="wrap narrow"><h2 id="reviews-heading">What guests say</h2><div class="reviews" data-reviews><ul class="review-list" aria-live="off">{''.join(items)}</ul><div class="review-controls"><button type="button" data-review-prev aria-label="Previous review">Previous</button><div class="review-dots">{dots}</div><button type="button" data-review-next aria-label="Next review">Next</button><button type="button" data-review-pause aria-pressed="false">Pause</button></div></div></div></section>'''

def home():
    date_verify=verify('/','OnRes date/guest URL parameter names are not documented on the public booking page (only ?property= is visible), so the homepage has a plain Check availability button to the unchanged URL instead of a date picker. If OnRes confirms the parameter names in writing, a date picker can be restored.')
    dates=f'''<div class="date-module" aria-label="Check availability"><h2>Check availability</h2><p>See live availability and rates in our secure reservation system. You choose your dates there.</p>{book("Check availability","hero")}{booking_reassurance('hero')}{date_verify}</div>'''
    hero=f'''<section class="hero" style="padding:0">{img("hotel-mac-blue-sky",ALT["hotel-mac-blue-sky"],"100vw",eager=True)}
<div class="wrap"><p class="eyebrow">Point Richmond, California</p><h1>Historic Point Richmond, with an easy arrival</h1>
<p>Choose from rooms for weekends, work crews and longer stays across three nearby buildings. Gated guest parking and self check-in help you settle in.</p>
<div class="btn-row">{book("Check availability","hero")}<a class="btn btn-line" href="/rooms/">See the rooms</a></div>{booking_reassurance('hero')}</div></section>'''
    why=f'''<section><div class="wrap"><div class="center"><p class="eyebrow">Why stay with us</p><h2>Easy to arrive, easy to settle in</h2><hr class="rule"></div>
<div class="grid g4">
<div class="feature"><h3>Walkable Point Richmond</h3><p>A quaint village-style community, within easy reach of the Bay Area. <a href="/around-town/">Around town</a></p></div>
<div class="feature"><h3>Gated guest parking</h3><p>Our gated lot is at 21 Washington Ave. Plenty of street parking nearby too.</p></div>
<div class="feature"><h3>Restaurant on the main floor</h3><p>BiancoVerde is on the main floor of the Historic Hotel, run by a separate business. <a href="/restaurant/">Read more</a></p></div>
<div class="feature"><h3>Self check-in</h3><p>Arrive from 3 PM. Your arrival details are sent on the day you arrive.</p></div>
</div></div></section>'''
    types=f'''<section class="alt"><div class="wrap"><div class="center"><p class="eyebrow">Our rooms</p><h2>Find the room that suits your stay</h2><hr class="rule"></div>
<div class="grid g3">
<article class="card"><a class="ph" href="/rooms/#historic" tabindex="-1" aria-hidden="true">{img("roomhmswanderer-1",ALT["roomhmswanderer-1"])}</a><div class="body"><span class="tag">Historic Hotel &middot; 301&ndash;307</span><h3><a href="/rooms/#historic">The named rooms</a></h3><p>Seven rooms and suites with names like the Bellows Suite and the Tally Ho Suite, in the 1911 brick building. The Historic Hotel has an elevator.</p><a class="more" href="/rooms/#historic">See the Historic rooms</a></div></article>
<article class="card"><a class="ph" href="/rooms/#annex" tabindex="-1" aria-hidden="true">{img("roomannexone1",ALT["roomannexone1"])}</a><div class="body"><span class="tag">Annex &middot; 201&ndash;203</span><h3><a href="/rooms/#annex">The Annex</a></h3><p>Three rooms in their own building: Annex Suite 201, a king suite that sleeps four, and rooms 202 and 203 with a desk for working trips.</p><a class="more" href="/rooms/#annex">See the Annex rooms</a></div></article>
<article class="card"><a class="ph" href="/rooms/#carriage-house" tabindex="-1" aria-hidden="true">{img("carriagehouseexterior",ALT["carriagehouseexterior"])}</a><div class="body"><span class="tag">Carriage House &middot; 101&ndash;105</span><h3><a href="/rooms/#carriage-house">The Carriage House</a></h3><p>Curated for long stays: larger rooms with kitchenettes, four studios and a one-bedroom suite. Dogs are welcome in this building.</p><a class="more" href="/rooms/#carriage-house">See the Carriage House rooms</a></div></article>
</div></div></section>'''
    around=f'''<section><div class="wrap"><div class="split"><div>{img("the-hotel-mac",ALT["the-hotel-mac"],"(min-width:860px) 540px, 92vw")}</div>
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
    def icard(slug,alt,t,facts,place,cta,path):
        url=f'{INDIGO}{path}?utm_source=thehotelmac&amp;utm_medium=referral&amp;utm_campaign=home_section'
        return (f'<article class="icard"><a class="icard-link" href="{url}" rel="noopener" data-track="indigo_click" data-loc="home_section">'
          f'<span class="ph">{img(slug,alt,sizes="(min-width:900px) 560px, 92vw")}</span>'
          f'<span class="body"><span class="place-name">{place}</span><h3>{t}</h3><span class="ifacts">{facts}</span><span class="more">{cta}<span aria-hidden="true"> &rarr;</span></span></span></a></article>')
    ind=f'''<section class="indigo-sec" aria-labelledby="indigo-h"><div class="indigo-band">{img("indigo-vineyard","Rows of grapevines on a sunlit hillside in Santa Rosa",sizes="100vw")}
<div class="wrap"><div class="indigo-copy"><p class="eyebrow">Sonoma wine country</p><h2 id="indigo-h">Part of Indigo Stays</h2><p class="lead">A small family of stays in Point Richmond and Sonoma wine country. Two homes among the hills and vineyards of Santa Rosa.</p>
{indigo("/","home_section","Explore Indigo Stays","btn")}</div></div></div>
<div class="wrap"><div class="indigo-cards">{icard("indigo-farmhouse-view","View from the Farmhouse Villa deck over green hills","Farmhouse Villa","3 bedrooms &middot; 2 baths &middot; sleeps 8","Santa Rosa","See the Farmhouse Villa","/farmhouse.html")}{icard("indigo-aerial","Aerial view of the Indigo Retreat with its pool and grounds","Indigo Retreat","4 bedrooms &middot; 3 baths &middot; sleeps 8","Pool and vines on 11 acres &middot; Santa Rosa","See the Indigo Retreat","/indigo.html")}</div></div></section>'''
    review_verify=verify('/','Before publishing each guest review, owner confirms it is current and its platform terms allow display here.')
    body=hero+f'<section class="dates-section"><div class="wrap">{dates}</div></section>'+why+review_verify+reviews_section()+buildings_section()+types+around+groups+faq+ind
    ld=[hotel_ld(),faq_ld(FAQS[:5])]
    page('/',"Hotel Mac & Suites | Historic Hotel, Point Richmond CA","Historic 1911 hotel in Point Richmond, CA. 15 rooms in three buildings, gated parking, self check-in and a restaurant on the main floor.",body,jsonld=ld,preload=best('hotel-mac-blue-sky')[0] if False else None)

# =============== ROOMS INDEX ===============
FILTERS=[('sleeps4','Sleeps 4'),('kitchenette','Kitchenette'),('fireplace','Fireplace'),('dogs','Dog-friendly'),('ada','ADA'),('longstay','Long stay / desk')]
def room_filters(r):
    facts=' '.join(r['facts']).lower()
    found=[]
    if r['sleeps']>=4: found.append('sleeps4')
    if 'kitchen' in facts: found.append('kitchenette')
    if 'fireplace' in facts: found.append('fireplace')
    if r['bld']=='carriage': found.append('dogs')
    if 'ada room' in facts: found.append('ada')
    if 'desk' in facts or 'extended stays' in ' '.join(r['desc']).lower(): found.append('longstay')
    return found
def room_card(r):
    filters=room_filters(r)
    badges=''.join(f'<li>{label}</li>' for key,label in FILTERS if key in filters)
    return f'''<article class="card room-card" data-room-filters="{' '.join(filters)}"><a class="ph" href="{r["path"]}" tabindex="-1" aria-hidden="true">{img(r["card"],ALT[r["card"]]).replace("<img","<img style=\"object-position:"+CARD_POS.get(r["card"],"50% 50%")+"\"",1)}</a><div class="body"><span class="tag">Room {r["num"]} &middot; sleeps {r["sleeps"]}</span><h3><a href="{r["path"]}">{r["name"]}</a></h3><p>{r["summary"]}</p><ul class="room-badges" aria-label="Room features">{badges}</ul><a class="more" href="{r["path"]}">Room details</a></div></article>'''
def rooms_index():
    out=pagehero('Rooms &amp; suites','Fifteen rooms across three buildings in Point Richmond. Choose by building, then check availability.','The Hotel Mac')
    out+='<section><div class="wrap"><div class="notice"><p><strong>Rooms are in three nearby buildings.</strong> The Historic Hotel (301&ndash;307) is on Washington Ave / Cottage Ave. The Annex (201&ndash;203) and Carriage House (101&ndash;105) are separate buildings on Railroad Ave. <a href="/contact-directions/#buildings">Find your room on the map</a>. Not sure which building? <a href="/historic-hotel-vs-carriage-house-vs-annex/">Compare the three buildings</a>.</p></div>'
    out+='<div class="room-filters" role="group" aria-label="Filter rooms"><p>Find a room by feature</p>'+''.join(f'<button type="button" class="chip" data-room-filter="{key}" aria-pressed="false">{label}</button>' for key,label in FILTERS)+'<button type="button" class="btn-link" data-room-clear hidden>Clear filters</button><p class="room-filter-status" aria-live="polite"></p></div>'
    ids={'historic':'historic','annex':'annex','carriage':'carriage-house'}
    for k,b in BLD.items():
        rs=[r for r in ROOMS if r['bld']==k]
        out+=f'<div class="room-group"><h2 id="{ids[k]}" style="margin-top:2.6rem">{b["name"]} <span style="font-size:.6em;color:var(--brass-d)">rooms {b["rooms"].replace("-","&ndash;")}</span></h2><p>{b["addr"]}. {b["blurb"]}</p><div class="grid g3">{"".join(room_card(r) for r in rs)}</div></div>'
    out+=f'<p style="margin-top:2rem">Business, nonprofit and group rates are available on request. {contactline("rooms")}</p>'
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
    where+=f' <a href="/contact-directions/?room={r["num"]}#buildings">See it on the 3D map</a>.'
    extra=''
    if False:
        extra=''
    if r['bld']=='historic':
        extra+=verify(r['path'],f'{r["name"]} = Room {r["num"]}: the name-to-number mapping for the Historic rooms was supplied in the build brief, not found on the old site. Confirm.') if False else ''
    comments=''
    if r['bld']=='historic' and i==0: pass
    if r.get('vfy'): comments+=verify(r['path'],r['vfy'])
    comments+=verify(r['path'],'"Free parking" is carried over from the old site. Confirm guests still park free in the gated lot.') if i==0 else ''
    if r['bld']=='carriage':
        comments+=verify(r['path'],'Carriage House rooms: kitchenware and kitchen are carried over from the old site; confirm still accurate.') if r['slug']=='the-carriage-house-101' else ''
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
<h2>Room facts</h2><ul class="ifacts">{facts}</ul>
<h2>Where to find it</h2><p>{where}</p><p>Check-in is at 3 PM and check-out is at 11 AM. Self check-in: arrival details are sent on the day of arrival. The hotel is near the rail line, so you may hear trains; earplugs are provided.</p>
<p>More rooms in this building:</p><ul class="related">{rel}</ul>{pager}</div>
<aside class="aside"><h3>Book {esc(name)}</h3><dl class="kv"><dt>Room</dt><dd>{r["num"]}</dd><dt>Building</dt><dd>{b["name"]}, {b["addr"]}</dd><dt>Sleeps</dt><dd>{r["sleeps"]}</dd><dt>Bed</dt><dd>{r["bed"]}</dd></dl>
<p>{book("Check availability","room")}</p>{booking_reassurance('room')}<p>Or email {mail(EMAIL,"room")}.</p></div></aside></div></div></section>'''
    ld=[room_ld(r),{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
      {"@type":"ListItem","position":1,"name":"Home","item":DOMAIN+"/"},
      {"@type":"ListItem","position":2,"name":"Rooms","item":DOMAIN+"/rooms/"},
      {"@type":"ListItem","position":3,"name":name,"item":DOMAIN+r['path']}]}]
    title=f'{disp(r) if r["bld"]=="historic" else r["name"]} | {SITE_T}'
    if len(title)>60: title=f'{r["short"]} {r["num"] if r["bld"]=="historic" else ""} | {SITE_T}'.replace('  ',' ')
    d=f'{name} at the Hotel Mac in Point Richmond. {r["bed"]}, sleeps {r["sleeps"]}. {b["name"]}, {b["addr"]}.'
    page(r['path'],title,d[:155],body,og_img=r['card'],jsonld=ld)

def fig(slug,caption,sizes):
    return f'<figure>{img(slug,ALT[slug],sizes)}<figcaption>{caption}</figcaption></figure>'
def about_photos():
    # Hotel's own photos of the 1911 Historic Hotel: exterior at dusk, rooftop sign, and a fireplace suite.
    return ('<div class="about-photos">'
      +fig("historic-front-dusk","The Historic Hotel, built in 1911, at dusk.","(min-width:860px) 540px, 92vw").replace("<figure>",'<figure class="lead">',1)
      +fig("the-hotel-mac","The Hotel Mac sign on the roofline.","(min-width:860px) 270px, 46vw")
      +fig("roombellows-1","The Bellows Suite, Historic Hotel.","(min-width:860px) 270px, 46vw")+'</div>')
def about_interiors():
    sz="(min-width:860px) 360px, 92vw"
    return (fig("roomtallyho2","The Tally Ho Suite in the Historic Hotel.",sz)
      +fig("roomcountrygarden","The Country Garden in the Historic Hotel.",sz)
      +fig("roomhmswanderer","The HMS Wanderer in the Historic Hotel.",sz))

# =============== ABOUT ===============
def about():
    REWRITES.append('About: history text lightly edited from the old About page. Dropped the sentences about the restaurant having "new owners" and its "seasonal menus / full bar" (restaurant is now a separate business; spec says no menu claims). Kept the 1911, McAfee, Duncan Hines, 1971 fire and 1978 reopening history as stated.')
    body=pagehero('About the Hotel Mac','A 1911 red brick hotel in the heart of Point Richmond, restored to its original purpose.','Our story')+f'''<section><div class="wrap"><div class="split"><div class="prose"><h2>A hotel since 1911</h2>
<p>Built in 1911, the historic Hotel Mac has been restored to its original purpose as a quality hostelry and is listed in the National Register of Historic Places. This three-story red brick building is in the heart of Point Richmond, a quaint village-style community with easy access to all of the Bay Area.</p>{verify('/about/','National Register of Historic Places listing: the owner has not confirmed it. Wording is carried over from the old site; confirm the listing (and exact name) before launch.')}
<p>The Hotel Mac is a good base for work or play. Our rooms are appointed with robes, a small refrigerator, cable TV, Wi-Fi, free parking and a safe for valuables, and some have a cozy fireplace. Beds are queen size unless the room description says otherwise.</p>
<p>We want every guest to feel looked after, and we look forward to welcoming you.</p>
<div class="btn-row">{book("Check availability","page")}<a class="btn btn-line" href="/rooms/">See the rooms</a></div>{booking_reassurance('page')}</div>
{about_photos()}</div></div></section>
<section class="alt"><div class="wrap narrow prose"><p class="eyebrow">History</p><h2>The history of the Hotel Mac</h2><hr class="rule">
<p>The three-story hotel was originally built in 1911 and was called the Colonial Hotel. When it first opened, it served diners and boarders, many of them employed at Standard Oil.</p>
<p>In the 1930s, M.V. McAfee, a former manager of the Claremont Hotel, bought the hotel and renamed it Hotel Mac. The food in the main dining room was acclaimed by Duncan Hines as one of the exceptional dining establishments in the country.</p>
<p>With the growth of the city and the start of World War II, the Hotel Mac lost its character and most of its following. A fire closed it in 1971.</p>
<p>In early 1978, Bill Burnett and Griff Brazil, with other interested parties, formed a corporation to reopen the Hotel Mac as a fine dining establishment. Great effort and attention to detail went into restoring and renovating the building to its original state. The stained-glass windows were replaced and the existing wine cellar was restocked. After 35 years, Bill and Griff retired.</p>
<p>Today the Historic Hotel has seven named rooms and suites, and the restaurant on the main floor is run by a separate business. <a href="/historic-hotel-point-richmond/">More about staying in the Historic Hotel</a>.</p>
{verify('/about/','About page history is carried over from the old site (dates, names, Duncan Hines). Confirm it is still the story the owner wants told, and add current ownership/renovation history if desired.')}</div>
<div class="wrap"><div class="photo-row">{about_interiors()}</div></div></section>
<section><div class="wrap">{cta_block()}</div></section>'''
    page('/about/','About the Hotel Mac | Built 1911, Point Richmond',"The Hotel Mac was built in 1911 as the Colonial Hotel and is listed in the National Register of Historic Places. Read its history.",body,og_img='the-hotel-mac')

# =============== RESTAURANT ===============
def restaurant():
    REWRITES.append('Restaurant: old page text (re-open announcement, "fine Italian cuisine", changing menu) replaced with a short neutral intro. No hours or menu stated. Old phone (510) 374-6511 replaced with (510) 292-5991. Old restaurant address (50 Washington Avenue) not used.')
    body=pagehero('BiancoVerde at the Hotel Mac','A restaurant in the Historic Hotel building, run by a separate business.','Restaurant')+f'''<section><div class="wrap"><div class="split"><div class="prose"><h2>BiancoVerde in the Historic Hotel</h2>
<p>BiancoVerde is on the main floor of the Historic Hotel at 10 Cottage Ave. It is run by its own business, separate from the hotel, so please contact the restaurant directly for hours, menus and reservations.</p>
<dl class="kv"><dt>Restaurant phone</dt><dd><a href="{BV_TEL}" data-track="call_click" data-loc="page">{BV_PHONE}</a></dd><dt>Website</dt><dd><a href="https://www.biancoverdehotelmac.com/" rel="noopener">biancoverdehotelmac.com</a></dd></dl>
<p>For rooms, call or text the hotel at {call(PHONE,"page")}.</p>
{verify('/restaurant/','Confirm the BiancoVerde website URL (https://www.biancoverdehotelmac.com/ came from the old site) and whether to link it. Hours and menu intentionally not stated.')}
<div class="btn-row">{book("Check availability","page")}</div>{booking_reassurance('page')}</div>
<div>{img("hotel-mac-blue-sky",ALT["hotel-mac-blue-sky"],"(min-width:860px) 540px, 92vw")}</div></div></div></section>'''
    page('/restaurant/','BiancoVerde Restaurant | The Hotel Mac & Suites','BiancoVerde is the restaurant on the main floor of the Hotel Mac, run by a separate business. Phone (510) 292-5991.',body,og_img='hotel-mac-blue-sky',jsonld=[restaurant_ld()])

# =============== AROUND TOWN ===============
# Around Town planner data. Facts only from the owner-approved list; rules are approximate.
# rule types: daily | days (days=sure dow list 0=Sun, months=[from,to], maybe=[dow], maybeq=qualifier) |
#             nth (dow, nth, months) | check (badge text, optional hl={days,note})
PLACES=[
 dict(name='Masquers Playhouse',addr='105 Park Place',where='105 Park Place, directly across from the hotel',
  desc='Community theatre with five shows a season. The 2026 season starts in February.',
  when='Show nights during a run: Fri and Sat evenings, some Sunday matinees.',
  rule=dict(type='days',days=[5,6],maybe=[0],maybeq='some matinees'),tags=['walkable'],site='https://masquers.org'),
 dict(name='Point Richmond Music free summer concerts',addr='Park Place & Washington Ave',where='Park Place & Washington Ave',
  desc='Free summer concerts in the village. Bring a jacket.',
  when='Second Friday of each month, June to September, about 5:30 to 8 p.m.',
  rule=dict(type='nth',dow=5,nth=2,months=[6,9]),tags=['walkable','free','kids'],site='https://pointrichmondmusic.org'),
 dict(name='Richmond Plunge',addr='1 East Richmond Ave',where='1 East Richmond Ave',
  desc='Historic 1926 indoor pool with lap and recreation areas.',
  when='Hours vary. Check the city schedule.',
  rule=dict(type='check',badge='Check city schedule'),tags=['walkable','kids'],site='https://richmondca.gov/2140/Richmond-Plunge'),
 dict(name='Historic district walk',addr='Washington Ave & Park Place',where='The village around Washington Ave and Park Place',
  desc='A national historic district of early-1900s buildings, a block from the hotel.',
  when='Open daily.',
  rule=dict(type='daily'),tags=['walkable','free'],site='https://www.pointrichmond.com/',sitelabel='pointrichmond.com',nohours=True),
 dict(name='Miller/Knox Regional Shoreline',addr='900 Dornan Drive',where='900 Dornan Drive, through the tunnel',
  desc='Views of the bay and bridges. The mile-long paved Ferry Point Loop circles a lagoon and is stroller and wheelchair friendly. There is a steeper climb to Nicholls Knob.',
  when='Open daily, 5 a.m. to 10 p.m. No fees.',
  rule=dict(type='daily'),tags=['shoreline','free','kids'],site='https://ebparks.org/parks/miller-knox'),
 dict(name='Keller Beach',addr='Miller/Knox Regional Shoreline',where='North end of Miller/Knox',
  desc='A small sandy beach for wading and swimming. No lifeguards. Picnic tables and restrooms nearby.',
  when='Open daily.',
  rule=dict(type='daily'),tags=['shoreline','free','kids'],site='https://ebparks.org/recreation/swimming/keller-beach'),
 dict(name='Golden State Model Railroad Museum',addr='900-A Dornan Drive',where='900-A Dornan Drive, in Miller/Knox',
  desc='10,000 square feet of N, HO and O scale layouts.',
  when='Trains run Sundays, noon to 5 p.m., April to December. Also open some Saturdays and Wednesdays, without trains running.',
  rule=dict(type='days',days=[0],months=[4,12],maybe=[6,3],maybeq='some, no trains running'),tags=['shoreline','kids'],site='https://gsmrm.org'),
 dict(name='Rosie the Riveter WWII Home Front National Historical Park visitor center',short='Rosie the Riveter visitor center',addr='1414 Harbour Way South',where='1414 Harbour Way South, Richmond waterfront (short drive)',
  desc='Free admission. On most Fridays you can meet real WWII Home Front workers (call ahead).',
  when='Check NPS hours. Fridays are the day to meet Home Front workers.',
  rule=dict(type='check',badge='Check NPS hours',hl=dict(days=[5],note='Home Front workers most Fridays, call ahead')),tags=['wwii','free','kids'],site='https://www.nps.gov/rori/'),
 dict(name='SS Red Oak Victory',addr='1337 Canal Blvd, Berth 5',where='1337 Canal Blvd, Berth 5',
  desc='The last surviving ship built in the Kaiser shipyards. Suggested $10 donation. Steep gangway; not ADA accessible.',
  when='Tours Sundays, 10 a.m. to 4 p.m.',
  rule=dict(type='days',days=[0]),tags=['wwii'],site='https://redoakvictory.us'),
 dict(name='Ferry to San Francisco',addr='Richmond Ferry Terminal, 1453 Harbour Way S',where='Richmond Ferry Terminal, 1453 Harbour Way S (near the Rosie the Riveter center)',
  desc='About 35 minutes to the Downtown SF Ferry Building.',
  when='Daily service.',
  rule=dict(type='daily'),tags=['ferry'],site='https://sanfranciscobayferry.com/richmond-ferry-route'),
]
PLACES.append(dict(name='Sonoma wine country stays',other=True,tags=['daytrip'],desc='Two Indigo Stays homes in Santa Rosa, sleeping up to 8.'))
TAGNAMES={'daytrip':'Day trips','walkable':'Walkable','shoreline':'Shoreline','wwii':'WWII history','ferry':'San Francisco by ferry','kids':'Good with kids','free':'Free'}
CHIPS=[('walkable','Walkable from the hotel'),('shoreline','Shoreline'),('wwii','WWII history'),('ferry','San Francisco by ferry'),('kids','Good with kids'),('free','Free')]
def place_maps(pl):
    return 'https://www.google.com/maps/search/?api=1&amp;query='+quote_plus(pl['name']+' '+pl['addr']+', Richmond, CA')
def when_p(pl,badge):
    w=pl['when']
    if badge=='Open daily' and w.startswith('Open daily'):
        w=w[len('Open daily'):].lstrip('.,; ')
        w=w[:1].upper()+w[1:]
    return f'<p class="when">{esc(w)}</p>' if w else ''
def place_card(pl):
    if pl.get('other'):
        return (f'<article class="place" data-tags="daytrip" data-rule="{esc(json.dumps(dict(type="other",badge="Another Indigo Stay"),separators=(",",":")))}"><h3>{esc(pl["name"])}</h3>'
          f'<ul class="tags" aria-label="Tags"><li>Day trips</li></ul><p class="plb-wrap"><span class="plb other" data-badge>Another Indigo Stay</span></p>'
          f'<p class="desc">{esc(pl["desc"])}</p><p class="note">{indigo("/","around_town","See Indigo Stays")}</p></article>')
    tags=''.join(f'<li>{TAGNAMES[t]}</li>' for t in pl['tags'])
    r=pl['rule']
    badge='Open daily' if r['type']=='daily' else ''
    bcls='plb daily' if badge else 'plb'
    hid='' if badge else ' hidden'
    lab=pl.get('sitelabel','official site')
    note=f'Check hours before you go' if not pl.get('nohours') else 'Local info'
    return (f'<article class="place" data-tags="{" ".join(pl["tags"])}" data-rule="{esc(json.dumps(r,separators=(",",":")))}">'
      f'<h3>{esc(pl["name"])}</h3><ul class="tags" aria-label="Tags">{tags}</ul>'
      f'<p class="plb-wrap"><span class="{bcls}" data-badge{hid}>{badge}</span></p>'
      f'<p class="where">{esc(pl["where"])}</p><p class="desc">{esc(pl["desc"])}</p>'
      f'{when_p(pl,badge)}'
      f'<p class="note">{note}: <a href="{pl["site"]}" rel="noopener">{lab}</a><span aria-hidden="true"> &middot; </span><a href="{place_maps(pl)}" rel="noopener">Open in Maps</a></p></article>')
def planner():
    chips=''.join(f'<button type="button" class="chip" data-chip="{k}" aria-pressed="false">{v}</button>' for k,v in CHIPS)
    cards=''.join(place_card(p) for p in PLACES)
    return f"""<section class="alt planner-sec" id="planner-sec"><div class="wrap">
<p class="eyebrow">Plan your stay</p><h2>What's on during your stay</h2><span class="rule"></span>
<div class="planner" id="planner">
<div class="planner-controls">
<div class="pdates"><div class="pfield"><label for="pl-arrive">Arrive</label><input type="date" id="pl-arrive"></div>
<div class="pfield"><label for="pl-leave">Leave</label><input type="date" id="pl-leave"></div>
<button type="button" class="btn btn-line btn-sm" id="pl-weekend">This weekend</button>
<button type="button" class="btn-link" id="pl-cleardates" hidden>Clear dates</button></div>
<div class="pchips" role="group" aria-label="Filter places">{chips}<button type="button" class="btn-link" id="pl-clearchips" hidden>Clear filters</button></div>
</div>
<div id="pl-results" class="presults" aria-live="polite" aria-atomic="false">
<p class="pstatus" id="pl-status">Showing all 11 places.</p>
<p class="pempty" id="pl-empty" hidden>Nothing matches every filter you picked. Try clearing one.</p>
<div class="pgrid" id="pl-grid">{cards}</div></div>
<div class="pbook"><p><strong>Like what's on?</strong> Check availability for these dates.</p>{book("Check availability for these dates","around-town-planner")}{booking_reassurance('around-town-planner')}</div>
<p class="pfine">As of Nov 2026. Schedules are approximate and can change, and the planner only looks at days of the week and months, including your leave day. Always check hours before you go.</p>
</div></div></section>"""

def around():
    REWRITES.append('Around Town: the old page had one sentence and a link to pointrichmond.com. The page now has an interactive "What\'s on during your stay" planner (data in PLACES in build.py, owner-approved facts only) above the short old text.')
    VERIFY.append(('/around-town/','Around Town planner: verify place schedules each season (data array in build.py).'))
    VERIFY.append(('/around-town/','Place cards are text-only: no hotel-owned or Wikimedia Commons (public domain / CC BY / CC BY-SA) photos of these places were available to the build. Supply owned photos or licensed Commons files with credits to add them.'))
    VERIFY.append(('/around-town/',"Owner's 3-business local perk pilot can be added as a 'Hotel Mac guest perks' filter."))
    body=pagehero('Around Point Richmond','A small historic village on the bay, with the hotel in the middle of it.','Around town')+f"""<section><div class="wrap narrow prose"><h2>Welcome to Point Richmond</h2>
<p>Point Richmond is a small historic village on the bay, and the Hotel Mac is right in the middle of it. Below is a simple way to see what is on during your stay, from theatre across the street to the shoreline, WWII history and the ferry to San Francisco.</p></div></section>
{planner()}
<section><div class="wrap narrow prose"><h2>More about the village</h2>
<p>The Hotel Mac sits in the heart of Point Richmond, a quaint village-style community that is easy to walk around and within easy access to all of California's Bay Area.</p>
<p>For what is happening around town, visit <a href="https://www.pointrichmond.com/" rel="noopener">pointrichmond.com</a>.</p>
<h2>Close to the hotel</h2>
<ul><li><strong>Dinner in the building.</strong> BiancoVerde is on the main floor of the Historic Hotel, run by a separate business. <a href="/restaurant/">Restaurant details</a></li>
<li><strong>Parking.</strong> Our gated guest lot is at 21 Washington Ave. Plenty of street parking nearby too.</li>
<li><strong>Getting here.</strong> <a href="/contact-directions/#directions">Directions from Oakland and Marin</a></li></ul>
<h2>Explore from Point Richmond</h2>
<div class="town-links"><div><h3>Restaurants</h3><p>BiancoVerde is in the hotel building; ask us about other local choices.</p></div><div><h3>Bay Trail</h3><p>Ask us which shoreline route fits your plans.</p>{verify('/around-town/','Confirm the nearest Bay Trail access point and route before adding directions.')}</div><div><h3>Ferry and BART</h3><p>The Richmond ferry serves San Francisco. Ask us about BART connections.</p>{verify('/around-town/','Confirm BART station, connection options, and current ferry service before adding travel advice.')}</div><div><h3>Work and visits</h3><p>For trips to Chevron, Kaiser, Berkeley, or San Francisco, tell us what brings you to town.</p>{verify('/around-town/','Confirm travel routes and times for Chevron, Kaiser, Berkeley, and San Francisco before giving directions or distances.')}</div></div>
{cta_block('Stay in Point Richmond','Check availability for your dates.','page')}</div></section>"""
    page('/around-town/','Around Point Richmond | The Hotel Mac & Suites','What is on during your stay in Point Richmond: theatre, shoreline, WWII history and the SF ferry. Stay at the historic Hotel Mac in the middle of town.',body,og_img='the-hotel-mac')

# =============== GALLERY ===============
GAL=['historic-front-dusk','hotel-mac-blue-sky','carriagehouseexterior','the-hotel-mac','roombellows-1','roomcountrygarden','roomhighcliff1','roomhmswanderer1','roomannexone-3','roomtallyho2','roomraffles','roomcountrygarden1','roomannexone','roombellows-3','roomhighcliff','bellows-king','roomhmswanderer','roomannexone7','coventry-bed','roomcarriagehouse105-3','hotel-fine-foods-sign','roomtallyho-2','roomraffles1','roomannexthree','carriage101','carriage103-1','carriage104-1','roomcarriagehouse105-1']
def gallery():
    btns=''
    for s in GAL:
        big=best(s); sm=MAN[s]['variants']['800']; USED.add(s)
        btns+=f'<button type="button" data-full="/images/{big[0]}" data-alt="{esc(ALT[s])}"><img src="/images/{sm[0]}" width="{sm[1]}" height="{sm[2]}" alt="{esc(ALT[s])}" loading="lazy" decoding="async"></button>'
    lb='<dialog id="lb" aria-label="Photo viewer"><button type="button" data-close>Close</button><img alt="" width="1600" height="1067"><p></p></dialog>'
    body=pagehero('Photo gallery','The hotel, the rooms and the restaurant on the main floor.','Gallery')+f'<section><div class="wrap"><div class="gal">{btns}</div>{verify("/gallery/","Gallery uses only photos that existed in the crawl. Several newer/larger room photos referenced by the old gallery were not in the crawl.")}<div class="center" style="margin-top:1.5rem">{book("Check availability","page")}{booking_reassurance("page")}</div></div></section>'
    page('/gallery/','Photo Gallery | The Hotel Mac & Suites','Photos of the historic Hotel Mac in Point Richmond: the brick building, Historic Hotel suites, Annex rooms, Carriage House and the restaurant.',body,extra_body_end=lb)

# =============== CONTACT ===============
def contact():
    REWRITES.append('Contact & Directions: directions from Oakland and Marin kept from the old site (lightly reworded); email and phone corrected per owner facts; old restaurant phone removed; FAQ is new and uses only owner facts.')
    faq=''.join(faq_item(q,a) for q,a in FAQS)
    body=pagehero('Contact &amp; directions','Call or text anytime. Here is how to find us, where to park and what to expect.','Contact')+f'''<section><div class="wrap"><div class="grid g3">
<div class="feature"><h3>Call or text</h3><p style="font-size:1.15rem">{call(PHONE,"page")}</p><p>Calls and texts: <a href="{SMS}" data-track="text_click" data-loc="page">send a text</a></p></div>
<div class="feature"><h3>Email</h3><p>{mail(EMAIL,"page")}</p></div>
<div class="feature"><h3>Main address</h3><p>10 Cottage Ave<br>Point Richmond, CA 94801<br><a href="https://www.google.com/maps/search/?api=1&amp;query=10+Cottage+Ave+Point+Richmond+CA+94801" rel="noopener">Open in Google Maps</a></p></div></div>
<div class="btn-row">{book("Check availability","page")}</div>{booking_reassurance('page')}</div></section>
{buildings_section(link=False)}
<section id="directions"><div class="wrap narrow prose"><h2>Directions</h2>
<p><strong>From Oakland:</strong> take I-580 West to the Point Richmond / Richmond Parkway exit. Turn left at the bottom of the exit ramp, left on Tewksbury, then right on Washington.</p>
<p><strong>From Marin:</strong> cross the Richmond&ndash;San Rafael Bridge and take the first exit (Point Richmond / Richmond Parkway). Take the first right and then a quick left onto Tewksbury, then right on Washington.</p>
{verify('/contact-directions/','Directions (from Oakland and Marin) are carried over from the old site. Re-drive or check against current maps before launch; add directions from SF and from the south if wanted.')}
<h2>Parking, check-in and check-out</h2>
<dl class="kv"><dt>Guest parking</dt><dd>Gated lot at 21 Washington Ave. Plenty of street parking nearby too.</dd><dt>Check-in</dt><dd>3 PM, self check-in. Arrival details (building, entrance and access information) are sent on the day of arrival.</dd><dt>Check-out</dt><dd>11 AM</dd><dt>Smoking</dt><dd>Non-smoking hotel</dd></dl>
<h2>The restaurant</h2><p>BiancoVerde is in the Historic Hotel building and is run by a separate business. Call it at <a href="{BV_TEL}" data-track="call_click" data-loc="page">{BV_PHONE}</a>.</p></div></section>
<section class="alt" id="faq"><div class="wrap narrow"><div class="center"><p class="eyebrow">FAQ</p><h2>Good to know</h2><hr class="rule"></div>{faq}
{cta_block("Still have a question?","Call or text and a real person will help.","page")}</div></section>'''
    page('/contact-directions/','Contact & Directions | The Hotel Mac & Suites','Call or text (510) 253-5088. 10 Cottage Ave, Point Richmond. Directions, gated parking, check-in, dogs, train noise and other FAQs.',body,og_img='the-hotel-mac',jsonld=[hotel_ld(),faq_ld(FAQS)])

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
     [('A hotel for crews and contractors',['If you are working at the Chevron refinery in Richmond, you need a room that is easy to book, easy to park at and comfortable after a long shift. The Hotel Mac &amp; Suites is a 15-room hotel at 10 Cottage Ave in Point Richmond, California, with its own gated guest parking lot.',verify_inline('/hotel-near-chevron-richmond/','Distance/drive time from the hotel to the Chevron Richmond refinery (and which gate) is awaiting an owner-confirmed source. Not stated; left out.')]),
      ('Multi-night and weekly stays',['We take stays of several nights and stays of several weeks. Business, nonprofit and group rates are available on request, so call or text for a quote instead of booking night by night. We will talk through your dates, the number of rooms and anything you need.',f'{contactline("page")}']),
      ('Rooms that work for a crew',['The <a href="/rooms/#carriage-house">Carriage House</a> has five rooms (101&ndash;105): studios with a queen bed, a kitchen with all kitchenware included, a microwave and a mini-fridge, plus a one-bedroom suite with a king bed and a sofa bed. They are set up like modern apartments, which helps on longer jobs.',
       'The <a href="/rooms/#annex">Annex</a> has three rooms (201&ndash;203), with a small desk area in 202 and 203 for paperwork. Annex Suite 201 sleeps four. The <a href="/rooms/#historic">Historic Hotel</a> has seven named rooms, including suites that sleep four.']),
      ('Parking',['Guests park in our gated lot at 21 Washington Ave. There is also plenty of street parking nearby, which helps when a crew brings several vehicles.',verify_inline('/hotel-near-chevron-richmond/','Confirm whether work trucks, vans or trailers fit in the gated lot, any height/length limits, and how many vehicles per room.')]),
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
      ('Practical details',['Check-in is at 3 PM and check-out is at 11 AM, with self check-in. Arrival details are sent on the day of arrival. Guests can use our gated lot at 21 Washington Ave, and there is plenty of street parking nearby. Business, nonprofit and group rates are available on request.',
       'The hotel is near the rail line and earplugs are provided. Point Richmond is a walkable village-style community with easy access to the Bay Area.']),
     ],
     ['Weekly/monthly rate structure, minimum stay and deposit terms.','Housekeeping frequency and linen change for long stays; laundry access (not stated on the old site).','Whether utilities/Wi-Fi are included in long-stay quotes (Wi-Fi listed as a room feature).','Any local lodging-tax rules that change after 30 days, if the owner wants to mention them.'],
     [('/hotel-near-chevron-richmond/','Hotel near Chevron'),('/hotel-near-kaiser-richmond/','Hotel near Kaiser'),('/dog-friendly-hotel-point-richmond/','Dog-friendly hotel')]+COMMON_REL,
     imgs=['roomcarriagehouse105-3','carriage101-1'])
    # 3 Kaiser
    seo_page('/hotel-near-kaiser-richmond/','Hotel Near Kaiser Richmond | The Hotel Mac & Suites','A quiet-as-possible place to stay for patient visitors and hospital staff in Richmond. Gated parking, self check-in, honest note on train noise.',
     'Hotel near Kaiser in Richmond, CA','For visitors and staff: easy parking, self check-in and an honest word on train noise.',
     [('A room for hospital visitors and staff',['If you are visiting a patient or working a rotation at Kaiser in Richmond, you want a room that is simple to book and easy to get into at any hour. The Hotel Mac &amp; Suites is a 15-room hotel at 10 Cottage Ave in Point Richmond.',verify_inline('/hotel-near-kaiser-richmond/','Distance/drive time to Kaiser Permanente Richmond Medical Center is awaiting an owner-confirmed source; also confirm the facility name. Not stated; left out.')]),
      ('An honest note about quiet',['The hotel is near the rail line, so you may hear trains. We provide earplugs in the rooms. If a quiet night matters, call or text before you book and we will talk through the rooms. We will not promise silence, but we will help you choose well.']),
      ('Rooms for short visits and longer stays',['Our <a href="/rooms/#historic">Historic Hotel</a> rooms (301&ndash;307) are in a 1911 brick building with an elevator. Most are queen rooms with a sitting area; the suites sleep four. The <a href="/rooms/#carriage-house">Carriage House</a> has studios with kitchens, which can help on a longer stay. Room 102 is our ADA room, with a handicap-accessible shower with a bench.',
       'For staff on assignment, we quote multi-week stays directly. Business rates are available on request.']),
      ('What your room includes',['Rooms across the hotel have Wi-Fi, cable TV, a mini-fridge, robes and a safe for valuables, and most have a Keurig. Rooms with a sitting area give a visitor somewhere to rest between visits. The Carriage House studios add a kitchen with all kitchenware included, so you can make your own meals if you are staying a while.']),
      ('Easy arrival',['Check-in is at 3 PM and check-out is at 11 AM. We use self check-in, and your arrival details are sent on the day of arrival. Guests can use our gated lot at 21 Washington Ave, and there is plenty of street parking nearby. It is a non-smoking hotel.',f'Questions about a special situation? {contactline("page")}']),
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
      ('Getting in and getting around',['Check-in is at 3 PM, check-out is at 11 AM, and check-in is self check-in with arrival details sent on the day of arrival. Our gated guest lot is at 21 Washington Ave, and there is plenty of street parking nearby for groups with several vehicles. BiancoVerde, the restaurant in the Historic Hotel building, is run by a separate business; call <a href="'+BV_TEL+'" data-track="call_click" data-loc="page">'+BV_PHONE+'</a> to ask about group dining.',
       'The hotel is near the rail line and earplugs are provided. Dogs are allowed only in the Carriage House.']),
     ],
     ['Meeting space: none is mentioned on the old site, so no meeting room is claimed. Owner to confirm whether any space can be used for sessions.','Full-hotel buyout availability and rate.','Cancellation/deposit terms for group blocks.','Whether the restaurant takes group bookings (page only gives its phone).'],
     [('/hotel-near-chevron-richmond/','Hotel near Chevron'),('/historic-hotel-point-richmond/','Historic hotel in Point Richmond')]+COMMON_REL,
     imgs=['carriagehouseexterior'])
    # 5 Historic
    seo_page('/historic-hotel-point-richmond/','Historic Hotel Point Richmond | The Hotel Mac & Suites','Stay in a 1911 red brick hotel on the National Register of Historic Places. Seven named rooms, an elevator and a restaurant on the main floor.',
     'Historic hotel in Point Richmond','A 1911 red brick hotel with seven named rooms and a restaurant on the main floor.',
     [('A 1911 hotel, still doing its job',['The Hotel Mac was built in 1911 as the Colonial Hotel and is listed in the National Register of Historic Places. The three-story red brick building sits in the heart of Point Richmond, a quaint village-style community with easy access to the Bay Area. It serves as a hotel again, in the role it was built for.']),
      ('A little history',['Early guests were diners and boarders, many working at Standard Oil. In the 1930s, M.V. McAfee, a former manager of the Claremont Hotel, bought it and renamed it Hotel Mac. A fire closed it in 1971. In 1978, a group formed to reopen it and restore it to its original state, including replacing the stained-glass windows and restocking the wine cellar. Read the full <a href="/about/">history of the Hotel Mac</a>.']),
      ('The named rooms',['The Historic Hotel has seven rooms, 301 to 307, each with its own name: <a href="/accommodation/the-bellows-suite/">the Bellows Suite</a>, <a href="/accommodation/the-hms-wanderer/">the HMS Wanderer</a>, <a href="/accommodation/the-country-garden/">the Country Garden</a>, <a href="/accommodation/the-coventry/">the Coventry</a>, <a href="/accommodation/the-highcliff/">the Highcliff</a>, <a href="/accommodation/the-raffles/">the Raffles</a> and <a href="/accommodation/the-tally-ho-suite/">the Tally Ho Suite</a>. Rooms have robes, a mini-fridge, cable TV, Wi-Fi and a safe for valuables. The building has an elevator. Rooms 301, 302, 303 and 307 have working fireplaces.']),
      ('What to expect in the rooms',['Most Historic rooms have a queen bed and a sitting area, and several have a vaulted window. The Raffles and the Tally Ho Suite have an office area with a desk. The Bellows Suite and the Tally Ho Suite have a king bed, a living room with a sofa bed and pocket doors, and sleep four. Every full bath has a bathtub and shower, and the Tally Ho Suite also has a Jacuzzi tub.']),
      ('Restaurant on the main floor',['BiancoVerde is on the main floor of the Historic Hotel. It is run by a separate business, so call <a href="'+BV_TEL+'" data-track="call_click" data-loc="page">'+BV_PHONE+'</a> for hours and reservations.']),
      ('Good to know',['The Annex (201&ndash;203) and the Carriage House (101&ndash;105) are separate buildings on Railroad Ave. If you want the historic building itself, choose a room numbered 301&ndash;307. Check-in is at 3 PM, with self check-in. The hotel is near the rail line, so you may hear trains; earplugs are provided.']),
     ],
     ['National Register of Historic Places listing: the owner has not confirmed it. Wording is carried over from the old site; confirm before launch.','Any additional history (current ownership, renovation dates, National Register listing details) the owner wants stated.','Whether the building has any accessibility limits beyond the elevator (not stated).'],
     [('/about/','About &amp; history'),('/restaurant/','Restaurant'),('/fireplace-rooms-bay-area/','Fireplace rooms')]+COMMON_REL[:1],
     og='the-hotel-mac',imgs=['the-hotel-mac','roomhighcliff1'])
    # 6 Fireplace
    seo_page('/fireplace-rooms-bay-area/','Fireplace Rooms Bay Area | The Hotel Mac & Suites','Four rooms at the historic Hotel Mac have working fireplaces: Bellows (301), HMS Wanderer (302), Country Garden (303) and Tally Ho (307). Point Richmond.',
     'Fireplace rooms in the Bay Area','Four rooms with working fireplaces, in a 1911 Point Richmond hotel.',
     [('Four rooms with working fireplaces',['If you want a fireplace on your stay, the Hotel Mac has four rooms with working fireplaces: rooms 301, 302, 303 and 307. All four are in the Historic Hotel at 10 Cottage Ave in Point Richmond.']),
      ('The Bellows Suite, room 301',['<a href="/accommodation/the-bellows-suite/">The Bellows Suite</a> sleeps four. The king bed can be separated from the living area with pocket doors, and the living room has a sofa bed and a fireplace. The full bath has a bathtub and shower. There is also a microwave, a mini-fridge and a Keurig.']),
      ('The HMS Wanderer, room 302',['<a href="/accommodation/the-hms-wanderer/">The HMS Wanderer</a> sleeps two, with a queen bed and a sitting area next to a working fireplace. The full bath has a bathtub and shower, and the room has a mini-fridge and a Keurig.']),
      ('The Country Garden, room 303',['<a href="/accommodation/the-country-garden/">The Country Garden</a> sleeps two, with a queen bed and a sitting area next to the fireplace. The full bath has a bathtub and shower, and the room has a mini-fridge and a Keurig.']),
      ('The Tally Ho Suite, room 307',['<a href="/accommodation/the-tally-ho-suite/">The Tally Ho Suite</a> sleeps four. The king bed can be separated from the living area with pocket doors, and the living room has a sofa bed and a fireplace. There is a small office area with a desk, and the bath has a Jacuzzi tub and a large separate glass shower.']),
      ('Which one to choose',['Choose the Bellows Suite or the Tally Ho Suite if you are up to four people, or want a separate living room. Choose the HMS Wanderer or the Country Garden for two people who want a sitting area by the fire. All four are in the 1911 Historic Hotel, and the building has an elevator.']),
      ('Booking and arrival',['Use the button below to check availability and look for the room you want, or call or text and we will check for you. Check-in is at 3 PM, check-out is at 11 AM, with self check-in. Gated guest parking is at 21 Washington Ave. The hotel is near the rail line, so you may hear trains; earplugs are provided.']),
     ],
     ['Fireplace type (gas/wood) and any rules for guests.'],
     [('/historic-hotel-point-richmond/','Historic hotel in Point Richmond'),('/rooms/','All rooms')]+COMMON_REL[1:],
     og='roombellows-1',imgs=['roombellows-1','roomcountrygarden'])
    # 7 Dog
    seo_page('/dog-friendly-hotel-point-richmond/','Dog-Friendly Hotel Point Richmond | Hotel Mac','Dogs are welcome in the Carriage House rooms at the Hotel Mac in Point Richmond. Studios with kitchens. A pet fee applies; call or text.',
     'Dog-friendly hotel in Point Richmond','Dogs are welcome in the five Carriage House rooms. Please call or text first.',
     [('Where dogs can stay',['Dogs are allowed only in the Carriage House rooms, 101 to 105, at 30 Railroad Ave. They are not allowed in the Historic Hotel building. A pet fee applies. Please call or text before you book so we can confirm the details with you.',f'{contactline("page")}']),
      ('The Carriage House',['The Carriage House is a separate building from the main hotel. Rooms 101 to 104 are full studios set up like modern studio apartments, each with a queen bed, a dining area, a kitchen with all kitchenware included, a microwave, a mini-fridge, Wi-Fi and cable TV. Room 105 is a one-bedroom suite with a king bed and a sofa bed that sleeps four. Room 102 is our ADA room.',
       'A kitchen can make a stay with a dog easier, and the studios suit longer stays too.',verify_inline('/dog-friendly-hotel-point-richmond/','Pet fee amount, maximum number/size of dogs, breed restrictions, whether dogs may be left alone in rooms, and the service-animal policy. Only "dogs allowed in Carriage House only, a pet fee applies" is confirmed.')]),
      ('Choosing a room',['Room 101 has a small office area with a desk. Room 102 is the ADA room, with an accessible shower and bench. Rooms 103 and 104 are studios with a queen bed, a dining area and a kitchen. Room 105 is the one-bedroom suite with a king bed, a living room with a sofa bed and a kitchen. Tell us which you would like when you call or text, and mention your dog.']),
      ('Getting here',['Guests can use our gated lot at 21 Washington Ave, and there is plenty of street parking nearby. Check-in is at 3 PM and check-out is at 11 AM, with self check-in; arrival details are sent on the day of arrival. Because the Carriage House and the Historic Hotel are different buildings, your message will tell you where to go.']),
      ('Good to know',['The hotel is near the rail line, so you may hear trains. Earplugs are provided. The Hotel Mac is a non-smoking hotel. BiancoVerde, the restaurant in the Historic Hotel building, is run by a separate business.']),
     ],
     ['Pet fee amount and whether it is per night or per stay.','Number/size/breed limits for dogs.','Service animal policy wording (old site says room 102 is "ADA/Service Pet compliant").','Nearby dog walking spots (nothing stated; none added).'],
     [('/rooms/#carriage-house','Carriage House rooms'),('/extended-stay-richmond-ca/','Extended stay in Richmond, CA')]+COMMON_REL[1:],
     og='carriagehouseexterior',imgs=['carriagehouseexterior','roomcarriagehouse105-3'])


# =============== BUILDING COMPARISON ===============
COMPARE_PATH='/historic-hotel-vs-carriage-house-vs-annex/'
def _nums(rs): return ', '.join(r['num'] for r in rs)
def _links(rs): return ''.join(f'<li><a href="{r["path"]}">{esc(disp(r))}</a> &middot; sleeps {r["sleeps"]} &middot; {r["bed"].lower()}</li>' for r in rs)
def compare_page():
    by={k:[r for r in ROOMS if r['bld']==k] for k in BLD}
    def has(r,*keys): return any(k in f.lower() for f in r['facts'] for k in keys)
    def sl(rs): lo=min(r['sleeps'] for r in rs); hi=max(r['sleeps'] for r in rs); return f'{lo} to {hi} guests'
    H,A,C=by['historic'],by['annex'],by['carriage']
    fire=[r for r in H if has(r,'fireplace')]
    desk={k:[r for r in by[k] if has(r,'desk')] for k in BLD}
    micro={k:[r for r in by[k] if has(r,'microwave')] for k in BLD}
    rows=[
     ('Address','10 Cottage Ave (Washington Ave / Cottage Ave)','36 Railroad Ave','30 Railroad Ave'),
     ('Rooms',f'{len(H)} rooms, {H[0]["num"]}&ndash;{H[-1]["num"]}',f'{len(A)} rooms, {A[0]["num"]}&ndash;{A[-1]["num"]}',f'{len(C)} rooms, {C[0]["num"]}&ndash;{C[-1]["num"]}'),
     ('What is there','Seven named rooms and suites in the 1911 brick building','Annex Suite 201 (king bed, sleeps four) and two queen rooms, 202 and 203','Four studios and a one-bedroom suite (105)'),
     ('Sleeps',sl(H),sl(A),sl(C)),
     ('Kitchen',f'No kitchen listed; every room has a mini-fridge and a Keurig on our room lists. Microwave in rooms {_nums(micro["historic"])}.','Kitchenette in Suite 201. Rooms 202 and 203 list a mini-fridge and a Keurig.','Kitchen with all kitchenware included in every room'),
     ('Fireplace',f'Working fireplaces in rooms {_nums(fire)}','None listed','None listed'),
     ('Desk or office area',f'Rooms {_nums(desk["historic"])}',f'Rooms {_nums(desk["annex"])}',f'Room {_nums(desk["carriage"])}'),
     ('Dogs','Not allowed','Not allowed','Allowed (pet fee applies)'),
     ('Elevator','Yes','Not stated on our site; ask us','Not stated on our site; ask us'),
     ('ADA room','&mdash;','&mdash;','Room 102'),
     ('Restaurant','BiancoVerde is on the main floor (a separate business)','Not in this building','Not in this building'),
     ('Parking','Gated guest lot at 21 Washington Ave','Gated guest lot at 21 Washington Ave','Gated guest lot at 21 Washington Ave'),
    ]
    trs=''.join(f'<tr><th scope="row">{a}</th><td>{h}</td><td>{c}</td><td>{an}</td></tr>' for a,h,an,c in rows)
    # column order in the table is Historic | Carriage House | Annex; rows tuples are (label, historic, annex, carriage)
    table=f'<div class="table-scroll"><table class="compare"><caption>The three buildings at a glance</caption><thead><tr><th scope="col"><span class="sr">Feature</span></th><th scope="col">Historic Hotel</th><th scope="col">Carriage House</th><th scope="col">Annex</th></tr></thead><tbody>{trs}</tbody></table></div>'
    v1=verify(COMPARE_PATH,'Elevator: only the Historic Hotel building is stated to have one. Confirm whether the Annex and Carriage House have elevators or step-free access beyond room 102.')
    v2=verify(COMPARE_PATH,'Kitchens: Historic rooms list only a mini-fridge and Keurig (plus a microwave in some). Confirm nothing else is provided.')
    body=pagehero('Historic Hotel vs Carriage House vs Annex','One hotel, three buildings in Point Richmond. Here is how they differ, so you can book the room that fits your stay.','Choose your building')+f'''<section><div class="wrap narrow prose">
<p>The Hotel Mac &amp; Suites has 15 rooms across three buildings. Every guest uses the same gated lot at 21 Washington Ave and the same self check-in, and your arrival message tells you which building your room is in. The buildings differ in character, kitchens and who they suit. Everything below comes from our room pages.</p></div>
<div class="wrap">{table}{v1}{v2}</div></section>
<section class="alt"><div class="wrap narrow prose"><h2>Which building should I choose?</h2>
<h3>The Historic Hotel: for character and fireplaces</h3>
<p>The 1911 red brick building has seven named rooms and suites, an elevator, and the only rooms with fireplaces ({_nums(fire)}). The Bellows Suite and the Tally Ho Suite sleep four. See the <a href="/historic-hotel-point-richmond/">Historic Hotel page</a> and the <a href="/fireplace-rooms-bay-area/">fireplace rooms</a>.</p>
<ul class="related">{_links(H)}</ul>
<h3>The Carriage House: for longer stays, kitchens and dogs</h3>
<p>Four studios and a one-bedroom suite, each with a kitchen with all kitchenware included. It is the only building where dogs are allowed, and it holds the ADA room (102). See <a href="/extended-stay-richmond-ca/">extended stays</a> and the <a href="/dog-friendly-hotel-point-richmond/">dog-friendly page</a>.</p>
<ul class="related">{_links(C)}</ul>
<h3>The Annex: for a small building and a desk</h3>
<p>Three rooms: Annex Suite 201, a king suite that sleeps four with a living area and kitchenette, and rooms 202 and 203, each with a queen bed, a sitting area and a small desk area.</p>
<ul class="related">{_links(A)}</ul>
<p>The Historic Hotel is on Washington Ave / Cottage Ave. The Annex and the Carriage House are separate buildings on Railroad Ave. The hotel is near the rail line, so you may hear trains in any building; earplugs are provided. <a href="/contact-directions/#buildings">See the buildings on the map</a>.</p>
{cta_block('Ready to pick a room?','Check live availability, or call or text and we will help you choose a building.','page')}
<h2 style="margin-top:2rem;font-size:1.2rem">Related</h2><ul class="related"><li><a href="/rooms/">All rooms</a></li><li><a href="/group-rooms-east-bay/">Group rooms in the East Bay</a></li><li><a href="/contact-directions/">Contact &amp; directions</a></li></ul></div></section>'''
    page(COMPARE_PATH,'Historic Hotel vs Carriage House vs Annex','Compare the three Hotel Mac buildings in Point Richmond: rooms, kitchens, fireplaces, dogs and parking. Then check availability.',body,og_img='historic-front-dusk')

def verify_inline(path,msg):
    return verify(path,msg)

# =============== 404 ===============
def privacy():
    REWRITES.append('Privacy page (/privacy/) is new and written in plain language from how the site is built (Google Tag Manager / Google Analytics, optional Meta Pixel). Not legal advice.')
    body=pagehero('Privacy','What this website collects, why, and how to opt out.','Privacy')+f'''<section><div class="wrap narrow prose">
<h2>What we collect</h2>
<p>This website uses Google Tag Manager to run Google Analytics. These tools record which pages are viewed, how visitors reached the site (for example from a search or an ad), the device and browser used, and approximate location. They also record when someone selects the booking button or taps to call, text or email the hotel.</p>
<p>When we turn it on, the site also uses the Meta Pixel (Facebook and Instagram). It records page views and the same booking, call, text and email actions, and may share them with Meta so we can measure our ads and show our ads to people who may be interested in the hotel.</p>
<p>These tools use cookies or similar technology. We do not collect payment details on this website. Reservations are made on our reservation system (OnRes), which has its own privacy practices.</p>
<h2>Why we use it</h2>
<p>We use this information to measure visits and bookings and to understand which pages and ads help guests find us. We do not sell your information for money.</p>
<h2>How to opt out</h2>
<ul><li>Change your browser settings to block or delete cookies, or use a browser or extension that blocks trackers.</li>
<li>Install the <a href="https://tools.google.com/dlpage/gaoptout" rel="noopener">Google Analytics opt-out add-on</a>.</li>
<li>Adjust your ad settings with Meta at <a href="https://www.facebook.com/adpreferences" rel="noopener">facebook.com/adpreferences</a>.</li></ul>
<h2>California residents</h2>
<p>If you live in California, you have the right to opt out of the sharing of your personal information for advertising, and to ask what we hold about you. To make a request, email {mail(EMAIL,"page")}.</p>
<h2>Contact</h2>
<p>Questions about this page: {mail(EMAIL,"page")}. Last updated November 30, 2026.</p>
</div></section>'''
    page('/privacy/','Privacy | The Hotel Mac & Suites','How the Hotel Mac website uses analytics and advertising tools, and how to opt out.',body)

def notfound():
    body=pagehero('Page not found','That page has moved or does not exist. Try one of these.','404')+f'<section><div class="wrap narrow prose"><ul><li><a href="/rooms/">Rooms &amp; suites</a></li><li><a href="/contact-directions/">Contact &amp; directions</a></li><li><a href="/">Home</a></li></ul><div class="btn-row">{book("Check availability","page")}</div>{booking_reassurance("page")}</div></section>'
    page('/404.html','Page Not Found | The Hotel Mac & Suites','The page you were looking for was not found. Find rooms, directions and booking at the Hotel Mac in Point Richmond.',body,sitemap=False)

def write_support():
    # sitemap
    urls=''.join(f'  <url><loc>{DOMAIN}{p}</loc><lastmod>{lm}</lastmod></url>\n' for p,lm in PAGES)
    open(f'{OUT}/sitemap.xml','w').write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
    open(f'{OUT}/robots.txt','w').write('User-agent: *\nDisallow: /\n')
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
- `historic-hotel-vs-carriage-house-vs-annex/` (building comparison)
- 7 SEO pages: `hotel-near-chevron-richmond/`, `extended-stay-richmond-ca/`, `hotel-near-kaiser-richmond/`, `group-rooms-east-bay/`, `historic-hotel-point-richmond/`, `fireplace-rooms-bay-area/`, `dog-friendly-hotel-point-richmond/`
- `favicon.svg`, `favicon.ico`, `favicon-32.png`, `apple-touch-icon.png` (generated by `build/icons.py`)
- `images/` (WebP, 800px and up to 1600px wide), `404.html`, `robots.txt`, `sitemap.xml`
- `REVIEW.md`: every VERIFY item and every rewrite, for the owner to check before launch

## Tracking

Meta Pixel is off until `META_PIXEL_ID` is set in the build script (then it loads after the dataLayer push and before GTM, and `main.js` sends `InitiateCheckout` and `Contact` events). GTM container `GTM-58499MVM` on every page. `dataLayer.push({site_version:'new-2026'})` runs before GTM. Booking links carry `data-track="booking_click"`; `tel:`/`sms:`/`mailto:` carry `call_click`/`text_click`/`email_click`, each with a `link_location` (`hero`, `nav`, `room`, `sticky`, `footer`, `page`). `utm_*` parameters in the page URL (kept for the browser session) are appended to booking-engine links.

## Launch checklist

1. Resolve the VERIFY items in `REVIEW.md` (search the site for `VERIFY:` comments too) and replace the low-resolution room photos.
2. Do NOT edit `site/` for launch: it must stay preview-safe (noindex on every page, `robots.txt` = `Disallow: /`). Build production with `SITE_ENV=production python3 build/postprocess.py`, which writes `dist-production/` (no noindex, permissive robots, production sitemap, www canonicals, noindex 404, HTML comments stripped). Publish `dist-production/`. Full procedure: `docs/migration/deployment-checklist.md`.
3. Point `thehotelmac.com` / `www` DNS at the new host and confirm HTTPS works.
4. Apply the redirect rules in `docs/migration/redirects.csv` (`python3 build/postprocess.py render-routes` prints the Render snippet); add rules for any other old URL that Search Console or backlinks show.
5. In GTM Preview, confirm the container loads, `site_version = new-2026` is in the dataLayer, and `booking_click`, `call_click`, `text_click`, `email_click` fire.
6. Set `META_PIXEL_ID` in `build/build.py`, rebuild, verify with Meta Pixel Helper; mark `InitiateCheckout` and `Contact` as conversion events in Events Manager.
7. Submit `https://www.thehotelmac.com/sitemap.xml` in Google Search Console and check the booking links open the OnRes engine.
'''

if __name__=='__main__':
    # clean old output pages (keep styles.css, main.js)
    for d in os.listdir(OUT):
        if d in ('styles.css','main.js','images','favicon.svg','favicon.ico','favicon-32.png','apple-touch-icon.png'): continue
        p=os.path.join(OUT,d); shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    VERIFY.append(('Site-wide','"Free parking" appears in room facts (old site). Owner confirmed: gated guest lot at 21 Washington Ave plus plenty of street parking. Confirm whether the lot is free.'))
    VERIFY.append(('Site-wide','Business, nonprofit and group rates are "available on request" with no codes or percentages, per spec. The old site\'s promo-code field is not carried over.'))
    home(); rooms_index()
    for i,r in enumerate(ROOMS): room_page(i,r)
    privacy(); about(); restaurant(); around(); gallery(); contact(); seo_all(); compare_page(); notfound()
    PAGES.sort()
    write_support()
    import icons; icons.make(OUT)
    # remove unused images
    imgdir=f'{OUT}/images'; keep=set()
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
    review+='\n\n## 1b. Privacy page\n\n- `/privacy/` is a plain-language draft. Owner/counsel should review it before launch, especially the California opt-out wording, and update it when the Meta Pixel ID is switched on.\n\n## 2. Copy rewritten from the old site\n\n'+'\n'.join(f'- {x}' for x in REWRITES)
    review+='\n- Room descriptions: lightly reworded from the old room pages (facts unchanged, "Please note: located in a building adjacent" replaced with the building and address from the owner facts). Room facts lists are taken from each old page\'s "Room Facilities" and description.\n- Old homepage and Rooms-page text is not reused as-is; cards use the old room summaries, shortened.'
    review+='\n- Homepage hero now leads with Point Richmond, room choice, gated parking, and self check-in; all are existing site facts.\n- Room filters and badges are derived from the existing room records. The Long stay / desk badge requires an explicit desk or extended-stay description.\n- Room descriptions: lightly reworded from the old room pages (facts unchanged, "Please note: located in a building adjacent" replaced with the building and address from the owner facts). Room facts lists are taken from each old page\'s "Room Facilities" and description.\n- Old homepage and Rooms-page text is not reused as-is; cards use the old room summaries, shortened.'
    review+='\n\n## Mobile pass\n\n- Header menu has a viewport-height scroll area on narrow screens. Room filters wrap and the complete card list remains available without JavaScript. The illustrated map scrolls horizontally at small widths so its labels stay readable. The sticky CTA has extra page clearance above the safe area.\n- The homepage has a plain Check availability button to the unchanged OnRes URL. OnRes date parameter names are not documented publicly, so the date picker was removed rather than guessed.\n- A visual browser pass and screenshots remain pending: the local browser access host was unavailable in this environment. CSS and generated markup were checked locally.\n'
    review+='\n\n## 3. Photos: ownership and quality\n\n- Restaurant photos: owner wants new photos; add current BiancoVerde photos once supplied (with the tenant\'s permission). The 2017 bar/restaurant photos are no longer used and were removed from `images/`.\n- The Hotel Mac exterior/sign photos and room photos look like the hotel\'s own professional shots; no stock-looking images were found. Ownership was not verifiable from the crawl.\n- Low-resolution photos: fixed. Full-size originals were fetched from the live site on 2026-11-30.\n- Alt text was written from what each photo appears to show; please skim for accuracy. Room numbers (Bellows 301, HMS Wanderer 302, Country Garden 303, Coventry 304, Highcliff 305, Raffles 306, Tally Ho 307) were confirmed by the owner by the fireplace match. All four fireplaces (301, 302, 303, 307) work, confirmed by the owner. There is no Carriage House discount for stays of five nights or more (owner confirmed); none appears on the site.'
    review+='\n\n## 4. Skipped or not done\n\n- `/page/2/` and `/page/3/` (blog pagination on the old site) not rebuilt, per spec.\n- The homepage date picker was replaced by a Check availability button (OnRes date/guest parameter names are not publicly documented). Guests choose dates in OnRes.\n- The guest proof section reads `build/reviews.json` and stays hidden while it is empty. No review text has been added.\n- No embedded Google Map (speed); a "Open in Google Maps" link is used and a schematic SVG shows the three buildings.\n- No ratings, reviews or awards in the current site, and no rates are stated. Distances and drive times are not stated anywhere: the straight-line distance sentences on the Chevron and Kaiser pages were removed until the owner confirms a source (see `docs/content/sources.md`).\n- Old restaurant phone (510) 374-6511, restaurant address (50 Washington Avenue) and the old email-protection markup were not used. The old Contact page also listed hotel phone 510-253-5088 (kept) and email (replaced with info@thehotelmac.com).\n- Old site slider, WooCommerce, WordPress scripts, shortcodes and tracking were not carried over, except GTM-58499MVM.\n- Redirects: see `docs/migration/redirects.csv` (and `render-routes.yaml`). Enabled 301s: `/page/2/` and `/page/3/` to `/`, and `/accommodation/` to `/rooms/`. No-slash variants are `verify-on-render`; `/index.html` duplicates cannot be enforced on Render (canonicals cover them); HTTP/HTTPS and apex/www are handled by Render. Re-verify old-site statuses with `curl -I` before launch.\n'
    open(f'{ROOT}/REVIEW.md','w').write(review)
    print('pages',len(PAGES),'verify',len(vl),'removed imgs',removed)
