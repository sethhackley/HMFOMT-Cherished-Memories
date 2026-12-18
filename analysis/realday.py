"""A real day, the clock running outside from 6:00: where Kai is. Then the clinic scene's jump to 5 PM."""
from where_kai import *
OUT='down:60 10 left:26 10 down:40 200 left:10 down:60 250'.split()
trace('R1_',sav('Kai','wed'),L+[day(1,2,15),f'poke={P+REC["Kai"]+20:x}:0000']+OUT+['W']+(['1000','b','1000','b','1000','b','W']*19)+['shot']); sheet('R1_','kai.png',6)
rom('r2',{i:SLEEP for i in t}); Z=R+'build/tmp-r2.gba'
trace('R2_',sav('Kai','wed'),L+[day(1,2,15),H(20),f'poke={P+REC["Kai"]+20:x}:ffff','a','700']+'b 150'.split()*26+['W','shot']+OUT+['W']+['1000','b','1000','b','W']*8+['shot'],Z); os.remove(Z)
