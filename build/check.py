import os,re,sys,html
from html.parser import HTMLParser
ROOT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'site')
fails=[];notes=[]
def F(m): fails.append(m)
pages={}
for r,d,f in os.walk(ROOT):
    for x in f:
        if x.endswith('.html'): pages[os.path.relpath(os.path.join(r,x),ROOT)]=os.path.join(r,x)
class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.links=[];s.ids=set();s.h1=0;s.title='';s.desc='';s.meta={};s.canon=None;s.imgs=[];s._t=False;s.text=[];s.main=False;s.skip=0;s.words=[]
        s.srcs=[]
    def handle_starttag(s,t,a):
        a=dict(a)
        if 'id' in a: s.ids.add(a['id'])
        if t=='a' and 'href' in a: s.links.append(a)
        if t=='h1': s.h1+=1
        if t=='title' and not s.title and not s.main and s.skip==0 and not getattr(s,'done',False): s._t=True
        if t=='meta':
            if a.get('name')=='description': s.desc=a.get('content','')
            if a.get('name')=='robots': s.meta['robots']=a.get('content')
        if t=='link' and a.get('rel')=='canonical': s.canon=a.get('href')
        if t=='link' and a.get('href'): s.srcs.append(a['href'])
        if t=='script' and a.get('src'): s.srcs.append(a['src'])
        if t=='img':
            s.imgs.append(a); s.srcs.append(a.get('src'))
            for part in (a.get('srcset') or '').split(','):
                if part.strip(): s.srcs.append(part.strip().split()[0])
        if t=='main': s.main=True
        if t in('script','style','nav','footer','header'): s.skip+=1
        if t=='button' and 'data-full' in a: s.srcs.append(a['data-full'])
    def handle_endtag(s,t):
        if t=='title': s._t=False; s.done=True
        if t=='main': s.main=False
        if t in('script','style','nav','footer','header') and s.skip: s.skip-=1
    def handle_data(s,d):
        if s._t: s.title+=d
        if s.main and not s.skip: s.words+=d.split()
def resolve(href):
    u=href.split('#')[0].split('?')[0]
    p=os.path.join(ROOT,u.lstrip('/'))
    if u.endswith('/'): p=os.path.join(p,'index.html')
    return p
_m=re.search(r'^META_PIXEL_ID\s*=\s*"([^"]*)"',open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'build.py')).read(),re.M)
META_ID=_m.group(1) if _m else ''
parsed={}
for rel,fp in sorted(pages.items()):
    s=open(fp).read(); p=P(); p.feed(s); parsed[rel]=p
for rel,p in parsed.items():
    s=open(pages[rel]).read()
    if p.meta.get('robots')!='noindex, nofollow': F(f'{rel}: missing noindex')
    if not (p.canon or '').startswith('https://www.thehotelmac.com/'): F(f'{rel}: bad canonical {p.canon}')
    exp='https://www.thehotelmac.com/'+('' if rel=='index.html' else rel.replace('index.html',''))
    if rel!='404.html' and p.canon!=exp: F(f'{rel}: canonical {p.canon} != {exp}')
    if p.h1!=1: F(f'{rel}: {p.h1} H1')
    t=html.unescape(p.title.strip())
    if len(t)>60: F(f'{rel}: title {len(t)}')
    d=html.unescape(p.desc)
    if not d or len(d)>155: F(f'{rel}: desc {len(d)}')
    if 'GTM-58499MVM' not in s or s.count('GTM-58499MVM')<2: F(f'{rel}: GTM missing')
    if s.find("site_version: 'new-2026'")<0 or s.find("site_version: 'new-2026'")>s.find('googletagmanager.com/gtm.js'): F(f'{rel}: site_version order')
    if 'og:title' not in s: F(f'{rel}: no OG')
    if not META_ID and 'fbq(' in s: F(f'{rel}: fbq present but META_PIXEL_ID empty')
    if META_ID and (s.find('fbq(')<0 or s.find('fbq(')<s.find("site_version: 'new-2026'") or s.find('fbq(')>s.find('googletagmanager.com/gtm.js')): F(f'{rel}: pixel order')
    if rel!='404.html' or True:
        if 'href="/privacy/"' not in s: F(f'{rel}: footer lacks /privacy/ link')
    if rel!='404.html' or True:
        if not any('indigo-stays.com' in a['href'] and a.get('data-loc')=='nav' for a in p.links): F(f'{rel}: nav Indigo Stays link missing')
    for a in p.links:
        if 'indigo-stays.com' in a['href']:
            if 'utm_source=thehotelmac' not in a['href']: F(f'{rel}: indigo link lacks utm {a["href"]}')
            if a.get('data-track')!='indigo_click': F(f'{rel}: indigo link lacks data-track')
        h=a['href']
        if 'onressystems' in h and a.get('data-track')!='booking_click': F(f'{rel}: booking link lacks data-track')
        if h.startswith('tel:') and a.get('data-track')!='call_click': F(f'{rel}: tel lacks track')
        if h.startswith('sms:') and a.get('data-track')!='text_click': F(f'{rel}: sms lacks track')
        if h.startswith('mailto:') and a.get('data-track')!='email_click': F(f'{rel}: mailto lacks track')
        if a.get('data-track') and not a.get('data-loc'): F(f'{rel}: data-loc missing')
        if h.startswith('/'):
            fp=resolve(h)
            if not os.path.exists(fp): F(f'{rel}: broken link {h}')
            elif '#' in h:
                frag=h.split('#')[1]
                tp=[v for k,v in parsed.items() if os.path.join(ROOT,k)==fp]
                if tp and frag not in tp[0].ids: F(f'{rel}: missing anchor {h}')
        elif not re.match(r'(https?:|tel:|sms:|mailto:|#)',h): F(f'{rel}: odd href {h}')
    for src in p.srcs:
        if src and src.startswith('/'):
            if not os.path.exists(resolve(src)): F(f'{rel}: missing asset {src}')
        elif src and not src.startswith('http'): F(f'{rel}: relative asset {src}')
    for im in p.imgs:
        if not im.get('alt') and im.get('alt')!='' : F(f'{rel}: img no alt')
        if re.search(r'^(image|picture|photo) of',im.get('alt','').lower()): F(f'{rel}: alt starts image of')
        if not im.get('width') or not im.get('height'): F(f'{rel}: img no dims {im.get("src")}')
    for bad in ('374-6511','235-0010','3746511','2350010'):
        if bad in s: F(f'{rel}: forbidden {bad}')
    if re.search(r'wi-?fi password|door code|passcode',s,re.I): F(f'{rel}: possible secret wording')
    if rel!='404.html' and 'sticky-bar' not in s: F(f'{rel}: no sticky bar')
