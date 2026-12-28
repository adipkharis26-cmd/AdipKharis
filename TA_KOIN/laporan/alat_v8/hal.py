import json,re,subprocess
t=subprocess.run(['pdftotext','-layout','v8/L.pdf','-'],capture_output=True,text=True).stdout.split('\f'); n=lambda s:re.sub(r'\s+','',s).lower()
T=[n(x) for x in t]; L=[[n(l) for l in x.split('\n')] for x in t]
b1=next(i for i,x in enumerate(L) if 'babi' in x and 'pendahuluan' in x and i>2); rom=['i','ii','iii','iv','v','vi','vii','viii','ix','x']; H={}
for nm,s in json.load(open('entri.json')):
    k=n(s); g=[i for i in range(len(T)) if (i>=b1 or s.startswith('DAFTAR') and s!='DAFTAR PUSTAKA') and any(l.startswith(k[:38]) for l in L[i]+[ ''.join(L[i][:4]) ])]
    if s.startswith('DAFTAR') and s!='DAFTAR PUSTAKA': g=[i for i in range(b1) if k in L[i]]
    if not g: print('TAK KETEMU',s); continue
    i=g[0]; H[nm]=i-b1+1 if i>=b1 else rom[i]
json.dump(H,open('hal.json','w')); print(len(H),'hal BAB I =',b1+1,'total',len(t)-1)
