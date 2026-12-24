import numpy as np, json, subprocess, wave
from scipy.signal import butter,sosfilt,sosfiltfilt
sr=48000
w=wave.open('vo.wav'); v=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768
# nama, mulai, selesai, jeda sesudah
P=[('nama',0,1.84,.10),('tarung',2.0,3.83,.20),('jakarta',4.08,5.13,.16),('petunjuk',5.49,6.05,.22),('ayam',6.49,7.0,.50),
('abad4',7.90,8.98,.08),('kapal',9.09,11.21,.18),('eropa',11.55,12.68,.10),('bantam',12.82,13.63,.34),('kecil',14.23,15.25,.12),('kebagian',15.68,16.72,.20),
('abad19',17.28,18.47,.08),('naik',18.6,19.93,.18),('kelas',20.30,21.31,.42),('asli',22.04,22.80,.34),('banten',23.24,23.87,.40),('runtuh',24.24,26.06,.24),('namanya',26.57,27.18,.26),('masih',27.80,28.60,.16)]
TEMPO=1.14
segs=[];t=.05;M={}
for n,a,b,g in P:
    s=v[int(a*sr):int(b*sr)].copy(); f=int(.008*sr); s[:f]*=np.linspace(0,1,f); s[-f:]*=np.linspace(1,0,f)
    segs.append((t,s)); M[n]=[t/TEMPO,(t+len(s)/sr)/TEMPO]; t+=len(s)/sr+g
raw=np.zeros(int(t*sr)+10)
for a,s in segs: i=int(a*sr); raw[i:i+len(s)]+=s
def wr(n,x,ch=1):
    q=wave.open(n,'wb'); q.setnchannels(ch); q.setsampwidth(2); q.setframerate(sr); q.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes()); q.close()
wr('vo_t.wav',raw); subprocess.run(f'ffmpeg -v error -y -i vo_t.wav -af "atempo={TEMPO},highpass=f=75,acompressor=threshold=-20dB:ratio=3:attack=5:release=90:makeup=3,equalizer=f=3200:t=q:w=1:g=2.5" vo_f.wav',shell=True)
w=wave.open('vo_f.wav'); vo=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768
D=round(t/TEMPO*30)/30; N=int(D*sr); rng=np.random.default_rng(3); T=np.arange(N)/sr
mus=np.zeros((N,2)); fx=np.zeros((N,2))
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=sr,output='sos'),x); lp=lambda x,a:sosfilt(butter(2,a,fs=sr,output='sos'),x)
def add(B,t0,s,g=1,pan=0):
    i=int(t0*sr); 
    ix=(np.arange(len(s))+i)%N; B[ix,0]+=s*g*min(1,1-pan); B[ix,1]+=s*g*min(1,1+pan)
tt=lambda d:np.arange(int(d*sr))/sr
def drum(f=52,d=.9): x=tt(d); return np.sin(2*np.pi*(f*x+38*(1-np.exp(-x*22))/22))*np.exp(-x*5.2)+.25*lp(rng.normal(size=len(x)),900)*np.exp(-x*30)
def hit(): x=tt(2.4); return np.sin(2*np.pi*(38*x+3.2*(1-np.exp(-x*14))))*np.exp(-x*2)+.7*lp(rng.normal(size=len(x)),1300)*np.exp(-x*8)
def whoosh(d=.6): x=tt(d); n=rng.normal(size=len(x)); e=np.sin(np.pi*x/d)**2; return bp(n,300,2600)*e
def riser(d): x=tt(d); return (bp(rng.normal(size=len(x)),700,6000)*.5+.18*np.sin(2*np.pi*(120*x+190*x**2/d)))*(x/d)**2.4
def bell(): x=tt(2.6); return sum(a*np.sin(2*np.pi*f*x)*np.exp(-x*k) for f,a,k in((880,.5,2.2),(1423,.35,3),(2210,.3,4),(3105,.2,6),(4720,.12,9)))*(1+.0*x)
def crow():
    d=1.25; x=tt(d); f=np.interp(x,[0,.10,.18,.24,.34,.42,.55,.9,1.1,1.25],[420,640,620,520,760,700,980,930,760,480]); a=np.interp(x,[0,.02,.15,.2,.24,.36,.41,.46,.6,1.0,1.25],[0,.9,.8,.15,.9,.8,.2,.95,1,.8,0]); ph=2*np.pi*np.cumsum(f*(1+.012*np.sin(2*np.pi*31*x)))/sr
    s=sum(np.sin(ph*k)/k**.7 for k in range(1,9)); s=s+.25*rng.normal(size=len(x)); return (bp(s,900,2600)*1.3+bp(s,2800,4200)*.8)*a*.35
