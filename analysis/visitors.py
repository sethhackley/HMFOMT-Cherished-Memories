import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from probe import *
DATE=0x4E0C+0x10
def day(year,season,d): return f'poke={DATE:x}:{year:02x}{season|(d-1)<<2:02x}'
warp=lambda x,y,f: f'Proc034(2, 1)\nProc016(23, {x}, {y})\nSetEntityPosition(0, {x}, {y}, {f})\nProc035(2, 1)\n'
# where is each visitor, by date: ask with a map change through the house door left out (farmhouse clock)
if __name__=='__main__':
    run_=lambda n,s,t,st: print(t, str(subprocess.run([sys.executable,R+'tools/emu.py',R+'build/tmp-'+n+'.gba',s,R+'analysis/shots/'+t]+st,capture_output=True,text=True,timeout=100).returncode))
    rom('y1',322,'const M = "\\xFF& \\x05"\nTalkOpen()\nProc039(1, Func03E(0))\nTalkMessage(M)\nProc039(1, Func03E(5))\nTalkMessage(M)\nTalkClose()\n')
    run_('y1',ORIG,'y1_',load+['dumpram='+R+'analysis/y1.bin']+'a 100 shot a 60 shot'.split())
    print('year1 date bytes',open(R+'analysis/y1.bin','rb').read()[DATE:DATE+2].hex())
    rom('van',347,warp(320,248,3)); rom('ruby',347,warp(160,190,1))
    run_('van',Y3,'vw_',WALK+'a 300 shot'.split())
    run_('ruby',Y3,'rt_',WALK+[day(3,1,1)]+'a 300 shot'.split())
