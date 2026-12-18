from fp1 import *
def fish(s,m,l,mark='46495348'): return [f'poke={FLD+4*(1011+i)+3:x}:{x:02x}' for i,x in enumerate(bytes.fromhex(mark)+bytes((s,m,l)))]
def pond(d): return [d[FLD+4*(1015+i)+3] for i in range(3)], bytes(d[FLD+4*(1011+i)+3] for i in range(4))
held=lambda d:d[F+0x54:F+0x58].hex()
W=at(2,196,330,3); PRE=lambda items:NONE+bag(items)+[day(1,1,5),H(10)]
if __name__=='__main__':
    tags=[]
    def t(tag,items,f,steps,loc=W,extra=[]):
        d=run(tag,SAV,loc,PRE(items)+extra,f+steps.split()); tags.append(tag); print('EGG',tag,'pond',pond(d),'held',held(d),'bag',d[F+0x60:F+0x74].hex(),'tools',d[F+0x5C:F+0x60].hex())
    THROW=f'{T} shot a 12 shot 60 shot '
    t('PA_',['00a00000']*2,[],THROW)
    t('PB_',['00a20000']*2,fish(1,2,3),THROW+THROW)
    t('PC_',['00a10000']*2,fish(40,30,30),f'{T} shot a 60 shot a 60 shot')
    t('PD_',[],fish(5,6,7),'a 60 shot down:4 20 a 60 shot')
    t('PE_',[],fish(5,0,7),'a 60 down:4 20 shot a 60 shot a 60 shot b 60 shot')
    t('PF_',[],fish(0,0,0),'a 60 shot')
    t('PG_',[],fish(0,0,0,'00000000'),'a 60 shot')
    for n,it in enumerate(('01310000','01590000','01280000','015a0000','00000000')): t(f'PH{n}_',[it]*2,fish(1,1,1),THROW)
    t('PI_',[],fish(1,1,1),'a 60 shot',at(2,204,378,1))
    film(tags,6)
