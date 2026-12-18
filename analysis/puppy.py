"""Barley's three visits (mod/puppies.py), from the door of the farmhouse. puppy.py STAGE GENDER"""
from tv444b import *
sys.path.insert(0,R+'mod'); import romance
ST,DY,CH=romance.PUPPY_FLAGS; D=G+0x1C70
SRC={'girl':A+'saves/kai_base.sav','boy':A+'saves/boy_Mary_wed.sav'}
AGE=f'poke={D+0x18:x}:5000'
OUT={'boy':'down:60 10 left:26 10 down:40 200 left:10 down:60 150'.split(),'girl':'down:60 10 right:26 10 down:100 10 left:26 10 down:40 200 left:10 down:60 150'.split()}
TO={'boy':'left:4','girl':'down:4'}
def film(tag,src,setup,steps,pre=[],y=(1,1,15),n=8,h=9):
    dd=run(tag,src,setup+'Proc083(4)\nProc080(4, 255)\n',[day(*y),H(h),f'poke={G+8:x}:00',AGE,TO['boy' if 'boy' in src else 'girl'],'10',*pre],OUT['boy' if 'boy' in src else 'girl']+steps)
    sheet(tag,'kai.png',n)
    print(tag,'dog',dd[D:D+0x30].hex(' ',4),'403',dd[G+0x219C]>>4&1,'bits',dd[D+0x2E]>>5,dd[D+0x2F]&63,dd[D+0x2F]>>6)
    return dd
if __name__=='__main__':
    stage,who=sys.argv[1:3] if len(sys.argv)>2 else ARGS
