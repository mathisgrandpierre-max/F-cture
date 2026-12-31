"""documentaire-son.py script.json dossier : ajoute à son.wav les bruitages de l'épisode (« sons » du script, calés sur les mots) -> son-final.wav"""
import json,re,sys,unicodedata,wave
import numpy as np
SR=48000;d=json.load(open(sys.argv[1],encoding="utf8"));T=json.load(open(sys.argv[2]+"/temps.json"))
w=wave.open(sys.argv[2]+"/son.wav");y=np.frombuffer(w.readframes(w.getnframes()),"<i2").reshape(-1,2).T/32768.
plat=lambda t:re.sub("[^a-z0-9]","",unicodedata.normalize("NFD",t.lower()));R=np.random.default_rng(4);x=lambda s:np.arange(int(s*SR))/SR
def bande(z,a,b):
    F=np.fft.rfft(z);f=np.fft.rfftfreq(len(z),1/SR);return np.fft.irfft(F*(1/(1+(f/b)**4))*(1-1/(1+(f/a)**4)),len(z))
def cloche():
    o=np.zeros(int(3.2*SR))
    for k in range(5):
        t=x(1.8);s=sum(a*np.sin(2*np.pi*880*h*t)*np.exp(-t*e) for h,a,e in((1,1,2.6),(2.0,.6,3.5),(2.76,.5,5),(5.4,.25,9)));i=int(k*.3*SR);o[i:i+len(s)]+=s[:len(o)-i]
    return o*.055
def telephone():
    o=np.zeros(int(2.6*SR))
    for k in range(2):
        t=x(1.0);s=(np.sin(2*np.pi*1320*t)+.7*np.sin(2*np.pi*1660*t)+.3*np.sin(2*np.pi*3300*t))*(.5+.5*np.sign(np.sin(2*np.pi*22*t)))*np.minimum(1,(1-t)/.08)*np.minimum(1,t/.01);i=int(k*1.4*SR);o[i:i+len(s)]+=s[:len(o)-i]
    return bande(o,700,6000)*.04
def foule():t=x(3.4);return bande(R.standard_normal(len(t)),250,1500)*np.interp(t,[0,.5,2.4,3.4],[0,1,1,0])*(1+.35*np.sin(2*np.pi*3.1*t)*np.sin(2*np.pi*1.3*t))*.10
def chute():t=x(1.5);return (np.sin(2*np.pi*np.cumsum(520*np.exp(-t*1.7)+40)/SR)*.05+bande(R.standard_normal(len(t)),200,2500)*.07)*np.minimum(1,t/.8)
def impact():t=x(2.2);return np.sin(2*np.pi*(36*t+9*(1-np.exp(-t/.06))))*np.exp(-t/.5)*.42+bande(R.standard_normal(len(t)),80,1400)*np.exp(-t/.09)*.3
def tonnerre():t=x(2.6);return bande(R.standard_normal(len(t)),35,260)*np.interp(t,[0,.05,.5,2.6],[0,1,.55,0])*.55
def mot():
    o=np.zeros(int(1.5*SR))
    for f,k in((587.3,0),(880,.09)):t=x(1.2);s=(np.sin(2*np.pi*f*t)+.25*np.sin(4*np.pi*f*t))*np.exp(-t/.3)*np.minimum(1,t/.004);i=int(k*SR);o[i:i+len(s)]+=s
    return o*.055
def griffe():t=x(.5);return bande(R.standard_normal(len(t)),700,5200)*np.interp(t,[0,.12,.5],[0,1,0])*.26
def souffle():t=x(.75);z=R.standard_normal(len(t));e=np.interp(t,[0,.42,.75],[0,1,0])**1.6;return (bande(z,250,1400)*np.interp(t,[0,.42,.75],[1,.4,1])+bande(z,900,5200)*np.interp(t,[0,.42,.75],[.1,.9,.2]))*e*.26
def neon():t=x(1.1);return sum(a*np.sin(2*np.pi*f*t)*np.exp(-t/d) for f,a,d in((1174.7,1,.28),(1760,.6,.22),(2349.3,.35,.16)))*np.minimum(1,t/.006)*.034
def bulle():t=x(.16);return np.sin(2*np.pi*np.cumsum(380+900*t/.16)/SR)*np.exp(-t/.045)*np.minimum(1,t/.004)*.13
def clic():t=x(.05);return bande(R.standard_normal(len(t)),1500,7000)*np.exp(-t/.006)*.30
def monte():t=x(1.1);return bande(R.standard_normal(len(t)),500,6500)*(t/1.1)**2.6*.20
def tac():t=x(.12);return np.sin(2*np.pi*(150*t+3*(1-np.exp(-t/.01))))*np.exp(-t/.025)*.2
V=np.sqrt(np.convolve(np.mean(y,0)**2,np.ones(SR)/SR,"same").mean())
for s,S in zip(d["scenes"],T["scenes"]):
    for nom,p,m,dec in s.get("sons",[]):
        q=S["phrases"][p];t=next(a for w,a,b in q["mots"] if plat(m) in plat(w)) if m else q["t"]
        z=globals()[nom]();i=max(0,int((t+dec)*SR));n=min(len(z),y.shape[1]-i);y=y.copy();y[:,i:i+n]+=z[:n]
y=np.tanh(y*1.02)*.93/max(.93,np.abs(np.tanh(y*1.02)).max())
o=wave.open(sys.argv[2]+"/son-final.wav","wb");o.setnchannels(2);o.setsampwidth(2);o.setframerate(SR);o.writeframes((y.T*32767).astype("<i2").tobytes());o.close();print("son final",round(y.shape[1]/SR,1),"s")
