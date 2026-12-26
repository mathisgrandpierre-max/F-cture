"""hologramme.py objet objets/objet.points.json [n] : objet 3D de studio.py -> points et arêtes, dessinés en hologramme par histoire.mjs"""
import sys,os,json,random,math
ST=os.path.join(os.path.dirname(os.path.abspath(__file__)),'studio.py');nom,out=sys.argv[1:3];N=int(sys.argv[3]) if len(sys.argv)>3 else 6000
def courbe(P,c=0,d=.012):
    # points le long d'une ligne (arête)
    o=[]
    for a,b in zip(P,P[1:]):
        l=math.dist(a,b);k=max(1,int(l/d));o+=[[*(a[i]+(b[i]-a[i])*j/k for i in range(3)),0,1,0,c+3] for j in range(k)]
    return o
def dessine():
    R=random.Random(4);P=[]
    if nom=='tulipe':
        for k in range(6):
            A=k*math.pi/3+(k%2)*.12;ro=.92 if k%2 else 1.0
            def pt(u,v):
                r=ro*(.18+.78*math.sin(math.pi*min(1,v*.62+.08))**.8)*(1-.18*v);l=.62*math.sin(math.pi*(v*.86+.1))**.7*(1-v**3*.75);a=A+u*l;return[r*math.cos(a),r*math.sin(a),2.05+1.75*v-.22*u*u*v]
            for u in(-1,1,0,-.5,.5):P+=courbe([pt(u,v/30) for v in range(31)],1 if abs(u)==1 else 0,.012 if abs(u)==1 else .03)
            for _ in range(260):
                u,v=R.uniform(-1,1),R.random();P.append([*pt(u,v),math.cos(A),math.sin(A),.2,2 if abs(math.sin(u*7+v*5))>.75 else 0])
        for dx in(-.05,.05):P+=courbe([[dx+.12*math.sin(z/9),0,z/10*2.05/2] for z in range(21)],0)
        for q,h in((1,1.7),(-1,1.35)):
            for w in(-.16,0,.16):P+=courbe([[q*(.05+.95*(v/20)**.75),w*math.sin(math.pi*v/20),h*math.sin(v/20*1.9)] for v in range(21)],0,.014)
    elif nom=='pomme':
        def pt(a,b):
            r=1.55*(1-.30*math.exp(-(b/.42)**2)-.20*math.exp(-((math.pi-b)/.38)**2))*(1+.05*math.cos(5*a)*(b/math.pi)**3);w=1-.12*(b/math.pi);return[r*w*math.sin(b)*math.cos(a),r*w*math.sin(b)*math.sin(a),1.6+r*math.cos(b)*.95]
        for k in range(18):P+=courbe([pt(k*math.pi/9,b*math.pi/40) for b in range(41)],1 if k%6==0 else 0,.022)
        for b in range(1,10):P+=courbe([pt(a*math.pi/40,b*math.pi/10) for a in range(81)],0,.026)
        for w in(-.03,.03):P+=courbe([[w+.02*z*z*.25,0,2.55+z*.11] for z in range(9)],2)
        for w in(-1,0,1):P+=courbe([[.1+.95*v/20,w*.24*math.sin(math.pi*v/20),2.95+.42*math.sin(v/20*2.2)] for v in range(21)],2)
    elif nom=='arbre':
        def br(p,d,l,n):
            e=[p[i]+d[i]*l for i in range(3)];P.extend(courbe([p,e],1 if n>3 else 0,.011 if n>3 else .02))
            if n>4:P.extend(courbe([[p[0]+.07*n/6,p[1],p[2]],[e[0]+.05,e[1],e[2]]],1))
            if n==0:
                for _ in range(9):P.append([e[0]+R.gauss(0,.13),e[1]+R.gauss(0,.13),e[2]+R.gauss(0,.11),R.random(),R.random(),1,2 if R.random()<.22 else 3])
                return
            m=3 if n>1 else 2
            for k in range(m):
                a=k*2*math.pi/m+R.random()*1.4;w=.55+R.random()*.25;q=[d[0]+w*math.cos(a),d[1]+w*math.sin(a),d[2]+.12];g=math.dist(q,[0,0,0]);br(e,[x/g for x in q],l*(.70+.1*R.random()),n-1)
        br([0,0,0],[0,0,1],1.15,6)
    elif nom=='billets':
        for k in range(11):
            a=R.uniform(-.35,.35);x,y=R.uniform(-.18,.18),R.uniform(-.12,.12);z=k*.16 if k<8 else 1.5+(k-8)*.75;x+=(k-7)*.35*(-1)**k if k>7 else 0;t=0 if k<8 else .35*(-1)**k
            def pt(u,v):return[x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a),z+t*u+.10*math.sin(u*2+k)*(k>7)]
            for m,c in((1,1),(.86,0)):
                U,V=1.25*m,.62*m if m==1 else .62-.17;C=[(-U,-V),(U,-V),(U,V),(-U,V),(-U,-V)]
                for (a1,b1),(a2,b2) in zip(C,C[1:]):P+=courbe([pt(a1+(a2-a1)*j/12,b1+(b2-b1)*j/12) for j in range(13)],c,.018)
            P+=courbe([pt(.26*math.cos(q*math.pi/12),.26*math.sin(q*math.pi/12)) for q in range(25)],2,.018)
    elif nom=='dominos':
        # une rangée qui tombe : les premiers sont couchés sur les suivants
        for k in range(9):
            a=[1.12,1.02,.9,.74,.52,.26,.05,0,0][k];x0=(k-4)*.62;W,H,E=.52,1.75,.13
            def pt(u,v,w):return[x0+w*math.cos(a)+v*math.sin(a),u,v*math.cos(a)-w*math.sin(a)+E*math.sin(a)]
            C=[(u,v,w) for u in(-W,W) for v in(0,H) for w in(-E,E)]
            for i,p in enumerate(C):
                for q in C[i+1:]:
                    if sum(b!=c for b,c in zip(p,q))==1:P+=courbe([pt(*p),pt(*q)],1,.011)
            for w in(-E,E):
                P+=courbe([pt(-W*.8,H/2,w),pt(W*.8,H/2,w)],2,.016)
                for u,v in((0,H*.25),(-.22,H*.68),(.22,H*.82)):P+=courbe([pt(u+.09*math.cos(q*math.pi/8),v+.09*math.sin(q*math.pi/8),w) for q in range(17)],2,.02)
    elif nom=='panier':
        for z,r in((0,1.05),(.06,1.05),(1.1,1.5),(1.2,1.5)):P+=courbe([[r*math.cos(a*math.pi/36),r*math.sin(a*math.pi/36),z] for a in range(73)],1 if z>1 else 0,.014)
        for s1 in(-1,1):
            for k in range(20):P+=courbe([[(1.05+.45*v/12)*math.cos(k*math.pi/10+s1*v*.045),(1.05+.45*v/12)*math.sin(k*math.pi/10+s1*v*.045),1.1*v/12] for v in range(13)],0,.022)
        for w in(-.07,.07):P+=courbe([[1.5*math.cos(a*math.pi/30),w,1.15+1.55*math.sin(a*math.pi/30)] for a in range(31)],1,.014)
        for k in range(9):
            a=k*2*math.pi/8;d=.92 if k<8 else 0;c=[d*math.cos(a),d*math.sin(a),1.28 if k<8 else 1.5];r=.33
            for e in(0,math.pi/3,2*math.pi/3):P+=courbe([[c[0]+r*math.sin(b*math.pi/12)*math.cos(e),c[1]+r*math.sin(b*math.pi/12)*math.sin(e),c[2]+r*math.cos(b*math.pi/12)] for b in range(25)],2 if k%3==0 else 0,.022)
            P+=courbe([[c[0]+r*math.cos(b*math.pi/12),c[1]+r*math.sin(b*math.pi/12),c[2]] for b in range(25)],2 if k%3==0 else 0,.022)
    else:return None
    return P
