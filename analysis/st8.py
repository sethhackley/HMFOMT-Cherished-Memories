from st6 import *
clear=[f'poke={FLD+4*i:x}:000000' for r in range(25) for i in range(43*r,43*r+43)]
def obj(i,t,hp=1,age=0): v=t<<2|8<<8|age<<12|hp<<17; return f'poke={FLD+4*i:x}:{v.to_bytes(3,"little").hex()}'
big=lambda i,t,hp: [obj(i,t,hp),obj(i+1,t+1,hp),obj(i+43,t+2,hp),obj(i+44,t+3,hp)]
if __name__=='__main__':
    a=open(A+'z0','rb').read(); S_={}
    for i in range(43*25): p=P(a,i); S_.setdefault((p['t'],p['hp'],p['age']),[]).append(i)
    print('EGG types',{k:len(v) for k,v in S_.items()})
    tool=[f'poke={F+0x5C:x}:1d01']
    for tag,o,keys in (('SH0_',[obj(198,0x16,1,31)],'b 90 shot'),('SH1_',[obj(198,0x16)],'b 90 shot'),('SH2_',big(198,0x1F,3),'b:150 120 shot '*3),('SH3_',big(198,0x23,6),'b:150 120 shot '*5),('SH4_',[obj(198,0x16,1,31)],'a 90 shot'),('SH5_',big(155,0x1F,3),'b:150 120 shot '*3)):
        d=run(tag,SRC,at(2,700,230,0),NONE+bag([])+[day(1,1,5),H(8)]+clear+tool+o,stones(10)+['shot']+keys.split()); print('EGG',tag,count(d),{i:P(d,i) for i in (155,156,198,199,241,242) if d[FLD+4*i]},'held',d[F+0x54:F+0x5e].hex())
    film(('SH0_','SH1_','SH2_','SH3_','SH5_'),9)
