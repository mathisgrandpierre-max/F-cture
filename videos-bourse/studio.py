"""studio.py objet sortie [largeur echantillons images debut fin] : images 3D de studio (Blender). Images originales, sans droits de tiers."""
import bpy,math,sys,random
from mathutils import Vector
A=sys.argv[1:];NOM=A[0];OUT=A[1];LW=int(A[2]) if len(A)>2 else 540;SPP=int(A[3]) if len(A)>3 else 32;NF=int(A[4]) if len(A)>4 else 1;F0=int(A[5]) if len(A)>5 else 0;F1=int(A[6]) if len(A)>6 else NF
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;R=random.Random(7);pi=math.pi
def hexa(h):
    v=[int(h[i:i+2],16)/255 for i in(1,3,5)];return [x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v]+[1]
def mat(n,c,metal=0,rug=.5,trans=0,ior=1.45,coat=0,emi=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes.get("Principled BSDF");I=b.inputs
    I["Base Color"].default_value=hexa(c);I["Metallic"].default_value=metal;I["Roughness"].default_value=rug;I["Transmission Weight"].default_value=trans;I["IOR"].default_value=ior;I["Coat Weight"].default_value=coat;I["Coat Roughness"].default_value=.08
    if emi:I["Emission Color"].default_value=hexa(c);I["Emission Strength"].default_value=emi
    return m
OR=mat("or","#E2AE4E",1,.24);IV=mat("ivoire","#ECE7DC",0,.42,coat=.35);EM=mat("emeraude","#12A56F",0,.28,coat=.6);EN=mat("encre","#1A2230",0,.35,coat=.5);VE=mat("verre","#FAFFFD",0,.03,1,1.45);VG=mat("verre vert","#4FE3A8",0,.12,1,1.4);RO=mat("rouge","#E5484D",0,.3,coat=.6);AC=mat("acier","#B9C2CE",1,.22);LU=mat("lumiere","#3DDC97",0,.4,emi=5);SA=mat("sable","#E7B75A",0,.8)
def pose(o,m,lisse=True,b=0,seg=4):
    o.data.materials.clear();o.data.materials.append(m)
    if b:
        k=o.modifiers.new("b","BEVEL");k.width=b;k.segments=seg;k.limit_method="ANGLE"
    if hasattr(o.data,"polygons"):
        for p in o.data.polygons:p.use_smooth=True
        o.data.set_sharp_from_angle(angle=.6)
        k=o.modifiers.new("n","WEIGHTED_NORMAL");k.keep_sharp=True
    return o
def cube(x,y,z,a,b,c,m,bv=.03,rz=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z));o=bpy.context.object;o.scale=(a,b,c);bpy.ops.object.transform_apply(location=False,rotation=False);o.rotation_euler.z=rz;return pose(o,m,b=bv)
def cyl(x,y,z,r,h,m,bv=.02,v=96,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=(x,y,z),vertices=v,rotation=rot);return pose(bpy.context.object,m,b=bv)
def boule(x,y,z,r,m,e=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=(x,y,z),segments=64,ring_count=32);o=bpy.context.object;o.scale=e;return pose(o,m)
def tube(P,r,m,cyc=False,bez=True):
    c=bpy.data.curves.new("t","CURVE");c.dimensions="3D";c.bevel_depth=r;c.bevel_resolution=8;c.resolution_u=24;s=c.splines.new("BEZIER" if bez else "POLY")
    (s.bezier_points if bez else s.points).add(len(P)-1)
    for q,p in zip(s.bezier_points if bez else s.points,P):
        if bez:q.co=p;q.handle_left_type=q.handle_right_type="AUTO"
        else:q.co=(*p,1)
    s.use_cyclic_u=cyc;c.use_fill_caps=True;o=bpy.data.objects.new("t",c);S.collection.objects.link(o);c.materials.append(m);return o
