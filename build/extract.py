import sys, re
from html.parser import HTMLParser
class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.out=[]; s.skip=0
    def handle_starttag(s,t,a):
        a=dict(a)
        if t in('script','style','noscript','svg','nav','header','footer'): s.skip+=1
        if t=='img' and not s.skip: s.out.append('[IMG %s | alt=%s]'%(a.get('src') or a.get('data-src'),a.get('alt')))
        if t in('h1','h2','h3','h4','p','li','br','div'): s.out.append('\n')
        if t=='a' and a.get('href') and not s.skip: s.out.append('{->%s}'%a['href'])
    def handle_endtag(s,t):
        if t in('script','style','noscript','svg','nav','header','footer') and s.skip: s.skip-=1
    def handle_data(s,d):
        if not s.skip and d.strip(): s.out.append(d.strip()+' ')
p=P(); p.feed(open(sys.argv[1],errors='replace').read())
t=''.join(p.out); t=re.sub(r'\n\s*\n+','\n',t); print(t)