def crowd(d): x=tt(d); n=bp(rng.normal(size=len(x)),350,1700); m=1+.35*np.sin(2*np.pi*3.1*x)+.25*np.sin(2*np.pi*5.3*x+1); return n*m
beat=D/round(D/(60/112))
# musik: gendang perang + dengung D minor + ostinato
for k in range(round(D/beat)):
    b=k*beat; sec=M['asli'][0]<b<M['namanya'][0]
    if not sec:
        add(mus,b,drum(54),.5 if k%4 else .8)
        if k%2: add(mus,b+beat/2,drum(78,.4),.28,.35)
        if k%4==3: add(mus,b+beat*.75,drum(98,.3),.25,-.35)
x=T; dr=sum(np.sin(2*np.pi*f*x+p)+.4*np.sin(4*np.pi*f*x+p) for f,p in((round(73.4*D)/D,0),(round(110*D)/D,.6),(round(146.8*D)/D,1.4),(round(73.9*D)/D,2)))*.05
mus+=dr[:,None]*(.7+.3*np.sin(2*np.pi*x*4/D))[:,None]
sc=[293.7,349.2,440,349.2,293.7,440,466.2,440]
for k in range(round(D/(beat/2))):
    b=k*beat/2
    if M['abad4'][0]<b<M['kelas'][1]+.3:
        q=tt(.32); f=sc[k%8]; add(mus,b,(np.sin(2*np.pi*f*q)+.5*np.sin(2*np.pi*2.76*f*q)*np.exp(-q*9))*np.exp(-q*11),.09,.5*(-1)**k)
m=lambda n,e=0:M[n][e]
add(fx,0,hit(),.7); add(fx,0,crowd(m('tarung',1)+.3)*np.linspace(1,.7,int((m('tarung',1)+.3)*sr)),.35)
pk=m('tarung',1)-.25; add(fx,pk-.35,whoosh(.4),.5); add(fx,pk,hit(),.9)
add(fx,m('jakarta')-.12,whoosh(.4),.4); add(fx,m('jakarta',1)-.12,drum(70,.5),.7)
add(fx,m('ayam')-.75,riser(.75),.6); add(fx,m('ayam')-.03,hit(),1.0); add(fx,m('ayam',1)-.02,crow(),.55)
for k in range(3): add(fx,m('kapal')+.15+k*.7,hit()[:int(1.2*sr)],.32,(-.5,.5,-.2)[k]); add(fx,m('kapal')-.1+k*.7,whoosh(.9),.25,(.5,-.5,0)[k])
add(fx,m('bantam')-.6,riser(.6),.4); add(fx,m('bantam')-.02,hit(),.9)
add(fx,m('abad19')-.1,whoosh(.7),.4)
for k in range(4): add(fx,m('naik')+.1+k*.16,drum(90,.35),.6,(-.6,.6,-.3,.3)[k])
add(fx,m('kelas')-.8,riser(.8),.5); add(fx,m('kelas')-.02,bell(),.35); add(fx,m('kelas')+.16,bell(),.3); add(fx,m('kelas')-.02,hit(),.8); add(fx,m('kelas')-.1,crowd(1.9)*np.linspace(1,0,int(1.9*sr)),.7)
add(fx,m('banten')-.02,hit(),.8); add(fx,m('banten')-.5,riser(.5),.3)
r=tt(1.9); add(fx,m('runtuh')+.2,lp(rng.normal(size=len(r)),420)*np.sin(np.pi*r/1.9)**1.2,1.1)
add(fx,m('masih')-.5,riser(.5),.45); add(fx,m('masih')-.02,hit(),.7); g=D-m('masih'); add(fx,m('masih'),crowd(g)*np.linspace(.2,1,int(g*sr)),.35)
sc=m('banten',1)-.22+.95
k=tt(.05); add(fx,sc,rng.normal(size=len(k))*np.exp(-k*160),.8)
k=tt(.9); add(fx,sc+.05,sum(np.sin(2*np.pi*f*k)*np.exp(-k*5) for f in(1318,1976,2637)),.16)
add(fx,sc-.95,whoosh(.4),.4)
V=np.zeros(N); n=min(N,len(vo)); V[:n]=vo[:n]; e=np.sqrt(sosfiltfilt(butter(1,6,fs=sr,output='sos'),V**2).clip(0)); duck=1-.55*np.clip(e/.09,0,1)
Y=V[:,None]*1.15+(mus*.42+fx*.36)*duck[:,None]; Y=np.tanh(Y*1.1)/1.1; Y/=max(1,abs(Y).max()/.95); wr('mix_raw.wav',Y,2)
subprocess.run('G=$(ffmpeg -hide_banner -i mix_raw.wav -af ebur128 -f null - 2>&1 | grep -E "^ +I:" | tail -1 | grep -oE -- "-[0-9.]+"); ffmpeg -v error -y -i mix_raw.wav -af "volume=$(python3 -c "print(-14.2-($G))")dB,alimiter=limit=0.84:level=false" -ar 48000 mix.wav; echo LUFS $G',shell=True)
json.dump({'D':D,'M':M},open('film/a/marks.json','w')); print(D,{k:[round(a,2) for a in x] for k,x in M.items()})
