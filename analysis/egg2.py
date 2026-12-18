from egg1 import *
import sys
MARKED=f'Proc03F({V+14}, 157)\n'
def stew(tag,mark,steps,src=SRC):
    return run(tag,src,SCENE+(MARKED if mark else '')+'Proc038(1236)\n',[day(1,2,9),H(12)],steps)
talk='200 a 100 a 100 shot a 120 a 150 a 60 shot 300 shot 300 shot 300 shot'.split()
if __name__=='__main__':
    stew('EB_',1,talk+'900 shot'.split()*18); sheet3('EB_',6)
