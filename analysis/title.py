"""Films the title screen: title.py ROM FIRST STEP COUNT"""
import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from newgame import *
import glob,os; A=R+'analysis/'
rom,first,step,n=sys.argv[1],int(sys.argv[2]),sys.argv[3],int(sys.argv[4]); cols=sys.argv[5] if len(sys.argv)>5 else '8'
for q in glob.glob(A+'shots/TI*'): os.remove(q)
play(rom,'TI_',[str(first)]+['shot',step]*n)
os.system(f'cd {R}; distrobox enter fomt-dev -- python3 analysis/grid.py TI_ kai.png {cols} 240 160')
