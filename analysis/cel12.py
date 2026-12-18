from cel11 import *
crop=lambda v: v>>2&31<0x15 and v>>8&15 in range(1,8)
key=lambda v: (v>>2&31,v>>8&15,v>>12&31) if (v>>2&31)<0x15 and 1<=(v>>8&15)<=7 else None
N='a 150 600'.split()
pat=[store(i,(i*7+3)&255) for i in range(1075)]
before=run('CL_',SRC,warp(1),pre,['10'])
a=run('CL_',SRC,SLEEP,pre,N); b=run('CL_',SRC,SLEEP,EMPTY+crops+st+pre,N)
A_,B2,C0=real(a),real(b),real(before)
print('crops before',sum(key(v) is not None for v in C0),'after',sum(key(v) is not None for v in A_),'crop differences',[(i,hex(C0[i]),hex(A_[i]),hex(B2[i])) for i in range(1075) if key(A_[i])!=key(B2[i])][:8])
for w in (0,3,4):   # tomorrow's weather: sun, storm, snow
    d=run('CL_',SRC,SLEEP,pat+pre+[f'poke={G+4:x}:{w:02x}',f'poke={G+8:x}:{w:02x}',f'poke={G+12:x}:{w:02x}'],N)
    print('weather',w,d[G+4:G+16].hex(' ',4),'byte 3 changed',sum(d[FLD+4*i+3]!=(i*7+3)&255 for i in range(1075)))
