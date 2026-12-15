import numpy as np, wave, sys
sr=44100; D=float(sys.argv[1]); n=int(sr*D)
L=np.zeros(n); R=np.zeros(n); rng=np.random.default_rng(9)
bpm=118; b=60/bpm; bar=4*b
def add(sig,at,g=1.0,pan=0.0):
    i=int(at*sr); j=min(n,i+len(sig))
    if j<=i or i<0: return
    s=sig[:j-i]*g; L[i:j]+=s*(1-pan); R[i:j]+=s*(1+pan)
def mtof(m): return 440*2**((m-69)/12)
def lp(x,k): return np.convolve(x,np.ones(k)/k,'same')
def saw(f,t):
    y=np.zeros_like(t)
    for h in range(1,8): y+=np.sin(2*np.pi*f*h*t)/h
    return y
kt=np.arange(int(0.32*sr))/sr
kick=np.sin(2*np.pi*(52*kt+80*(1-np.exp(-kt*40))/40))*np.exp(-kt*9)
hat=lp(rng.standard_normal(int(0.09*sr)),2); hat=(hat-lp(hat,6))*np.exp(-np.arange(len(hat))/sr*35)
clap=lp(rng.standard_normal(int(0.2*sr)),4)*np.exp(-np.arange(int(0.2*sr))/sr*20)
def stab(m,d=0.28):
    t=np.arange(int(d*sr))/sr; env=(1-np.exp(-t*300))*np.exp(-t*7)
    return lp(saw(mtof(m),t),5)*env*0.35+np.sin(2*np.pi*mtof(m)*t)*env*0.6
def pluck(m,d=0.35):
    t=np.arange(int(d*sr))/sr; env=(1-np.exp(-t*400))*np.exp(-t*9); f=mtof(m)
    return (np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*2*f*t)*np.exp(-t*15)+0.25*np.sin(2*np.pi*3*f*t)*np.exp(-t*25))*env
def bassn(m,d):
    t=np.arange(int(d*sr))/sr; env=(1-np.exp(-t*200))*np.exp(-t*3)
    return (np.sin(2*np.pi*mtof(m)*t)+0.25*lp(saw(mtof(m),t),8))*env
chords=[[57,60,64],[53,57,60],[48,52,55,60],[55,59,62]]; roots=[33,29,36,31]
hook=[(0,76),(0.75,74),(1.5,72),(2,74),(2.5,76),(3,79),(4,77),(4.75,76),(5.5,74),(6,72),(6.5,74),(7,72)]
nb=int(np.ceil(D/bar))
side=np.ones(n)
for k in range(int(D/b)+1):
    i=int(k*b*sr); m=int(0.22*sr); j=min(n,i+m)
    if i<n: side[i:j]=np.minimum(side[i:j],0.35+0.65*(np.arange(j-i)/m)**0.7)
pad=np.zeros(n); tt=np.arange(n)/sr
intro=2*bar
for k in range(nb):
    at=k*bar; ch=chords[k%4]
    i0=int(at*sr); i1=min(n,int((at+bar)*sr)); seg=tt[i0:i1]-at
    for m in ch:
        f=mtof(m+12); pad[i0:i1]+=(np.sin(2*np.pi*f*seg)+0.4*np.sin(2*np.pi*f*1.004*seg))*0.05
    full=at>=intro-0.01
    for q in range(4):
        add(kick,at+q*b,0.8 if full else 0.0)
        add(hat,at+q*b+b/2,0.20 if full else 0.08,pan=0.2)
        if full and q in (1,3): add(clap,at+q*b,0.28,pan=-0.1)
        add(bassn(roots[k%4],b*0.45),at+q*b+b/2,0.45 if full else 0.0)
    for off in (0.5,1.5,2.25,3.0,3.5):
        for i,m in enumerate(ch): add(stab(m+12),at+off*b,0.12 if full else 0.16,pan=(i-1)*0.3)
    if at>=intro and k%8 not in (6,7):
        ph=(k%2)*4
        for (bt,m) in hook:
            if ph<=bt<ph+4: add(pluck(m),at+(bt-ph)*b,0.22,pan=0.15)
L+=pad*side; R+=pad*side
def delay(x,dt,fb):
    d=int(dt*sr); y=x.copy()
    for k in range(1,5): y[d*k:]+=x[:-d*k]*(fb**k)*0.3
    return y
out=np.stack([delay(L,b*0.75,0.4),delay(R,b*0.5,0.4)],1)
fade=np.ones(n); fo=int(2.0*sr); fade[-fo:]=np.linspace(1,0,fo)**1.3; fi=int(0.08*sr); fade[:fi]=np.linspace(0,1,fi)
out*=fade[:,None]; out=out/np.max(np.abs(out))*0.95
w=wave.open(sys.argv[2],"wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
