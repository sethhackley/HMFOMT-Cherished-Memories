from st8 import *
import family
S_='if Func03E(1) == 3\n{\n'+at(2,792,196,0)+'}\nelse\n{\n'+family.SLEEP+'}\n'
tags=[]
for h in (10,14,17):
    for c in (0,1):
        t=f'W{h}{c}_'; tags.append(t)
        run(t,BOY,S_,['left:8','20',day(1,2,30),H(20)],['300']+'a 150 '.split()*12+['600']+(clear if c else [])+[H(h),'a','200','shot',f'mem=5000000:{A}p',f'mem=6000000:{A}v'])
        p=struct.unpack('<256H',open(A+'p','rb').read()[:512]); v=open(A+'v','rb').read()
        print('EGG',t,'row1',[hex(x) for x in p[16:32]],'tiles',v[32*0x2d1:32*0x2d1+8].hex())
film(tags,3)
