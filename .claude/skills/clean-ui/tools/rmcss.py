# rmcss.py regex : drop every selector matching regex from the old stylesheets (whole rule when none is left). Keeps the rest byte for byte.
import sys,re
pat=re.compile(sys.argv[1])
def split(sel):
    out=[];d=0;c=''
    for ch in sel:
        if ch in '([': d+=1
        if ch in ')]': d-=1
        if ch==',' and d==0: out.append(c);c=''
        else: c+=ch
    return out+[c]
def run(css):
    out=[];i=0;n=[0]
    def block(i):  # parse statements until matching } ; returns text,i
        o=''
        while i<len(css):
            m=re.compile(r'(?:\s|/\*.*?\*/)*',re.S).match(css,i); lead=m[0]; i=m.end()
            if i>=len(css): return o+lead,i
            if css[i]=='}': return o+lead,i
            j=i
            while css[j] not in '{;}':
                if css.startswith('/*',j): j=css.index('*/',j)+2; continue
                j+=1
            if css[j]!='{': o+=lead+css[i:j+(css[j]==';')]; i=j+(css[j]==';'); continue
            pre=css[i:j]
            if pre.startswith(('@media','@supports','@layer')):
                inner,k=block(j+1); o+= lead+pre+'{'+inner+'}' ; i=k+1; continue
            k=j;d=0
            while True:
                if css.startswith('/*',k): k=css.index('*/',k)+2; continue
                if css[k]=='{': d+=1
                if css[k]=='}':
                    d-=1
                    if d==0: break
                k+=1
            body=css[j:k+1]
            if not pre.startswith('@'):
                sels=split(pre); keep=[s for s in sels if not pat.search(s)]
                if len(keep)!=len(sels):
                    n[0]+=1
                    if not keep: i=k+1; continue
                    tail=re.search(r'\s*$',pre)[0]; pre=','.join(keep).strip()+tail
            o+=lead+pre+body; i=k+1
        return o,i
    t,_=block(0); return t,n[0]
for f in sys.argv[2:] or ['webai/static/style.css','webai/static/css/mobile.css','webai/static/css/components.css','webai/static/css/ui_harmony.css']:
    d=open(f,encoding='utf-8',newline='').read(); t,n=run(d)
    if n: open(f,'w',encoding='utf-8',newline='').write(t); print(f,n,'rules changed',d.count('\n'),'->',t.count('\n'), 'braces',t.count('{')==t.count('}'))