def texte(t,z,m,ex=.02):
    c=bpy.data.curves.new("x","FONT");c.body=t;c.size=z;c.extrude=ex;c.bevel_depth=.006;c.align_x=c.align_y="CENTER"
    c.font=bpy.data.fonts.load("/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf",check_existing=True);o=bpy.data.objects.new("x",c);S.collection.objects.link(o);c.materials.append(m);return o
def tour(P,m,seg=128,bv=0,doux=True):
    """solide de révolution : P = [(rayon, hauteur)]"""
    if doux:
        Q=[]
        for i in range(len(P)-1):
            a,b,c,d=[P[max(0,min(len(P)-1,i+k))] for k in(-1,0,1,2)]
            for u in range(8):
                u/=8;Q.append(tuple(max(0,.5*(2*b[j]+(c[j]-a[j])*u+(2*a[j]-5*b[j]+4*c[j]-d[j])*u*u+(3*b[j]-a[j]-3*c[j]+d[j])*u**3)) if j==0 else .5*(2*b[j]+(c[j]-a[j])*u+(2*a[j]-5*b[j]+4*c[j]-d[j])*u*u+(3*b[j]-a[j]-3*c[j]+d[j])*u**3) for j in(0,1)))
        P=Q+[P[-1]]
    v=[];f=[];n=len(P)
    for i in range(seg):
        a=2*pi*i/seg
        for r,z in P:v.append((r*math.cos(a),r*math.sin(a),z))
    for i in range(seg):
        for j in range(n-1):a=i*n+j;b=((i+1)%seg)*n+j;f.append((a,b,b+1,a+1))
    d=bpy.data.meshes.new("r");d.from_pydata(v,[],f);d.validate();o=bpy.data.objects.new("r",d);S.collection.objects.link(o);bpy.context.view_layer.objects.active=o;return pose(o,m,b=bv)
def groupe(L,loc=(0,0,0),rot=(0,0,0)):
    e=bpy.data.objects.new("g",None);S.collection.objects.link(e)
    for o in L:o.parent=e
    e.location=loc;e.rotation_euler=rot;return e
def piece(x,y,z,r=.62,rot=(0,0,0),e=.13,signe=True):
    L=[cyl(0,0,0,r,e,OR,.018,128),]
    for s in(1,-1):
        bpy.ops.mesh.primitive_torus_add(major_radius=r*.88,minor_radius=.022,location=(0,0,s*e/2),major_segments=96);L.append(pose(bpy.context.object,OR))
    if signe:t=texte("€",r*1.25,OR,.03);t.location=(0,0,e/2);L.append(t)
    return groupe(L,(x,y,z),rot)
cible=Vector((0,0,1.35));cam_d=13.2;cam_h=2.6;cam_a=-.38;anim=None
def pieces():
    for x,n in((-1.35,4),(0,8),(1.35,13)):
        for i in range(n):piece(x+R.uniform(-.035,.035),R.uniform(-.035,.035),.07+i*.142,.6,(0,0,R.uniform(0,6)),signe=i==n-1)
    piece(-.75,-1.35,.52,.52,(1.35,0,.5))
def part():
    def q(a,b,m,sort=0,h=.62,r=1.75):
        n=max(8,int(64*(b-a)/(2*pi)));P=[(0,0)]+[(r*math.cos(a+(b-a)*i/n),r*math.sin(a+(b-a)*i/n)) for i in range(n+1)];k=len(P);v=[(x,y,0) for x,y in P]+[(x,y,h) for x,y in P];f=[tuple(range(k))[::-1],tuple(range(k,2*k))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]
        d=bpy.data.meshes.new("q");d.from_pydata(v,[],f);o=bpy.data.objects.new("q",d);S.collection.objects.link(o);bpy.context.view_layer.objects.active=o;pose(o,m,False,b=.035);c=(a+b)/2;o.location=(math.cos(c)*sort,math.sin(c)*sort,0);return o
    g=pi/4;L=[]
    for i in range(8):L.append(q(i*g+.012,(i+1)*g-.012,EM if i==6 else IV,.75 if i==6 else .03,.8 if i==6 else .62))
    groupe(L,(0,0,1.3),(.62,0,-.1));
