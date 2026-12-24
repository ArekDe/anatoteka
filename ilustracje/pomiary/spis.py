import zipfile, io, pickle, time
from zdalny import *
t=time.time(); f=Plik(23581218285); z=zipfile.ZipFile(io.BufferedReader(f,1<<20))
L=z.infolist(); print(len(L), "wpisow", round(time.time()-t),"s")
pickle.dump([(i.filename,i.header_offset,i.compress_size,i.file_size,i.compress_type) for i in L],open("spis.pkl","wb"))
m=[i for i in L if "meta" in i.filename]; print(m)
open("meta.csv","wb").write(z.read(m[0]))
print(open("meta.csv").read()[:600]); print([i.filename for i in L[:5]], sorted({i.filename.split("/")[-1] for i in L if i.filename.startswith(L[3].filename.split("/")[0]+"/")})[:130])
