"""Title screen: the whistle; skipped at three moments; with a save; after a whole round; then into the game."""
import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from newgame import *
import glob,os,shutil
A=R+'analysis/'; rom=R+'build/fomt-plus.gba'; J='/home/Seth/.claude/jobs/5486d2fe/tmp/t.sav'
for q in glob.glob(A+'shots/TC*'): os.remove(q)
shutil.copy(A+'saves/girl_test.sav',J)
play(rom,'TCa_','548 shot 8 shot 8 shot 8 shot 8 shot 8 shot'.split())
play(rom,'TCb_','262 a:4 1 shot 60 shot'.split()); play(rom,'TCc_','400 a:4 1 shot 60 shot'.split()); play(rom,'TCd_','800 a:4 1 shot 60 shot'.split())
play(rom,'TCe_','1000 shot right 30 shot start 150 shot start 200 shot'.split(),J)
play(rom,'TCf_','3700 shot 60 shot 300 shot 300 shot'.split())
play(rom,'TCg_',NEW+['shot','200','shot'])
from PIL import Image
I=[Image.open(q).convert('RGB') for q in sorted(glob.glob(A+'shots/TC*'))]
o=Image.new('RGB',(480*4,320*((len(I)+3)//4)))
for i,m in enumerate(I): o.paste(m.resize((480,320),0),(i%4*480,i//4*320))
o.save(A+'shots/kai.png')
