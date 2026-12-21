import zipfile,re,sys
src,dst=sys.argv[1],sys.argv[2]
zi=zipfile.ZipFile(src); zo=zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED)
pat=re.compile(rb'(<c [^>]*>)(<f[^>]*>.*?</f>|<f[^>]*/>)<v>[^<]*</v>',re.S)
for n in zi.namelist():
    d=zi.read(n)
    if n.startswith('xl/worksheets/sheet'):
        d=pat.sub(lambda m:re.sub(rb' t="(str|e|b|n)"',b'',m.group(1))+m.group(2),d)
    zo.writestr(n,d)
zo.close()