def panier():
    tour([(.05,.0),(.9,.02),(1.5,.45),(1.75,1.15),(1.8,1.2),(1.7,1.2),(1.42,.52),(.85,.12),(.0,.1)],VE)
    M=[IV,EM,OR,EN,AC,VG,IV,EM];P=[]
    for k in range(4000):
        r=R.uniform(.2,.36);z=R.uniform(.3,2.0);w=(1.3 if z>.75 else .55+z)-r*.75;a=R.uniform(0,2*pi);d=w*math.sqrt(R.random());p=(d*math.cos(a),d*math.sin(a),z+.12)
        if p[2]+math.hypot(p[0],p[1])*.45>2.0:continue
        if w>0 and all(math.dist(p,q[:3])>r+q[3]-.01 for q in P):P.append((*p,r));boule(*p,r,M[len(P)%8])
        if len(P)>44:break
def sablier():
    n=40;P=[]
    for i in range(n+1):
        u=-1+2*i/n;P.append((.09+.92*abs(math.sin(u*pi/2))**1.35*(1 if abs(u)<.93 else 1-(abs(u)-.93)*3),1.65+u*1.32))
    tour(P,VE);tour([(0,.36),(.78,.36),(.86,.55),(.55,.85),(.0,1.12)],SA);tour([(0,1.72),(.1,1.76),(.42,2.12),(.62,2.32),(.0,2.26)],SA);cyl(0,0,1.4,.022,.8,SA,0)
    for z in(.18,3.12):cyl(0,0,z,1.2,.22,EN,.05);cyl(0,0,z+(.13 if z<1 else -.13),1.08,.04,OR,.01)
    for i in range(3):a=i*2*pi/3+.5;cyl(math.cos(a)*1.05,math.sin(a)*1.05,1.65,.05,2.8,OR,0)
def courbe():
    H=[.7,1.05,.85,1.45,1.3,1.95,2.6]
    for i,h in enumerate(H):cube(-2.1+i*.7,0,h/2,.46,.46,h,EM if i==6 else EN if i%2 else IV,.04)
    tube([(-2.1+i*.7,-.05,h+.38) for i,h in enumerate(H)],.055,LU);boule(2.1,-.05,2.98,.15,LU)
def barres():
    for i,h in enumerate([.8,1.4,2.1,3.0]):cube(-1.5+i,0,h/2,.7,.7,h,VG if i==3 else VE,.05);cube(-1.5+i,0,.03,.8,.8,.06,OR,.01)
def balance():
    cyl(0,0,.1,.9,.2,EN,.05);cyl(0,0,1.6,.06,3.0,OR,.01);boule(0,0,3.15,.15,OR);t=.2
    for s,m in((-1,EM),(1,IV)):
        x=s*1.65*math.cos(t);z=3.0-s*1.65*math.sin(t);tour_=tour([(0,0),(.4,.02),(.75,.18),(.78,.2),(.74,.2),(.4,.07),(0,.05)],OR);tour_.location=(x,0,z-1.5)
        for a in range(3):q=a*2*pi/3;tube([(x,0,z),(x+.76*math.cos(q),.76*math.sin(q),z-1.3)],.012,OR,bez=False)
        if s<0:
            piece(x,0,z-1.33,.42)
        else:
            for k in range(4):piece(x,0,z-1.33+k*.13,.42)
    o=cyl(0,0,3.0,.045,3.3,OR,0,rot=(0,pi/2+t,0))
def dominos():
    for i in range(9):
        a=max(0,1.12-.17*max(0,i-1)) if i<7 else 0;o=cube(0,0,0,.2,1.0,1.9,RO if i==4 else IV if i%2 else EN,.05);x=-2.5+i*.66;o.rotation_euler=(0,a,0);o.location=(x+math.sin(a)*.95,0,math.cos(a)*.95+math.sin(a)*.1)
