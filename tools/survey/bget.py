import sys,struct
disc,tbl,want,outdir=sys.argv[1:5]
d=open(tbl,'rb').read(); n=len(d)//19
# find BIND.DAT lba from listing arg
lba=int(sys.argv[5]); f=open(disc,'rb')
def read(off,sz):
    out=b''; s=off//2048; o=off%2048
    need=(o+sz+2047)//2048
    for i in range(need):
        f.seek((lba+s+i)*2352); out+=f.read(2352)[24:2072]
    return out[o:o+sz]
import fnmatch,os
for i in range(n):
    e=d[i*19:i*19+19]; name=e[:8].decode('latin1').strip()+'.'+e[8:11].decode('latin1').strip(); off,sz=struct.unpack('>II',e[11:19])
    if fnmatch.fnmatch(name,want): open(os.path.join(outdir,name),'wb').write(read(off,sz))
