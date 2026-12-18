from cellar import *
def run(tag,src,s,pre,steps,out=None):
    for x in glob.glob(A+f'shots/{tag}*'): os.remove(x)
    r=R+f'build/tmp-{tag}.gba'; rom(tag,{i:s for i in t}); play(r,tag,L+pre+['a']+steps,src); os.remove(r); sheet(tag,'kai.png',6)
run('CD_',SRC,warp(0),EMPTY+[H(10)],'10 shot'.split()*24)
run('CE_',SRC,warp(0,264,160),EMPTY+[H(10)],'200 shot down:60 20 shot down:60 20 shot down:60 20 shot right:100 20 shot right:100 20 shot'.split())