def cadenas():
    cube(0,0,1.0,2.1,.85,1.75,EM,.2);tube([(-.68,0,1.7),(-.68,0,2.45),(0,0,3.1),(.68,0,2.45),(.68,0,1.7)],.15,AC);cyl(0,-.44,1.12,.24,.06,OR,.01,rot=(pi/2,0,0));cube(0,-.45,.8,.13,.05,.45,OR,.02)
def ville():
    for i in range(-3,4):
        for j in range(-2,4):
            h=.5+R.random()**2*2.6*(1.3-abs(i)*.22);o=(i,j)==(0,0);cube(i*.68,j*.68,(3.5 if o else h)/2,.5,.5,3.5 if o else h,EM if o else R.choice([EN,EN,IV,AC]),.025)
def oeufs():
    for k in range(3):
        a=k*.55-.6
    tour([(0,0),(1.2,.0),(1.6,.55),(1.72,.62),(1.6,.62),(1.15,.1),(0,.1)],EN)
    P=[(-.62,-.45),(.55,-.6),(0,.45),(-1.0,.35),(1.0,.3),(-.05,-.2)]
    for k,(x,y) in enumerate(P):o=boule(x,y,.72+(.55 if k==5 else 0),.42,[IV,IV,OR,IV,IV,EM][k],(1,1,1.3));o.rotation_euler=(R.uniform(-.35,.35),R.uniform(-.35,.35),0)
def bulle():
    b=boule(0,0,1.75,1.35,VE);b.modifiers.new("s","SOLIDIFY").thickness=.02
    for k in range(5):cube(-.6+k*.3,0,1.15+(.2+k*.17)/2,.2,.2,.2+k*.24,EM if k==4 else IV,.02)
    cyl(0,0,1.1,.85,.06,OR,.01)
def glace():
    G=mat("glace","#F2FBFF",0,.02,1,1.24);cube(0,0,1.15,2.2,2.2,2.2,G,.26,rz=-.16);piece(0,0,1.15,.72,(1.35,0,-.38+.12));tour([(0,0),(1.95,0),(2.15,.03),(1.95,.075),(0,.085)],mat("eau","#E8F6FF",0,.02,1,1.2)).scale=(1.0,.9,1)
def loupe():
    H=[.5,.9,.7,1.2,1.0,1.6]
    for i,h in enumerate(H):cube(-1.75+i*.7,.5,h/2,.46,.46,h,EM if i==3 else IV if i%2 else EN,.04)
    L=[];bpy.ops.mesh.primitive_torus_add(major_radius=.95,minor_radius=.09,major_segments=96,minor_segments=24);L.append(pose(bpy.context.object,OR));v=boule(0,0,0,.93,VE,(1,1,.14));L.append(v);L.append(cyl(0,-1.75,0,.11,1.45,EN,.04,rot=(pi/2,0,0)));L.append(cyl(0,-1.05,0,.07,.3,OR,.01,rot=(pi/2,0,0)));groupe(L,(.3,-1.0,1.75),(1.25,.0,.45))
def echecs():
    pion=[(0,0),(.62,0),(.64,.12),(.5,.24),(.42,.32),(.25,.6),(.19,1.05),(.34,1.12),(.34,1.18),(.2,1.24),(.32,1.42),(.36,1.6),(.3,1.78),(.16,1.9),(0,1.93)]
    roi=[(0,0),(.72,0),(.75,.14),(.6,.28),(.5,.38),(.3,.8),(.23,1.75),(.44,1.84),(.44,1.92),(.27,2.0),(.42,2.55),(.36,2.62),(.0,2.75)]
    for x,y in((-1.35,-.5),(1.25,-.7),(-.6,1.1)):tour(pion,IV).location=(x,y,0)
    tour(roi,EM).location=(.1,.2,0);cube(.1,.2,2.98,.12,.12,.5,OR,.02);cube(.1,.2,3.02,.38,.12,.12,OR,.02)
