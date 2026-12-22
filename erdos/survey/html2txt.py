import pathlib, re, html
from html.parser import HTMLParser
class P(HTMLParser):
    def __init__(self):
        super().__init__(); self.out=[]; self.skip=0
    def handle_starttag(self,t,a):
        if t in ('script','style'): self.skip+=1
        if t in ('p','div','br','li','h1','h2','h3','h4','tr','section','article'): self.out.append('\n')
    def handle_endtag(self,t):
        if t in ('script','style'): self.skip=max(0,self.skip-1)
    def handle_data(self,d):
        if not self.skip: self.out.append(d)
d=pathlib.Path('survey/pages')
for f in sorted(d.glob('*.html'), key=lambda x: (len(x.stem), x.stem)):
    p=P(); p.feed(f.read_text(errors='ignore'))
    t=''.join(p.out)
    t=html.unescape(t)
    t=re.sub(r'[ \t]+',' ',t)
    t=re.sub(r'\n\s*\n+','\n',t)
    (d/(f.stem+'.txt')).write_text(t)
print('done', len(list(d.glob('*.txt'))))
