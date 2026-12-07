# lint.py : "window.x = x" of functions that are gone (with --fix removes them), and names declared twice in the app's scripts
import re,sys,glob,collections
import os
t=open('webai/templates/index.html',encoding='utf-8').read()
fs=['webai/static/js/'+m for m in re.findall(r'src="/static/js/([\w.-]+\.js)',t)]
D={f:open(f,encoding='utf-8',newline='').read() for f in fs}
top=collections.defaultdict(list)
for f,d in D.items():
    for m in re.finditer(r'^(?:async )?(function|const|let|class) (\w+)',d,re.M): top[m[2]].append((m[1],os.path.basename(f)))
for n,v in top.items():
    if len(v)>1 and any(k!='function' for k,_ in v): print('CLASH',n,v)
    elif len(v)>1: print('dup function',n,[b for _,b in v])
for f,d in D.items():
    local=set(re.findall(r'(?:function|const|let|var|class) (\w+)',d))
    def chk(m):
        if m[1] in local: return m[0]
        print('gone',m[1],os.path.basename(f)); return '' if '--fix' in sys.argv else m[0]
    n=re.sub(r'^window\.(\w+) = \1;\r?\n',chk,d,flags=re.M)
    if n!=d: open(f,'w',encoding='utf-8',newline='').write(n)