def documents():
    for i in range(9):cube(R.uniform(-.06,.06),R.uniform(-.06,.06),.05+i*.09,2.2,2.9,.075,IV if i%3 else EN,.01,rz=R.uniform(-.09,.09))
    L=[cube(0,0,0,2.1,2.8,.05,IV,.01)]
    for k in range(4):L.append(cube(-.35+(.0 if k%2 else .12),1.05-k*.26,.035,1.1+(.24 if k%2==0 else 0),.07,.02,EN,.004))
    for k,h in enumerate([.35,.6,.5,.95]):L.append(cube(-.6+k*.4,-1.05+h/2,.045,.26,h,.05,EM if k==3 else AC,.01))
    groupe(L,(0,-.15,1.75),(.95,0,.16))
def etiquette():
    d=bpy.data.meshes.new("e");P=[(-1,-1.5),(1,-1.5),(1,.95),(.45,1.6),(-.45,1.6),(-1,.95)];v=[(x,y,-.07) for x,y in P]+[(x,y,.07) for x,y in P];d.from_pydata(v,[],[(5,4,3,2,1,0),(6,7,8,9,10,11)]+[(i,(i+1)%6,(i+1)%6+6,i+6) for i in range(6)]);o=bpy.data.objects.new("e",d);S.collection.objects.link(o);bpy.context.view_layer.objects.active=o;pose(o,EM,False,b=.05)
    t=texte("€",1.7,IV,.03);t.location=(0,-.35,.08);bpy.ops.mesh.primitive_torus_add(major_radius=.17,minor_radius=.05,location=(0,1.15,.06));a=pose(bpy.context.object,OR);co=tube([(0,1.15,.1),(.15,1.7,.35),(.0,2.35,.1),(-.35,2.9,-.2)],.03,IV);groupe([o,t,a,co],(0,0,1.75),(1.3,.1,.3))
def cible_():
    L=[]
    for i,(r,m) in enumerate(((1.6,IV),(1.22,EN),(.84,IV),(.46,EM))):L.append(cyl(0,0,i*.07,r,.16,m,.03))
    f=cyl(0,0,1.15,.035,1.9,OR,0);L.append(f);groupe(L,(0,.2,1.75),(1.2,0,.42))
def escalier():
    for i in range(6):cube(-1.9+i*.76,0,(i+1)*.22,.74,1.5,(i+1)*.44,EM if i==5 else IV if i%2 else EN,.035)
    boule(1.9,0,3.0,.36,OR)
def anneaux():
    for i,(m,x) in enumerate(((IV,-1.0),(EM,0),(OR,1.0))):
        bpy.ops.mesh.primitive_torus_add(major_radius=.82,minor_radius=.17,major_segments=128,minor_segments=32,location=(x,0,1.7),rotation=(pi/2 if i%2 else pi/2-.95,(.0 if i%2 else .25),.15));pose(bpy.context.object,m)
def coffre():
    cube(0,0,1.5,2.7,2.0,2.7,EN,.12);cube(0,-1.0,1.5,2.2,.14,2.2,AC,.08);cyl(0,-1.13,1.5,.62,.14,OR,.03,rot=(pi/2,0,0))
    for k in range(3):a=k*pi/3+.3;cyl(0,-1.27,1.5,.055,1.7,OR,.02,rot=(0,a,0))
    cyl(0,-1.3,1.5,.2,.16,EM,.04,rot=(pi/2,0,0))
def engrenages():
    for x,z,r,n,m,p in((-.75,1.35,1.0,14,EM,0),(1.02,2.05,.76,11,IV,.16),(.75,.52,.5,8,OR,.1)):
        L=[cyl(0,0,0,r,.42,m,.03)]
        for k in range(n):a=2*pi*k/n+p;o=cube(math.cos(a)*(r+.06),math.sin(a)*(r+.06),0,.24,.2,.42,m,.03,rz=a);L.append(o)
        L.append(cyl(0,0,.05,r*.42,.42,EN,.03));groupe(L,(x,0,z),(pi/2,0,0))
