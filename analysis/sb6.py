"""Special bachelors, test 6: talking to him at home, married (sb6.py WHO): the kitchen at 10:00, A a few times, then a gift (a cucumber for the Kappa)."""
from sb1 import *
from visitors import day
import glob
who=sys.argv[1] if len(sys.argv)>1 else 'Kappa'
MAR={'Won':dict(f389=2,f390=2),'Gourmet':dict(f400=2,f401=2),'Kappa':dict(f378=2,f379=2)}[who]
KS={'Won':0,'Gourmet':1,'Kappa':2}[who]
for x in glob.glob(R+f'analysis/shots/S6{who}_*'): os.remove(x)
r=rom('s6',{347:'Proc0C8()\n'+warp(29,120,110,1,'')})
play(r,f'S6{who}_',LOAD+flags(**MAR)+love(KS,60000)+[f'poke={STORE(special.RECORD_AT+special.RECORD*KS+4):x}:01',day(3,1,9),H(10)]+CLOCK+['300','shot']+'a 80 shot a 80 shot a 80 shot a 80 shot'.split()*3,R+'analysis/sbgirl.sav')
sheet(f'S6{who}_',f'sb6{who}.png',7)
