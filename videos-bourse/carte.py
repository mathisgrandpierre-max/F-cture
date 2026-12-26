"""carte.py script.json dossier [image t] : survol 3D de la Terre calé sur la voix -> fond.mp4 + reperes.json
Relief : Terrain Tiles (Mapzen, AWS Open Data). Côtes : Natural Earth (domaine public)."""
import json,sys,os,math,subprocess,glob
import numpy as np,cv2
W,H,FPS=1080,1920,30;OUT=os.environ.get("OUTILS","/tmp/outils-video")+"/carte";cv2.setNumThreads(1)
CY=.43;FOC=1500.  # centre de visée (hauteur) et focale, en pixels
rad=math.radians
def merc(lon,lat):return (lon+180)/360,(1-np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2
def vec(lon,lat):
    a,b=np.radians(lon),np.radians(lat);return np.stack([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)],-1)
# ---------- préparation (une seule fois) ----------
def cotes(n):
    """tracés de topojson -> liste de (lon,lat)"""
    d=json.load(open(f"{OUT}/node_modules/world-atlas/land-{n}.json"));sx,sy=d["transform"]["scale"];tx,ty=d["transform"]["translate"];A=[]
    for a in d["arcs"]:p=np.cumsum(np.array(a,float),0);A.append(p*[sx,sy]+[tx,ty])
    P=[]
    def anneau(r):return np.concatenate([(A[i] if i>=0 else A[~i][::-1])[(k>0):] for k,i in enumerate(r)])
    for g in d["objects"]["land"]["geometries"]:
        for poly in(g["arcs"] if g["type"]=="MultiPolygon" else [g["arcs"]]):P.append([anneau(r) for r in poly])
    return P
def texture(z,x0,x1,y0,y1,terre):
    n=256;E=np.zeros(((y1-y0+1)*n,(x1-x0+1)*n),np.float32)
    for x in range(x0,x1+1):
        for y in range(y0,y1+1):
            i=cv2.imread(f"{OUT}/tuiles/{z}_{x}_{y}.png")
            if i is None and z==8:  # tuile précise absente : on agrandit le relief général, sinon un bloc plus clair apparaît
                g=cv2.imread(f"{OUT}/tuiles/5_{x//8}_{y//8}.png")
                if g is not None:
                    g=g.astype(np.float32);g=g[:,:,2]*256+g[:,:,1]+g[:,:,0]/256-32768;u,v=x%8*32,y%8*32
                    E[(y-y0)*n:(y-y0+1)*n,(x-x0)*n:(x-x0+1)*n]=cv2.resize(cv2.copyMakeBorder(g,2,2,2,2,cv2.BORDER_REPLICATE)[v:v+36,u:u+36],(288,288),interpolation=cv2.INTER_CUBIC)[16:272,16:272];continue
            if i is not None:i=i.astype(np.float32);E[(y-y0)*n:(y-y0+1)*n,(x-x0)*n:(x-x0+1)*n]=i[:,:,2]*256+i[:,:,1]+i[:,:,0]/256-32768
    N=2**z*n;M=np.zeros(E.shape,np.uint8)
    for poly in terre:
        # un contour qui traverse le méridien 180 est déroulé, puis dessiné des deux côtés
        ext=np.degrees(np.unwrap(np.radians(poly[0][:,0])));tours=(-360,0,360) if ext.max()>180.5 or ext.min()<-180.5 else (0,)
        for dx in tours:
            L=[]
            for r in poly:
                u,v=merc(np.degrees(np.unwrap(np.radians(r[:,0])))+dx,np.clip(r[:,1],-85,85));L.append(np.round(np.stack([u*N-x0*n,v*N-y0*n],1)*16).astype(np.int32))
            if any((q.max(0)>0).all() and (q.min(0)<[E.shape[1]*16,E.shape[0]*16]).all() for q in L):cv2.fillPoly(M,L,255,cv2.LINE_AA,4)
    m=M.astype(np.float32)/255;S=cv2.GaussianBlur(E,(0,0),.8);k=3.2 if z<7 else .42
    gx=cv2.Sobel(S,cv2.CV_32F,1,0,ksize=3)/8;gy=cv2.Sobel(S,cv2.CV_32F,0,1,ksize=3)/8
    pente=40000000/N;f=k*(26 if z<7 else 60)/pente;om=(gx+gy)*f;om=om/np.sqrt(1+(gx*gx+gy*gy)*f*f+.0)
    global ISO
    ISO=courbes(S,m,z)
    sol=.30+.25*np.clip(om,-1,1)+.15*np.clip(E/4200,0,1);mer=.105+.055*np.clip(om*.6,-1,1)+.05*np.clip(1+E/4500,0,1)
    return np.clip((sol*m+mer*(1-m))*255,0,255).astype(np.uint8),M
