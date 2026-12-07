# refs.py <names.txt> : where removed functions (one name per line) are still used
import re,sys,glob
fs={f:open(f,encoding='utf-8').read() for f in glob.glob('webai/static/js/*.js')+['webai/templates/index.html']}
for n in open(sys.argv[1]).read().split():
    if any(re.search(r'function '+n+r'\b|(const|let|window\.)\s*'+n+r'\s*=',d) for d in fs.values()): continue
    for f,d in fs.items():
        for m in re.finditer(r'(?<![\w.])'+n+r'\b',d): print(n,f.split('/')[-1].split('\\')[-1],d.count('\n',0,m.start())+1, d[d.rfind('\n',0,m.start())+1:d.find('\n',m.start())].strip()[:90])