seo=['hotel-near-chevron-richmond','extended-stay-richmond-ca','hotel-near-kaiser-richmond','group-rooms-east-bay','historic-hotel-point-richmond','fireplace-rooms-bay-area','dog-friendly-hotel-point-richmond']
for sl in seo:
    p=parsed[f'{sl}/index.html']; n=len(p.words)
    notes.append(f'{sl}: {n} words in main'); 
    # body words excluding hero? count all main words
for sl in seo:
    n=len(parsed[f'{sl}/index.html'].words)
    if not 350<=n<=450+90: F(f'{sl}: words {n}')
# required paths
req=['index.html','about/index.html','rooms/index.html','restaurant/index.html','around-town/index.html','gallery/index.html','contact-directions/index.html','404.html','privacy/index.html']+[f'{s}/index.html' for s in seo]
req+=[f'accommodation/{s}/index.html' for s in 'annex-one annex-two annex-three the-carriage-house-101 the-carriage-house-102 carriage-house-103 carriage-house-104 carriage-house-105 the-bellows-suite the-hms-wanderer the-country-garden the-coventry the-highcliff the-raffles the-tally-ho-suite'.split()]
for r in req:
    if r not in pages: F(f'missing page {r}')
if open(ROOT+'/robots.txt').read().strip().replace('\n','|')!='User-agent: *|Disallow: /': F('robots.txt wrong')
sm=open(ROOT+'/sitemap.xml').read()
for u in re.findall(r'<loc>https://www.thehotelmac.com([^<]*)</loc>',sm):
    if not os.path.exists(resolve(u)): F(f'sitemap url missing {u}')
if len(re.findall('<loc>',sm))!=len(pages)-1: F(f'sitemap count {len(re.findall("<loc>",sm))} vs pages {len(pages)-1}')
sz=sum(os.path.getsize(os.path.join(r,f)) for r,d,fs in os.walk(ROOT+'/images') for f in fs)
if sz>25*1024*1024: F(f'images {sz}')
# every image file used
used=set()
for p in parsed.values(): used|={os.path.basename(x) for x in p.srcs if x and x.startswith('/images/')}
for f in os.listdir(ROOT+'/images'):
    if f not in used: notes.append(f'unused image {f}')
for fn in ('REVIEW.md','README.md','styles.css','main.js'):
    base=os.path.dirname(ROOT) if fn.endswith('.md') else ROOT
    if not os.path.exists(f'{base}/{fn}'): F(f'missing {fn}')
tot=sum(open(pages[r]).read().count('VERIFY:') for r in pages)
print(f'pages: {len(pages)}  images size: {sz/1048576:.1f} MB  VERIFY comments in HTML: {tot}')
for n in notes: print('note:',n)
print('FAILS:',len(fails))
for f in fails: print(' -',f)
sys.exit(1 if fails else 0)