def courbes(S,m,z):
    """courbes de niveau fines, déjà lissées"""
    o=np.zeros(S.shape,np.float32);gx=cv2.Sobel(S,cv2.CV_32F,1,0,ksize=3)/8;gy=cv2.Sobel(S,cv2.CV_32F,0,1,ksize=3)/8;g=np.sqrt(gx*gx+gy*gy)+1e-3
    for pas,f in((500 if z<7 else 100,1.),):
        d=np.abs((S/pas+.5)%1-.5)*pas/g;o+=np.clip(1.25-d,0,1)*f*np.clip(pas/g/4,0,1)
    return np.clip(o*(.35+.65*m)*255,0,255).astype(np.uint8)
def preparer():
    f=OUT+"/relief2.npz"
    if os.path.exists(f):return np.load(f)
    P=cotes("10m");o={}
    o["t0"],o["m0"]=texture(5,0,31,0,31,P);o["i0"]=ISO;o["b0"]=np.array([0,0,1,1.])
    G=[tuple(map(int,os.path.basename(p)[2:-4].split("_"))) for p in glob.glob(OUT+"/tuiles/8_*.png")];G=[g for g in G if g[0]<9999]
    k=0;reste=set(G)
    while reste:  # une région = un pavé de tuiles qui se touchent
        pile=[reste.pop()];bloc=[]
        while pile:
            a=pile.pop();bloc.append(a)
            for b in((a[0]+1,a[1]),(a[0]-1,a[1]),(a[0],a[1]+1),(a[0],a[1]-1)):
                if b in reste:reste.remove(b);pile.append(b)
        X=[b[0] for b in bloc];Y=[b[1] for b in bloc];k+=1;o[f"t{k}"],o[f"m{k}"]=texture(8,min(X),max(X),min(Y),max(Y),P);o[f"i{k}"]=ISO;o[f"b{k}"]=np.array([min(X),min(Y),max(X)+1,max(Y)+1])/256
    np.savez(f,**o);return np.load(f)
R=preparer();NR=sum(1 for k in R.files if k[0]=="t");TX=[(np.dstack([R[f"t{i}"],R[f"m{i}"],R[f"i{i}"]]),0,R[f"b{i}"]) for i in range(NR)]
def traits(n,pas):
    L=[]
    for poly in cotes(n):
        for r in poly:
            for i in range(0,len(r),pas):
                q=r[i:i+pas+1]
                if len(q)>1:v=vec(q[:,0],q[:,1]);c=v.mean(0);c/=np.linalg.norm(c);L.append((v,c,float(np.arccos(np.clip((v@c).min(),-1,1)))))
    return L,np.array([l[1] for l in L]),np.array([l[2] for l in L])
C50=traits("50m",60);C10=traits("10m",80)
GRA=[vec(np.full(91,x),np.linspace(-80,80,91)) for x in range(-180,180,15)]+[vec(np.linspace(-180,180,181),np.full(181,y)) for y in range(-75,76,15)]
# ---------- caméra ----------
def repere(lon,lat,cap):
    n=vec(lon,lat);e=np.array([-math.sin(rad(lon)),math.cos(rad(lon)),0]);no=np.cross(n,e);c,s=math.cos(rad(cap)),math.sin(rad(cap));return n,no*c+e*s