def navire():
    """voilier marchand du XVIIe siècle, sur une mer sombre"""
    n=22;m=9;V=[];Fa=[]
    for i in range(n+1):
        u=i/n;x=-2.0+4.0*u;l=.62*(1-abs(2*u-1.0)**3.2)**.6+.02+(.16 if u<.12 else 0);h=.62+.62*(1-u)**3+.34*u**4
        for j in range(m+1):
            a=pi*j/m;V.append((x+(.25*u**6)*abs(math.cos(a)),-l*math.cos(a)*(1-.12*(1-math.sin(a))),.25+h*abs(math.cos(a))**1.5-.35*math.sin(a)))
    for i in range(n):
        for j in range(m):k=i*(m+1)+j;Fa.append((k,k+1,k+m+2,k+m+1))
    d=bpy.data.meshes.new("coque");d.from_pydata(V,[],Fa);o=bpy.data.objects.new("coque",d);S.collection.objects.link(o);BO=mat("bois","#5B3A22",0,.45,coat=.3);bpy.context.view_layer.objects.active=o;pose(o,BO);q=o.modifiers.new("e","SOLIDIFY");q.thickness=.05
    cube(-.1,0,.55,3.3,.95,.05,BO,.01);cube(-1.62,0,1.12,.62,.8,.42,BO,.04);cube(-1.95,0,1.2,.05,.62,.3,OR,.02)
    for s in(-1,1):
        for x in(-.95,-.45,.05,.55,1.05):cyl(x,s*.6,.52,.045,.16,OR,.01,24,rot=(pi/2,0,0))
    def voile(x,z,l,h,g):
        P=[];Q=[];a=14
        for i in range(a+1):
            for j in range(a+1):
                y=i/a*2-1;w=j/a;P.append((x+.08+g*(1-y*y)*math.sin(pi*min(1,w*.9+.1)),y*l*(1-.14*w)/2,z+w*h-.05*(1-y*y)*(1-w)*-1))
        for i in range(a):
            for j in range(a):k=i*(a+1)+j;Q.append((k,k+1,k+a+2,k+a+1))
        d=bpy.data.meshes.new("v");d.from_pydata(P,[],Q);o=bpy.data.objects.new("v",d);S.collection.objects.link(o);bpy.context.view_layer.objects.active=o;pose(o,IV);o.modifiers.new("e","SOLIDIFY").thickness=.015;cyl(x+.05,0,z+h,.028,l*.95,BO,0,24,rot=(pi/2,0,0))
    for x,H,L in((-1.15,2.5,1.25),(0,3.25,1.75),(1.15,2.7,1.45)):
        cyl(x,0,.5+H/2,.045,H,BO,0,32);voile(x,1.05 if x else 1.0,L,H*.36,.3);voile(x,1.12+H*.38,L*.74,H*.27,.22)
        fl=cube(x-.2,0,.56+H,.4,.015,.13,EM if x==0 else IV,.004)
        for s in(-1,1):tube([(x,0,.4+H*.95),(x-.12,s*.52,.75)],.008,EN,bez=False)
    b=cyl(2.25,0,1.15,.035,1.1,BO,0,32,rot=(0,1.12,0))
    # la mer
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=420,y_subdivisions=420,size=46,location=(0,8,0));me=bpy.context.object;w=[(R.uniform(1.6,7.5),R.uniform(0,6.28),R.uniform(0,6.28)) for _ in range(26)]
    for v in me.data.vertices:v.co.z=.36+sum(.05/f*math.sin(f*(v.co.x*math.cos(a)+v.co.y*math.sin(a))*1.6+p) for f,a,p in w)
    for p in me.data.polygons:p.use_smooth=True
    me.data.materials.append(mat("mer","#06141A",0,.3))
