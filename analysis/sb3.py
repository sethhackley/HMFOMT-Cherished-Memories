"""Special bachelors, test 3: married life. sb3.py WHO: where he is at 7, 12, 19 and 21 o'clock (house, bedroom, his work)."""
from sb1 import *
import glob
who=sys.argv[1] if len(sys.argv)>1 else 'Won'
MAR={'Won':dict(f389=2,f390=2),'Gourmet':dict(f400=2,f401=2),'Kappa':dict(f378=2,f379=2)}[who]
from visitors import day
DAY=int(sys.argv[2]) if len(sys.argv)>2 else 9
for x in glob.glob(R+f'analysis/shots/S3{who}{DAY}_*'): os.remove(x)
spots={'K':(29,256,185,1),'L':(29,120,110,1),'B':(29,400,-20,1),'W':(13,191,121,0),'I':(6,353,92,1)}
for tag,(l,x,y,f) in spots.items(): rom('w'+tag,{347:warp(l,x,y,f,'Proc0C8()\n')})
for h in (7,12,19,21):
    for tag in ('K','L','B')+(('W',) if who=='Won' else ('I',) if who=='Gourmet' else ()):
        play(R+f'build/tmp-w{tag}.gba',f'S3{who}{DAY}_{h:02}{tag}',LOAD+flags(**MAR)+[day(3,1,DAY),H(h)]+CLOCK+'300 shot'.split(),R+'analysis/sbgirl.sav')
sheet(f'S3{who}{DAY}_',f'sb3{who}{DAY}.png',6)
