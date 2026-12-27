"""Trois jingles originaux de la Calculette BA, entierement synthetises (aucun echantillon).
Retenu par Habib : C (web/sound/jingle.m4a). A et B sont gardes comme variantes.
Reperes de l'image : barres 0,34 a 0,67 s ; 9 cadres de 0,92 a 1,70 s (pas de 0,098 s) ; bascule 1,72 a 2,5 s ; logo a 2,5 s.
Usage : python3 jingles.py dossier_de_sortie ; puis ramener a -15,5 LUFS et encoder en AAC 128 kb/s (ffmpeg)."""
import numpy as np, sys, wave
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000; D=4.75; N=int(SR*D); T=np.arange(N)/SR; rng=np.random.default_rng(2026)
BARRES=[.34+.11*k for k in range(4)]; CADRES=[.92+.098*k for k in range(9)]; LOGO=2.5
f=lambda m:440*2**((m-69)/12)
def pose(bus,x,t,g=1,pan=0):
    i=int(t*SR); x=x[:N-i]; a=(pan+1)*np.pi/4
    bus[0,i:i+len(x)]+=x*g*np.cos(a)*1.414; bus[1,i:i+len(x)]+=x*g*np.sin(a)*1.414
def env(n,a,d): t=np.arange(n)/SR; return np.minimum(t/a,1)*np.exp(-np.maximum(t-a,0)/d)*np.minimum((n/SR-t)/(.3*n/SR),1)**1.5   # fin toujours a zero : pas de clic
def filt(x,k,fc,o=2): return sosfilt(butter(o,fc,k,fs=SR,output='sos'),x)
def verre(m,d=.5,idx=2.2,r=3.5,dur=2.2):            # FM : timbre de verre / metal precis
    n=int(dur*SR); t=np.arange(n)/SR; w=2*np.pi*f(m)
    return np.sin(w*t+idx*np.exp(-t/(d*.35))*np.sin(w*r*t))*env(n,.002,d)
def corde(m,d=.35,fc=3200,dur=1.2):                 # dent de scie filtree, attaque nette
    n=int(dur*SR); t=np.arange(n)/SR; x=np.zeros(n); e=np.exp(-t/(d*.6))
    for h in range(1,28):
        fh=f(m)*h
        if fh>15000: break
        x+=np.sin(2*np.pi*fh*t+h)/h/np.sqrt(1+(fh/(250+fc*e))**4)
    return x*env(n,.003,d)*.6
def nappe(ms,dur,a,r,fc=1800):
    n=int(dur*SR); t=np.arange(n)/SR; o=np.zeros((2,n))
    for m in ms:
        for c,det in enumerate((-.06,.06,-.03,.04)):
            ph=rng.uniform(0,6.28); x=np.zeros(n)
            for h in range(1,12): x+=np.sin(2*np.pi*f(m+det)*h*t+ph*h)/h
            o[c%2]+=x
    e=np.minimum(t/a,1)**1.5*np.minimum((dur-t)/r,1).clip(0)**1.5
    return np.stack([filt(o[c],'low',fc) for c in (0,1)])*e/len(ms)*.3
def clic(fc=5200,d=.012):
    n=int(.12*SR); t=np.arange(n)/SR
    return filt(rng.normal(size=n),'high',fc*.6)*np.exp(-t/d)*.5+np.sin(2*np.pi*fc*.5*t)*np.exp(-t/(d*1.6))*.5
def souffle(t0,t1,f0,f1,g=1):                       # montee de bruit filtre, coupee net
    n=int((t1-t0)*SR); x=rng.normal(size=(2,n)); u=np.linspace(0,1,n); o=np.zeros((2,n)); fc=f0*(f1/f0)**u
    for c in (0,1):
        lo=bp=0.
        F=2*np.sin(np.pi*np.minimum(fc,7500)/SR); xx=x[c]
        for i in range(n):
            lo+=F[i]*bp; hi=xx[i]-lo-.45*bp; bp+=F[i]*hi; o[c,i]=bp
    return o*u**2.4*np.minimum((1-u)/.03,1)*g*.35
def impact(fa=150,fb=44,d=.5,sat=2.2):              # grave descendant, sature pour rester audible sur telephone
    n=int(1.8*SR); t=np.arange(n)/SR; ph=2*np.pi*np.cumsum(fb+(fa-fb)*np.exp(-t/.045))/SR
    return np.tanh(np.sin(ph)*sat)*env(n,.002,d)*.8
def st(bus,x,t,g=1): i=int(t*SR); x=x[:,:N-i]; bus[:,i:i+x.shape[1]]+=x*g
def reverb(b,rt,mix,fc=6500):
    n=int(rt*1.3*SR); t=np.arange(n)/SR; ir=rng.normal(size=(2,n))*np.exp(-6.9*t/rt)*np.minimum(t/.012,1)
    ir=np.stack([filt(filt(ir[c],'low',fc),'high',220) for c in (0,1)]); ir/=np.sqrt((ir**2).sum(1,keepdims=True))
    return b+mix*np.stack([fftconvolve(b[c],ir[c])[:N] for c in (0,1)])
