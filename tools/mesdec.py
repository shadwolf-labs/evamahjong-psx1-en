"""Rough statement-by-statement decoder for a .MES region (numbers decoded 6 bits per byte).
  python -X utf8 -I tools/mesdec.py work/bind/VS2.MES START_HEX END_HEX
Linear: it can lose step on text runs; fine for the match scripts (no text)."""
import sys
d=open(sys.argv[1],'rb').read()
OPS={0x20:'+',0x21:'-',0x22:'*',0x23:'/',0x24:'%',0x28:'<',0x29:'>',0x2a:'==',0x2b:'!=',0x2c:'&&',0x2e:'&'}
def expr(p):
    out=[]
    while True:
        b=d[p]; p+=1
        if b==3: return ' '.join(out),p
        if 0x30<=b<=0x3f: out.append(str(b-0x30))
        elif 0x40<=b<=0x5a: out.append(chr(b))
        elif b==7: out.append(str(d[p]>>2)); p+=1
        elif b==8: out.append(str((d[p]>>2)<<6|d[p+1]>>2)); p+=2
        elif b==9: out.append(str((d[p]>>2)<<12|(d[p+1]>>2)<<6|d[p+2]>>2)); p+=3
        elif 0x20<=b<=0x2f:
            out.append(OPS.get(b,'op%02x'%b))
            if b in (0x2d,0x2f): out.append('#'+str(d[p])); p+=1
        else: return ' '.join(out)+' ?%02x'%b,p
def plist(p):
    items=[]
    for _ in range(20):
        b=d[p]
        if b==6:
            q=d.index(6,p+1); items.append(repr(d[p+1:q].decode('latin1'))); p=q+1
        elif b==1: items.append('{..}'); return items,p
        elif 7<=b<=9 or 0x20<=b<=0x5a:
            e,p=expr(p); items.append('['+e+']')
        else: return items,p
        if d[p]==2: p+=1
        else: return items,p
    return items,p
lo,hi=int(sys.argv[2],16),int(sys.argv[3],16)
p=lo
while p<hi:
    b=d[p]
    if b==4:
        s=d[p+1]
        if s==0x10:
            e,q=expr(p+3); print(hex(p),'WHILE',e,'{'); p=q+1; continue
        it,q=plist(p+2); print(hex(p),'CMD04.%02x'%s,it); p=q; continue
    if b==0x0c:
        v=chr(d[p+1]); e,q=expr(p+2); print(hex(p),v,'=',e); p=q; continue
    if b==0x0f:
        e,q=expr(p+1); print(hex(p),'IF',e,'{'); p=q+1; continue
    if b==0: print(hex(p),'}'); p+=1; continue
    if b==2: print(hex(p),'ELSE'); p+=1; continue
    if b==1: print(hex(p),'{'); p+=1; continue
    if 0x10<=b<=0x1f:
        it,q=plist(p+1); print(hex(p),'CMD%02x'%b,it); p=q; continue
    if b in (0x0d,0x0e):
        v=chr(d[p+1]); e,q=expr(p+2); items=[e]
        while d[q]==2: e,q=expr(q+1); items.append(e)
        print(hex(p),'SET%02x'%b,v,items); p=q; continue
    if b==0x0b or b==0x0a:
        print(hex(p),'stmt%02x'%b,d[p:p+12].hex(' ')); p+=1; continue
    print(hex(p),'byte %02x'%b); p+=1
