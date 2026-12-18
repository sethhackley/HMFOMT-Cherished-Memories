import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from make_won_save import *
Y3=R+'analysis/saves/fomt.sav'
WALK='600 start 120 start 120 a 120 a 180 a 300 left:60 left:60 up:60 up:60 left:60 up:60 right:11 up:20'.split()
def ask(exprs,tag='pr_',pre=''):
    """Show up to 3 values per box on the Year 3 save, via the house clock."""
    body='const M = "\\xFF& \\x05"\n'+pre+'TalkOpen()\n'+''.join(f'Proc039(1, {e})\nTalkMessage(M)\n' for e in exprs)+'TalkClose()\n'
    rom('pr',347,body); steps=['a','70']
    for _ in exprs: steps+=['shot','a','50']
    run('pr',Y3,tag,WALK+steps)
if __name__=='__main__': ask(sys.argv[1:])
