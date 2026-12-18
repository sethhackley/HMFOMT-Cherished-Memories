from hus3 import *
for n in [*REC,'boy']: play(R+'build/fomt-plus.gba',f'S{n}_',LOAD+(married(n) if n!='boy' else [])+'start 60 right 15 right 15 right 15 right 15 a 90 shot'.split(),FY)
for x in __import__('glob').glob(R+'analysis/shots/SRick_[1-9]*'): os.remove(x)
