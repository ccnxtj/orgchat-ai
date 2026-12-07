import sys,re
f,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
t=''.join(open(f,encoding='utf-8').read().splitlines(True)[a-1:b])
t=re.sub(r'\s+class="([^"]*)"',lambda m:' H' if re.search(r'(^|\s)hidden(\s|$)',m[1]) else '',t)
t=re.sub(r'<!--.*?-->','',t,flags=re.S)
t=re.sub(r'\s*\n\s*',' ',t)
t=re.sub(r'\s*(</?(div|section|header|button|form|select|textarea|table|label|h\d|p|main|tr|input)\b)',r'\n\1',t)
t=re.sub(r'(\n</\w+>)+',lambda m:m[0].replace('\n',''),t)
sys.stdout.reconfigure(encoding='utf-8'); print(t)
