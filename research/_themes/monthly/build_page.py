import markdown, re, html, sys, os
# usage: python3 build_page.py SRC.md OUT_PREFIX "Tab text" "Headline" [split_marker]
src,out,TAB,H1=sys.argv[1:5]
SPLIT=sys.argv[5] if len(sys.argv)>5 else "## Part 1."
HERE=os.path.dirname(os.path.abspath(__file__))
t=open(src).read()
TITLE=re.match(r'# (.*)',t).group(1)
t=re.sub(r'^# .*\n','',t,count=1)
# split intro (before Part 1) as lede
intro,rest=t.split(SPLIT,1); rest=SPLIT+rest
L=rest.split('\n');o=[]
for l in L:
    if re.match(r'\s*(- |\d+\. |\|)',l) and o and o[-1].strip() and not re.match(r'\s*(- |\d+\. |\|)',o[-1]) and not o[-1].startswith('  '): o.append('')
    o.append(l)
rest='\n'.join(o)
h=markdown.markdown(rest,extensions=['tables'])
h=h.replace('<a href=','<a target="_blank" rel="noopener" href=').replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>')
h=h.replace('<hr />','')
def slug(s): return re.sub('[^a-z0-9]+','-',re.sub('<[^>]+>','',s).lower()).strip('-')
# ids on h2/h3
h=re.sub(r'<h([23])>(.*?)</h\1>',lambda m:f'<h{m.group(1)} id="{slug(m.group(2))}"'+(' class="brk"' if m.group(1)=='3' and re.match(r'Theme \d+( \(new\))?\.|Themes to watch|Top buys$|Calls logged',m.group(2)) else '')+f'>{m.group(2)}</h{m.group(1)}>',h)
nav="".join(f'<a href="#{slug(x)}">{x.split(". ",1)[-1] if x.startswith("Part") else x.split(". ",1)[0]}</a>' for x in re.findall(r'<h2 id="[^"]+">(.*?)</h2>',h))
lede=markdown.markdown(intro.strip())
css=open(os.path.join(HERE,"..","tpl_newsletter.html")).read()
css=css[css.index("<style>"):css.index("</style>")+8]
page=f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{TITLE}</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Source+Serif+4:wght@600&family=Inter:wght@400;600&display=swap" rel="stylesheet">
{css}
<style>.lede p{{max-width:72ch}}.lede p:last-child{{color:var(--ink);font-size:20px;border-left:4px solid var(--red);padding-left:14px}}
main h2{{margin-top:1.6em}}main h3{{font-size:23px;border-top:1px solid var(--rule);padding-top:.8em;margin-top:2em}}main h4{{font-size:17px;color:var(--slate)}}</style></head><body>
<header class="band"><span class="tab">{TAB}</span>
<h1>{H1}</h1>
<div class="lede">{lede}</div></header>
<nav class="links">{nav}</nav>
<main class="band">{h}</main>
<footer class="band note">Source files: research/_themes/monthly/ on branch claude/peaceful-bardeen-pk5tbx (Poweravendus/Power). Data: StockScans, company filings and the linked sources.</footer>
</body></html>'''
assert "—" not in page and "–" not in page
open(out+".html","w").write(page)
pr='''<style>@page{size:A4;margin:15mm 14mm}:root{color-scheme:light !important;--bg:#fff;--ink:#121212;--mute:#555;--slate:#2e6f8e;--panel:#e3ecf0;--rule:#d5dde1}
body{font-size:10.5pt}nav.links{display:none}.band{padding:4px 0;max-width:none}
h1{font-size:22pt}.lede p:last-child{font-size:12pt}main h2{font-size:19pt;break-before:page;border-top:0;margin-top:0}
main h3{font-size:14pt;border-top:0;padding-top:0}main h3.brk{break-before:page}main h4{font-size:11.5pt}
table{font-size:8.6pt}th,td{padding:4px 6px}tr,li{break-inside:avoid}h2,h3,h4{break-after:avoid}
a{color:#2e6f8e;text-decoration:none}*{-webkit-print-color-adjust:exact;print-color-adjust:exact}
main h3#themes-to-watch~h4,main h4{break-after:avoid}</style>'''
if not SPLIT.startswith('## Part'): pr=pr.replace('main h2{font-size:19pt;break-before:page;','main h2{font-size:16pt;break-before:auto;margin-top:1em;').replace('</style>','footer{display:none}</style>',1)
k=page.index("</head>")
open(out+"_print.html","w").write(page[:k]+pr+page[k:])
print(len(page))
