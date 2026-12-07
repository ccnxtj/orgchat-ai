import re
P=r'^(?:async )?function (\w+)\(.*?^\}\n'
class JS:
    def __init__(s,f): s.f=f; s.d=open(f,encoding='utf-8',newline='').read().replace('\r\n','\n')
    def save(s): open(s.f,'w',encoding='utf-8',newline='').write(s.d.replace('\n','\r\n'))
    def pat(s,n): return re.compile(r'^(?:async )?function '+n+r'\(.*?^\}\n',re.S|re.M)
    def fn(s,n,x):
        h=s.pat(n).findall(s.d); assert len(h)==1,(n,len(h)); s.d=s.pat(n).sub(lambda _:x,s.d); print(n,h[0].count('\n'),'->',x.count('\n'))
    def rm(s,*ns):
        for n in ns:
            s.d,k=re.compile(r'^(?:async )?function '+n+r'\(.*?^\}\n\n*',re.S|re.M).subn('',s.d); assert k==1,(n,k)
    def r(s,a,b,n=1): assert s.d.count(a)==n,(a[:80],s.d.count(a)); s.d=s.d.replace(a,b)
    def cut(s,a,b,new='',show=False):
        i=s.d.index(a); j=s.d.index(b,i+1); 
        if show: print('--cut--\n'+s.d[i:j])
        s.d=s.d[:i]+new+s.d[j:]
def fns(p): return {m[1]:m[0] for m in re.finditer(P,open(p,encoding='utf-8').read(),re.S|re.M)}
