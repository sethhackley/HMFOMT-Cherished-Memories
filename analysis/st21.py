from st8 import *
import family, shutil
D='/home/Seth/.claude/jobs/5486d2fe/tmp/old/'; os.makedirs(D+'build',exist_ok=True)
G_=family.rom.__globals__; r0=G_['R']
W=['left:8','20']
for tag,old in (('WN_',0),('WO_',1)):
    if old: shutil.copy('/home/Seth/.claude/jobs/5486d2fe/tmp/before_stone.gba',r0+'build/tmp-old.gba')
    real=open
    if old: G_['open']=lambda p,*a,**k: real(r0+'build/tmp-old.gba' if p==r0+'build/fomt-plus.gba' else p,*a,**k)
    run(tag,BOY,at(2,700,230,0),W+[day(1,3,5),H(12)],['60','shot'])
    # a true change of season: sleep from fall 30, then go outside
    run(tag+'n_',BOY,family.SLEEP,W+[day(1,2,30),H(20)],['300']+'a 150 '.split()*12+['600','shot','down:60','20','left:30','20','down:80','200','shot','down:120','30','shot'])
film(('WN_','WO_'),4)
