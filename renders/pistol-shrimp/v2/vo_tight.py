import json, wave, numpy as np, sys
TH=float(sys.argv[1]); MN=float(sys.argv[2]); KEEP=float(sys.argv[3]); OUT=sys.argv[4]
D='/mnt/project-files/pistol-shrimp/vo/'
w=json.load(open(D+'pistol_vo_take2_words.json')); W=w['words'] if isinstance(w,dict) else w
f=wave.open(D+'pistol_vo_take2.wav'); sr=f.getframerate(); ch=f.getnchannels()
A=np.frombuffer(f.readframes(f.getnframes()),dtype=np.int16).reshape(-1,ch).astype(np.float32); m=A.mean(1)
hop=int(0.005*sr); nf=len(m)//hop; r=np.sqrt(np.mean(m[:nf*hop].reshape(nf,hop)**2,1)); ref=np.percentile(r[r>0],95)
q=r<TH*ref; cuts=[]; j=0
while j<nf:
  if q[j]:
    k=j
    while k<nf and q[k]: k+=1
    if (k-j)*0.005>MN: cuts.append((j*0.005+KEEP/2,k*0.005-KEEP/2))
    j=k
  else: j+=1
FADE=int(0.004*sr); segs=[]; t=0.0
for c0,c1 in cuts: segs.append((t,c0)); t=c1
segs.append((t,len(A)/sr)); out=[]
for s0,s1 in segs:
  x=A[int(s0*sr):int(s1*sr)].copy(); n=min(FADE,len(x)//2); rr=np.linspace(0,1,n)[:,None]; x[:n]*=rr; x[-n:]*=rr[::-1]; out.append(x)
y=np.concatenate(out)
def mapt(t):
  rem=0.0
  for c0,c1 in cuts:
    if t>=c1: rem+=c1-c0
    elif t>c0: return c0-rem
  return t-rem
NW=[dict(x, s=round(mapt(x['s']),3), e=round(mapt(x['e']),3)) for x in W]
o=wave.open(OUT+'.wav','wb'); o.setnchannels(ch); o.setsampwidth(2); o.setframerate(sr); o.writeframes(np.clip(y,-32768,32767).astype(np.int16).tobytes()); o.close()
json.dump({'words':NW} if isinstance(w,dict) else NW, open(OUT+'_words.json','w'))
print(OUT,'dur',round(len(y)/sr,2),'wpm',round(len(NW)/(len(y)/sr)*60,1),'cuts',len(cuts))
