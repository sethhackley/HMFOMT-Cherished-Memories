from gotz4 import *
rom('s',347,go(1,150,548,2)); rom('t',347,go(1,160,500,2))
P=f'poke={B:x}:3e01'
run_('s',Y3,'za_',WALK+[day(3,1,5),H(10),P]+'a 300 shot 200 shot 200 shot left:6 5 a 80 shot a 80 a 80 shot a 60'.split())
run_('s',Y3,'zb_',WALK+[day(3,3,5),H(10),P]+'a 300 shot 250 shot'.split())