def cadrer(P):
    # tient dans la scène de l'hologramme : hauteur 3,8 au plus, largeur 4,6 au plus, posé à zéro
    lo=[min(p[i] for p in P) for i in range(3)];hi=[max(p[i] for p in P) for i in range(3)];k=min(3.8/(hi[2]-lo[2]),4.6/math.hypot(hi[0]-lo[0],hi[1]-lo[1])*1.15)
    for p in P:p[0]=round((p[0]-(lo[0]+hi[0])/2)*k,3);p[1]=round((p[1]-(lo[1]+hi[1])/2)*k,3);p[2]=round((p[2]-lo[2])*k,3);p[3:6]=[round(x,2) for x in p[3:6]]
    return P
Q=dessine()
if Q:
    if len(Q)>17000:random.Random(1).shuffle(Q);Q=Q[:17000]
    random.Random(2).shuffle(Q);json.dump(cadrer(Q),open(out,'w'),separators=(',',':'));print(nom,len(Q),'points');sys.exit()
src=open(ST,encoding='utf8').read().split("# sol, fond, lumières")[0]
sys.argv=['studio.py',nom,'/tmp/'];g={'__name__':'x','__file__':ST}
src=src.replace("    # la mer\n","    return\n    # la mer\n");exec(compile(src,'studio','exec'),g)
import bpy
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();T=[];AR=[]
from mathutils import Vector
for o in bpy.context.scene.objects:
    if o.type not in('MESH','CURVE','FONT'):continue
    e=o.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();M=o.matrix_world;c=0
    s=o.active_material.name if o.active_material else ''
    cl={'ivoire':1,'or':2,'emeraude':2}.get(s.split('.')[0],0)
    for t in m.loop_triangles:
        a,b,d=[M@m.vertices[i].co for i in t.vertices];n=(b-a).cross(d-a);A=n.length/2
        if A>1e-9:T.append((A,a,b,d,n.normalized(),cl))
    AD={}
    for q in m.polygons:
        for ek in q.edge_keys:AD.setdefault(ek,[]).append(q.normal.copy())
    for (u,v),ns in AD.items():
        if len(ns)<2 or ns[0].angle(ns[1],0)>.6:
            a,b=M@m.vertices[u].co,M@m.vertices[v].co;AR.append(((b-a).length,a,b,(M.to_3x3()@ns[0]).normalized(),cl))
R=random.Random(4);W=[t[0] for t in T];P=[]
for A,a,b,d,n,c in R.choices(T,W,k=N):
    u,v=R.random(),R.random()
    if u+v>1:u,v=1-u,1-v
    p=a+(b-a)*u+(d-a)*v;P.append([round(x,3) for x in(*p,*n)]+[c])
S=len(P)
for l,a,b,n,c in(R.choices(AR,[x[0] for x in AR],k=int(N*1.6)) if AR else []):
    p=a+(b-a)*R.random();P.append([round(x,3) for x in(*p,*n)]+[c+3])
R.shuffle(P);print('aretes',len(AR),sum(x[0] for x in AR))
json.dump(P if nom=='navire' else cadrer(P),open(out,'w'),separators=(',',':'));print(nom,len(T),'triangles',len(P),'points')