def camera(lon,lat,d,inc,cap):
    n,av=repere(lon,lat,cap);p=n+d*(math.cos(rad(inc))*n-math.sin(rad(inc))*av);f=n-p;f/=np.linalg.norm(f);r=np.cross(f,n if inc>1 else av);r=np.cross(f,av) if np.linalg.norm(r)<1e-6 else r;r/=np.linalg.norm(r);u=np.cross(r,f);return p,f,r,u
def projeter(V,cam):
    p,f,r,u=cam;q=V-p;z=q@f;vis=(V@p)>1.0;z=np.maximum(z,1e-6);return np.stack([W/2+FOC*(q@r)/z,H*CY-FOC*(q@u)/z],-1),vis
ech=2;gx,gy=np.meshgrid(np.arange(W//ech)*ech+ech/2,np.arange(H//ech)*ech+ech/2);GX=((gx-W/2)/FOC).astype(np.float32);GY=(-(gy-H*CY)/FOC).astype(np.float32)
def fond(cam,d,t):
    p,f,r,u=cam;D=f[None,None]+GX[...,None]*r+GY[...,None]*u;D/=np.linalg.norm(D,axis=-1,keepdims=True)
    b=D@p;c=p@p-1;q=b*b-c;hit=q>0;s=-b-np.sqrt(np.maximum(q,0));P=p+s[...,None]*D
    lon=np.degrees(np.arctan2(P[...,1],P[...,0]));lat=np.degrees(np.arcsin(np.clip(P[...,2],-1,1)));mx,my=merc(lon,np.clip(lat,-84.9,84.9))
    I=None
    for i,(T,_,B) in enumerate(TX):
        x=((mx-B[0])/(B[2]-B[0])*T.shape[1]-.5).astype(np.float32);y=((my-B[1])/(B[3]-B[1])*T.shape[0]-.5).astype(np.float32)
        if i==0:I=cv2.remap(T,x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)/255;continue
        k=np.clip((.55-d)/.35,0,1)
        if k<=0:continue
        bord=np.minimum(np.minimum(x,T.shape[1]-x)/160,np.minimum(y,T.shape[0]-y)/160);a=np.clip(bord,0,1)*k
        if a.max()<=0:continue
        J=cv2.remap(T,x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)/255;I=I*(1-a[...,None])+J*a[...,None]
    # hologramme : continents en points lumineux, courbes de niveau, balayage radar
    rel,ter,iso=I[...,0],I[...,1],I[...,2];inc=np.clip(-(D*P).sum(-1),0,1);cible=p+f*d;dist=np.linalg.norm(P-cible,axis=-1)/max(d,.05);foyer=np.exp(-(dist/1.25)**2)
    niv=np.log2(max(d,.03)*1.15);n0=math.floor(niv);fr=doux((niv-n0-.34)/.32);pts=np.zeros(rel.shape,np.float32)
    px=s*ech/FOC*57.3  # taille d'un pixel calculé, en degrés
    for n,w in((n0,1-fr),(n0+1,fr)):
        c=.62*2.**n;j=np.floor(lat/c);la=(j+.5)*c;cl=c/np.maximum(.08,np.cos(np.radians(la)));i=np.floor(lon/cl+.5*(j%2));lo=(i+.5-.5*(j%2))*cl
        r=np.hypot((lon-lo)*np.cos(np.radians(lat)),(lat-la)/np.clip(inc,.3,1)**0);R0=c*(.17+.17*np.clip(rel*1.5,0,1));pts+=w*np.clip((R0-r)/np.maximum(px,1e-5)+.5,0,1)*np.clip(c/px/3.2,0,1)
    bal=np.exp(-np.maximum(0,((t*.16-dist/3.2)%1))*7)*.5  # onde qui s'éloigne du centre
    lum=(.42+.75*foyer)*np.clip(inc*1.9,.12,1);A=np.exp(-np.maximum(0,-q)*22)*(~hit);bord=np.clip(1-inc*1.6,0,1)**2*hit
    T=np.where(hit,ter,0);P1=T*pts*lum*(.62+.55*bal);F1=np.where(hit,(.035+.10*T*(.35+rel))*lum+bord*.10,0);C1=np.where(hit,iso*lum*(.10+.12*np.clip((.8-d)/.5,0,1)),0)
    haut=np.linspace(0,1,rel.shape[0],dtype=np.float32)[:,None]
    rgb=np.zeros(rel.shape+(3,),np.float32)  # B,G,R
    rgb[...,0]=.075+.045*haut+F1*1.55+P1*1.0+C1*1.0+A*.62;rgb[...,1]=.030+.022*haut+F1*.85+P1*.87+C1*.72+A*.42;rgb[...,2]=.012+F1*.22+P1*.46+C1*.25+A*.12
    return cv2.resize(rgb,(W,H),interpolation=cv2.INTER_CUBIC)
def lignes(M,V,cam,c,ep):
    P,vis=projeter(V,cam)
    if not vis.any():return
    ok=vis&(np.abs(P)<6000).all(-1);k=np.flatnonzero(np.diff(np.concatenate([[0],ok.view(np.int8),[0]])))
    for a,b in zip(k[::2],k[1::2]):
        if b-a>1:cv2.polylines(M,[np.round(P[a:b]*16).astype(np.int32)],False,c,ep,cv2.LINE_AA,4)
def arc(a,b,n=120):
    return a,b,n
def grand_cercle(P,n=70):
    """courbe douce par des points de passage"""
    P=np.array(P,float);O=[]
    for i in range(len(P)-1):
        p0,p1,p2,p3=P[max(0,i-1)],P[i],P[i+1],P[min(len(P)-1,i+2)];t=np.linspace(0,1,n,endpoint=i==len(P)-2)[:,None];O.append(.5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
    O=np.concatenate(O);return vec(O[:,0],O[:,1])
def doux(x):x=min(1,max(0,x));return x*x*x*(x*(6*x-15)+10)
def cles(D,T):
    K=[]
    for s,q in zip(D["scenes"],T["scenes"]):
        for k in s.get("camera",[]):
            i=k.get("p",0);t=q["t"] if i==0 else q["phrases"][i]["t"];K.append((t+k.get("r",0),k.get("d",3.),*k["v"][:3],k["v"][3] if len(k["v"])>3 else 0,k["v"][4] if len(k["v"])>4 else 0))
    return K
def etat(K,t):
    e=np.array(K[0][2:],float);e[2]=math.log(e[2])
    for i,k in enumerate(K[1:]):
        if t<=k[0]:break
        c=np.array(k[2:],float);c[2]=math.log(c[2]);c[0]=e[0]+(c[0]-e[0]+180)%360-180;x=doux((t-k[0])/k[1]);an=math.degrees(math.acos(max(-1,min(1,float(vec(e[0],e[1])@vec(c[0],c[1]))))));haut=max(0,math.log(max(.05,an/38))-max(e[2],c[2])) if an>8 else 0;y=doux((t-k[0])/k[1]*1.0);e=e+(c-e)*y;e[2]+=haut*math.sin(math.pi*x)**1.3
    # la caméra ne s'arrête jamais tout à fait
    return e[0],e[1],math.exp(e[2])*(1+.02*math.sin(t*.35)),e[3],e[4]+1.6*math.sin(t*.23)
def image(D,T,K,t):
    lon,lat,d,inc,cap=etat(K,t);cam=camera(lon,lat,d,inc,cap);I=fond(cam,d,t);M=np.zeros((H,W),np.uint8);G=np.zeros((H,W),np.uint8);n=vec(lon,lat);vue=min(1.45,.25+d*1.6)
    for g in GRA:lignes(G,g,cam,90,1)
    L,c,r=C10 if d<.7 else C50;proche=np.arccos(np.clip(c@n,-1,1))-r<vue
    for i in np.flatnonzero(proche):lignes(M,L[i][0],cam,255,2 if d<.7 else 1)
    m=M.astype(np.float32)/255;h=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),3),(W,H))
    I+=(m*(.62 if d<.7 else .42)+h*.32)[...,None]*np.array([1,.84,.40],np.float32);I+=(G.astype(np.float32)/255*.16)[...,None]*np.array([1,.75,.3],np.float32)
    pts={};R2=np.zeros((H,W),np.uint8);tete=None
    for si,(s,q) in enumerate(zip(D["scenes"],T["scenes"])):
        if not(q["t"]-.05<=t<q["fin"]+.05):continue
        for rt in s.get("routes",[]):
            t0=q["phrases"][rt.get("p",0)]["t"]+rt.get("r",0);x=doux((t-t0)/rt.get("d",4.))
            if x>0:
                V=grand_cercle(rt["pts"]);k=max(2,int(len(V)*x));lignes(R2,V[:k],cam,255,5);z,vi=projeter(V[k-1:k],cam)
                if vi[0]:tete=z[0]
        for j,pt in enumerate(s.get("lieux",[])):
            z,vi=projeter(vec(np.array([pt["v"][0]]),np.array([pt["v"][1]])),cam);pts[j]=[round(float(z[0][0]),1),round(float(z[0][1]),1),bool(vi[0])]
    if R2.any():
        r=R2.astype(np.float32)/255;h=cv2.resize(cv2.GaussianBlur(cv2.resize(r,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),5),(W,H));I=I*(1-r[...,None])+r[...,None]*np.array([.42,.80,1.],np.float32);I+=h[...,None]*np.array([.15,.55,.9],np.float32)
        if tete is not None:
            hal=np.zeros((H,W),np.uint8);cv2.circle(hal,tuple(np.round(tete*16).astype(int)),11*16,255,-1,cv2.LINE_AA,4);a=(hal/255.)[...,None].astype(np.float32);I=I*(1-a)+a
    # grain fin : pas de bandes dans les noirs
    I+=np.random.default_rng(int(t*FPS)%9).normal(0,.007,(H//2,W//2)).astype(np.float32).repeat(2,0).repeat(2,1)[...,None]
    return np.clip(I*255,0,255).astype(np.uint8),pts
def main():
    src,dos=sys.argv[1:3];D=json.load(open(src,encoding="utf8"));T=json.load(open(dos+"/temps.json"));K=cles(D,T)
    if len(sys.argv)>4 and sys.argv[3]=="image":cv2.imwrite(dos+"/essai.png",image(D,T,K,float(sys.argv[4]))[0]);return
    n=T["images"]
    if len(sys.argv)>4:  # ouvrier : tranche k sur N
        k,N=int(sys.argv[3]),int(sys.argv[4]);a,b=n*k//N,n*(k+1)//N;p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","14","-pix_fmt","yuv420p","-g","30",f"{dos}/fond{k}.mp4"],stdin=subprocess.PIPE);J=[]
        for i in range(a,b):I,z=image(D,T,K,i/FPS);p.stdin.write(I.tobytes());J.append(z)
        p.stdin.close();p.wait();json.dump(J,open(f"{dos}/reperes{k}.json","w"));return
    N=os.cpu_count() or 2;P=[subprocess.Popen([sys.executable,__file__,src,dos,str(k),str(N)]) for k in range(N)]
    if any([p.wait() for p in P]):sys.exit("carte : échec")
    open(dos+"/liste.txt","w").write("".join(f"file 'fond{k}.mp4'\n" for k in range(N)));subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",dos+"/liste.txt","-c","copy",dos+"/fond.mp4"],check=True)
    json.dump(sum([json.load(open(f"{dos}/reperes{k}.json")) for k in range(N)],[]),open(dos+"/reperes.json","w"))
    for k in range(N):os.remove(f"{dos}/fond{k}.mp4");os.remove(f"{dos}/reperes{k}.json")
main()
