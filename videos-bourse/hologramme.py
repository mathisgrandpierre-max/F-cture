"""hologramme.py objet objets/objet.points.json [n] : objet 3D de studio.py -> points et arêtes, dessinés en hologramme par histoire.mjs"""
import sys,os,json,random
ST=os.path.join(os.path.dirname(os.path.abspath(__file__)),'studio.py');nom,out=sys.argv[1:3];N=int(sys.argv[3]) if len(sys.argv)>3 else 6000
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
for l,a,b,n,c in R.choices(AR,[x[0] for x in AR],k=int(N*1.6)):
    p=a+(b-a)*R.random();P.append([round(x,3) for x in(*p,*n)]+[c+3])
R.shuffle(P);print('aretes',len(AR),sum(x[0] for x in AR))
json.dump(P,open(out,'w'),separators=(',',':'));print(nom,len(T),'triangles',len(P),'points')
