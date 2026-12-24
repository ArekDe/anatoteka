"""Pobiera maski (bez obrazow CT) wszystkich badan: jeden zakres na badanie."""
import pickle, collections, os, sys, time
from concurrent.futures import ThreadPoolExecutor
from zdalny import *
L=pickle.load(open("spis.pkl","rb")); d=collections.defaultdict(list); kolejne=sorted(x[1] for x in L)
import bisect
for f,off,c,u,ty in L:
    if f.endswith(".nii.gz") and not f.endswith("/ct.nii.gz"): d[f.split("/")[0]].append((off,c,f))
t=time.time(); n=0
def jedno(i):
    p=f"maski/{i}.bin"
    if os.path.exists(p): return 0
    a=min(x[0] for x in d[i]); o,c,f=max(d[i]); j=bisect.bisect_right(kolejne,o); b=(kolejne[j] if j<len(kolejne) else o+c+400)-1
    b=min(b,o+c+4096); s=zakres(a,b); open(p+".tmp","wb").write(a.to_bytes(8,"little")+s); os.rename(p+".tmp",p); return len(s)
with ThreadPoolExecutor(8) as ex:
    for k,x in enumerate(ex.map(jedno,sorted(d))):
        n+=x
        if k%100==99: print(k+1,round(n/1e6),"MB",round(time.time()-t),"s",flush=True)
print("KONIEC",len(os.listdir("maski")),round(n/1e6),"MB",round(time.time()-t),"s")
