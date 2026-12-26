"""Télécharge le relief (Terrain Tiles, AWS Open Data) pour carte.py. Régions précises en plus : ouest est sud nord ..."""
import math,os,sys,urllib.request
from concurrent.futures import ThreadPoolExecutor
D=os.environ.get("OUTILS","/tmp/outils-video")+"/carte/tuiles";os.makedirs(D,exist_ok=True)
def t(lon,lat,z):n=2**z;return int((lon+180)/360*n),int((1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n)
L=[(5,x,y) for x in range(32) for y in range(32)];A=list(map(float,sys.argv[1:])) or [1.5,8.5,50.3,54.8,125.5,134,-8.5,-1]
for w,e,s,n in zip(*[iter(A)]*4):
    a,b=t(w,n,8);c,d=t(e,s,8);L+=[(8,x,y) for x in range(a,c+1) for y in range(b,d+1)]
def un(q):
    f=D+"/%d_%d_%d.png"%q
    if os.path.exists(f):return 0
    b=urllib.request.urlopen("https://s3.amazonaws.com/elevation-tiles-prod/terrarium/%d/%d/%d.png"%q,timeout=30).read();open(f,"wb").write(b);return 1
n=sum(ThreadPoolExecutor(16).map(un,L));print("relief : %d tuiles, %d nouvelles"%(len(L),n))
if n and os.path.exists(D+"/../relief2.npz"):os.remove(D+"/../relief2.npz")
