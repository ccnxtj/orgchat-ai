import sys,re
f='webai/templates/index.html'
for id in sys.argv[1:]:
    L=open(f,encoding='utf-8',newline='').read().split('\r\n')
    i=[k for k,l in enumerate(L) if f'id="{id}"' in l]; assert len(i)==1,(id,i); i=i[0]
    m=re.match(r'( *)<(\w+)',L[i])
    while not m: i-=1; m=re.match(r'( *)<(\w+)',L[i])
    d=0
    for e in range(i,len(L)):  # count open and close tags, indentation is not reliable
        d+=len(re.findall(rf'<{m[2]}\b',L[e]))-len(re.findall(rf'</{m[2]}>',L[e]))
        if d==0: break
    # drop a comment line right above
    s=i
    while L[s-1].strip()=='' : s-=1
    if re.match(r'\s*<!--.*-->\s*$',L[s-1]): s-=1
    else: s=i
    gone=set(re.findall(r'\bid="([^"]+)"','\n'.join(L[s:e+1])))
    del L[s:e+1]
    open(f,'w',encoding='utf-8',newline='').write('\r\n'.join(L)); print(id,s+1,e+1,'removed; ids:',' '.join(sorted(gone)))