def echo(b,dt,fb,g):
    o=b.copy(); k=int(dt*SR)
    for r in range(1,6): x=np.zeros_like(b); x[:,k*r:]=b[::(-1 if r%2 else 1),:-k*r]; o+=x*g*fb**(r-1)
    return o
PAN=[-.5,.5,-.35,.35]
def A():   # « Structure » : verre et graves, re majeur ouvert, signature la-re-mi-la
    s=np.zeros((2,N)); m=np.zeros((2,N))
    st(m,nappe([38,50,57],2.45,1.6,.05,700),.05,.5)
    for t,n,p in zip(BARRES,(62,69,74,76),PAN): pose(m,verre(n,.45),t,.34,p)
    for k,t in enumerate(CADRES):
        pose(m,verre((74,76,81,78,81,83,85,86,88)[k],.13,1.6),t,.13+.012*k,(-1)**k*.55); pose(s,clic(4200+260*k),t,.16,(-1)**k*.3)
    st(s,souffle(1.6,2.49,260,6500),1.6,.8)
    pose(s,impact(),LOGO,.62)
    st(m,nappe([50,57,62,66,69,76],2.2,.02,1.9,2600),LOGO,.8)
    for i,(n,g) in enumerate(((69,.3),(74,.34),(76,.3),(81,.42))): pose(m,verre(n,1.1,2.0),LOGO+i*.12,g,(-.4,.3,-.2,.1)[i])
    return reverb(echo(m,.18,.45,.22),2.2,.2)+reverb(s,1.2,.1)
def B():   # « Pulsation » : electronique, sequence en doubles croches, si mineur vers re majeur
    s=np.zeros((2,N)); m=np.zeros((2,N)); pas=.098
    for k in range(17):
        t=.92-6*pas+k*pas
        if t>2.42: break
        n=(47,59,54,62,47,66,59,69,49,61,57,64,50,62,57,66,69)[k]; pose(m,corde(n+12,.16,700+260*k),t,.2+.012*k,(-1)**k*.35)
        if k%2: pose(s,clic(7000,.008),t,.1,.3)
    for t in (.92-4*pas,.92,.92+4*pas,.92+8*pas): pose(s,impact(170,48,.13,2.6),t,.5)
    for k,t in enumerate(CADRES): pose(s,clic(3600,.014),t,.13,(-1)**k*.5)
    st(s,souffle(1.68,2.49,400,7400),1.68,.85)
    pose(s,impact(190,37*1.0,.55,2.8),LOGO,.66)
    n=nappe([50,57,62,66,69,73],2.2,.01,1.9,3600); u=np.arange(n.shape[1])/SR; n*=1-.55*np.exp(-u/.09); st(m,n,LOGO,1.)
    for i,q in enumerate((78,81,85)): pose(m,corde(q,.5,5200),LOGO+i*2*pas*.75,.3,(-.3,.3,0)[i]); pose(m,verre(q,.8,1.2),LOGO+i*2*pas*.75,.2,(.3,-.3,0)[i])
    return reverb(echo(m,pas*3,.42,.25),1.6,.17)+reverb(s,.8,.08)
def C():   # « Precision » : tres sobre, quatre notes, presque du silence, grave doux
    s=np.zeros((2,N)); m=np.zeros((2,N))
    for t,p,q in zip(BARRES,PAN,(64,71,76,78)): pose(m,verre(q,.28,.9,2),t,.22,p)
    for k,t in enumerate(CADRES): pose(s,clic(2600+180*k,.007),t,.2+.015*k,(-1)**k*.4)
    st(s,souffle(1.75,2.49,300,3000),1.75,.45)
    pose(s,impact(95,41,.6,1.5),LOGO,.55)
    st(m,nappe([52,59,64,68,71],2.2,.12,1.9,1500),LOGO,.6)
    for i,q in enumerate((71,76,80,83)): pose(m,verre(q,1.2,.8,2),LOGO+i*.16,.34,(-.35,.35,-.15,.15)[i])
    return reverb(m,2.6,.24)+reverb(s,1.4,.12)
def maitre(x):
    x=np.stack([filt(c,'high',32) for c in x]); x*=1/np.abs(x).max(); x=np.tanh(x*.9)/np.tanh(.9)
    x*=np.minimum(1,(D-T)/.45)**1.5; return x*.84/np.abs(x).max()
for nom,j in (('A_structure',A),('B_pulsation',B),('C_precision',C)):
    x=maitre(j()); w=wave.open(f'{sys.argv[1]}/{nom}.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((x.T*32767).astype('<i2').tobytes()); w.close()
