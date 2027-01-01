# temps-provisoire.py script.json temps.json : minutage inventé selon la longueur des mots, pour régler les images sans attendre la voix
import json,sys,re
d=json.load(open(sys.argv[1]));t=0;S=[]
for i,s in enumerate(d['scenes']):
    a=t;P=[];x=t+.107
    for p in s['say']:
        m=[];x0=x
        for w in re.sub(r'(\d) (?=\d{3})',lambda m:m[1]+chr(160),p).split(' '):
            l=.12+.052*len(w)+(.1*len(w) if any(c.isdigit() for c in w) else 0);m.append([w,x,x+l]);x+=l
        P.append({'t':x0,'d':x-x0,'mots':m});x+=.3
    t=x+(.1 if i<len(d['scenes'])-1 else 3.2);S.append({'t':a,'phrases':P,'items':[],'fin':t})
json.dump({'fin':t,'images':int(t*30),'scenes':S},open(sys.argv[2],'w'))
print(t)
