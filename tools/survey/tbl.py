import sys,struct,collections
d=open(sys.argv[1],'rb').read(); n=len(d)//19; c=collections.Counter(); s=collections.Counter(); ents=[]
for i in range(n):
    e=d[i*19:i*19+19]; name=e[:8].decode('latin1').strip()+'.'+e[8:11].decode('latin1').strip(); off,sz=struct.unpack('>II',e[11:19]); ents.append((name,off,sz))
    ext=name.split('.')[-1]; c[ext]+=1; s[ext]+=sz
print(n,'entries, rem',len(d)%19)
for k in sorted(c): print('%-5s %5d files %11d bytes'%(k,c[k],s[k]))
if len(sys.argv)>2:
    for e in ents:
        if e[0].endswith(sys.argv[2]): print(e)
