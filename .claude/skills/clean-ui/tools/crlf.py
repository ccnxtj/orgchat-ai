import subprocess,os
fs=subprocess.run(['git','diff','--name-only','--diff-filter=M','--','webai'],capture_output=True,text=True).stdout.split()
fs+=['webai/static/css/'+x for x in ('page.css','shell.css','login.css','help.css','consent.css')]
for f in fs:
    if not os.path.exists(f) or 'tools/tailwind' in f or f.endswith('tailwind.css'): continue
    d=open(f,'rb').read(); n=d.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n')
    if n!=d: open(f,'wb').write(n); print('CRLF',f)
