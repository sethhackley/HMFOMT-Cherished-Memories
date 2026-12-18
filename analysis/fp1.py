# the pond before and after the fish: A with things in hand, the watering can and the rod
from st10 import *
SAV=A+'saves/kai_base.sav'; T='down=l 10 a 40'
items={'turnip':'00000000','small':'00a00000','stone':'01310000','herb':'00310000'}
if __name__=='__main__':
    tags=[]
    for j,(x,y,f) in enumerate(((196,330,3),(232,362,1))):
        for n,(name,it) in enumerate(items.items()):
            tag=f'FP{j}{n}_'; d=run(tag,SAV,at(2,x,y,f),NONE+bag([it]*2)+[day(1,1,5),H(10)],f'{T} shot a 12 shot 30 shot 60 shot'.split()); tags.append(tag)
            print('EGG',(x,y),name,'held after:',d[F+0x54:F+0x58].hex())
    film(tags[:4]+tags[4:6],4)
