# el.py id newfile : replace the whole element with that id (opening tag starts its own line). CRLF kept.
import sys,re
f='webai/templates/index.html'
L=open(f,encoding='utf-8',newline='').read().split('\r\n')
i=[k for k,l in enumerate(L) if f'id="{sys.argv[1]}"' in l]; assert len(i)==1,i; i=i[0]
m=re.match(r'( *)<(\w+)',L[i]); 
while not m: i-=1; m=re.match(r'( *)<(\w+)',L[i])
d=0
for e in range(i,len(L)):  # count open and close tags, indentation is not reliable
    d+=len(re.findall(rf'<{m[2]}',L[e]))-len(re.findall(rf'</{m[2]}>',L[e]))
    if d==0: break
new=open(sys.argv[2],encoding='utf-8').read().rstrip('\n').split('\n')
old='\n'.join(L[i:e+1]); L[i:e+1]=new
open(f,'w',encoding='utf-8',newline='').write('\r\n'.join(L))
# report ids that disappeared
gone=set(re.findall(r'\bid="([^"]+)"',old))-set(re.findall(r'\bid="([^"]+)"','\n'.join(L)))
print(sys.argv[1],i+1,e+1,'->',len(new),'ids gone:',' '.join(sorted(gone)))