OBJ={k:v for k,v in dict(navire=navire,pieces=pieces,part=part,panier=panier,sablier=sablier,courbe=courbe,barres=barres,balance=balance,dominos=dominos,cadenas=cadenas,ville=ville,oeufs=oeufs,bulle=bulle,glace=glace,loupe=loupe,echecs=echecs,documents=documents,etiquette=etiquette,cible=cible_,escalier=escalier,anneaux=anneaux,coffre=coffre,engrenages=engrenages).items()}
if NOM=="liste":print(*OBJ);sys.exit()
OBJ[NOM]()
cam_d=dict(navire=17.5,courbe=16.6,escalier=15.8,balance=16,dominos=19.5,sablier=16.4,etiquette=17,coffre=16.2,bulle=15.8,documents=15,loupe=14.6,ville=15.5,part=14.6,echecs=14.2,panier=14.2,barres=15).get(NOM,cam_d)
# sol, fond, lumières
bpy.ops.mesh.primitive_plane_add(size=80);sol=mat("sol","#0B1017",0,.36);b=sol.node_tree.nodes["Principled BSDF"].inputs;b["Specular IOR Level"].default_value=.2;pose(bpy.context.object,sol,False)
W=bpy.data.worlds.new("w");S.world=W;W.use_nodes=True;W.node_tree.nodes["Background"].inputs[0].default_value=hexa("#0A0F16");W.node_tree.nodes["Background"].inputs[1].default_value=.55
def zone(l,sz,p,c="#FFFFFF",v=(0,0,1.3)):
    d=bpy.data.lights.new("z","AREA");d.energy=p;d.shape="RECTANGLE";d.size,d.size_y=sz;d.color=hexa(c)[:3];o=bpy.data.objects.new("z",d);S.collection.objects.link(o);o.location=l;o.rotation_euler=(Vector(v)-Vector(l)).to_track_quat("-Z","Y").to_euler();return o
zone((-4.6,-3.2,5.6),(3,4),620,"#FFF1DE");zone((5,1.5,3.2),(1.2,5),420,"#BFE9FF");zone((0,6.5,5.2),(6,1.2),260,"#8FF0C8");zone((1.5,-6.5,2.2),(4,1.4),70)
c=bpy.data.cameras.new("c");cam=bpy.data.objects.new("c",c);S.collection.objects.link(cam);S.camera=cam;c.lens=62;c.dof.use_dof=True;c.dof.aperture_fstop=1.2
def camera(u):
    a=cam_a+(-.16+.32*u);d=cam_d*(1.05-.09*u);cam.location=(math.sin(a)*d,-math.cos(a)*d,cam_h+.25*u);v=cible-Vector((0,0,1.25+dict(pieces=.9,oeufs=.7,glace=.3,etiquette=-.35).get(NOM,0)));cam.rotation_euler=(v-cam.location).to_track_quat("-Z","Y").to_euler();c.dof.focus_distance=(Vector((0,-.4,1.4))-cam.location).length
S.render.engine="CYCLES";S.cycles.device="CPU";S.cycles.samples=SPP;S.cycles.use_denoising=True;S.cycles.denoiser="OPENIMAGEDENOISE";S.cycles.max_bounces=10;S.cycles.transmission_bounces=8;S.cycles.caustics_reflective=False;S.cycles.caustics_refractive=NOM in("sablier","glace","bulle","panier","barres");S.cycles.sample_clamp_indirect=4;S.render.use_persistent_data=True
S.render.resolution_x=LW;S.render.resolution_y=LW*16//9;S.view_settings.view_transform="AgX";S.view_settings.look="AgX - Medium High Contrast";S.view_settings.exposure=.35;S.render.image_settings.file_format="JPEG";S.render.image_settings.quality=94
for i in range(F0,F1):
    camera(i/(NF-1) if NF>1 else .5)
    if NOM=="navire":  # léger roulis : c'est la caméra qui bouge
        z=i/30;cam.rotation_euler.y+=.022*math.sin(z*1.5);cam.location.z+=.10*math.sin(z*1.15)
    S.render.filepath=OUT+("%03d.jpg"%i if NF>1 else ".jpg");bpy.ops.render.render(write_still=True)
