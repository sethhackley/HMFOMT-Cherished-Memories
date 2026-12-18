"""sched.py ROM HEADER [first]: a person's routines, with the place of every step."""
import struct,sys
def show(f,h,first=0):
    b=open(f,'rb').read(); u=lambda o:struct.unpack_from('<I',b,o)[0]; l=u(h+8)-0x8000000
    for i in range(first,u(h+4)):
        p=u(l+4*i)
        if not p: continue
        p-=0x8000000; e=u(p+4)-0x8000000; r=[]
        for k in range(u(p)):
            t,q=struct.unpack_from('<II',b,e+8*k); q-=0x8000000; pts,n,x,y,w=struct.unpack_from('<IHhhH',b,q); r.append(f'{t//60+6}:{t%60:02} p{w&0x3ff}({x},{y})'+(f'x{n}' if pts else ''))
        print(i,' | '.join(r))
if __name__=='__main__': show(sys.argv[1],int(sys.argv[2],16),int((sys.argv+['0'])[3]))
