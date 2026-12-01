import sys, re, html
from html.parser import HTMLParser
src = open(sys.argv[1], encoding='utf-8').read()
# top ratios
for m in re.finditer(r'<li class="flex flex-space-between"[^>]*>\s*<span class="name">\s*(.*?)\s*</span>(.*?)</li>', src, re.S):
    print('RATIO', re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', ' ', m.group(1)))).strip(), '|', re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', ' ', m.group(2)))).strip())
for sec in ['quarters', 'profit-loss', 'balance-sheet', 'cash-flow', 'ratios', 'shareholding']:
    m = re.search(r'<section id="%s".*?</section>' % sec, src, re.S)
    if not m: continue
    print('=====', sec)
    for t in re.findall(r'<table.*?</table>', m.group(0), re.S)[:1]:
        for row in re.findall(r'<tr.*?</tr>', t, re.S):
            cells = [re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', ' ', c))).strip() for c in re.findall(r'<t[hd].*?</t[hd]>', row, re.S)]
            print(' | '.join(cells))
m = re.search(r'<div class="company-profile.*?</div>\s*</div>', src, re.S)
about = re.search(r'<div class="sub show-more-box about".*?</div>', src, re.S)
if about: print('ABOUT', re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', ' ', about.group(0)))).strip()[:1500])
kp = re.search(r'<div class="sub commentary.*?</div>', src, re.S)
if kp: print('KEYPTS', re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', ' ', kp.group(0)))).strip()[:1500])
