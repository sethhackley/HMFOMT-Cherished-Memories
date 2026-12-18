import sys; a=sys.argv[1:]; sys.argv=['x']
sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from puppy import *
go=lambda n:['shot']+'a 130 shot'.split()*n
if a[0]=='ask': film('PA_',SRC[a[1]],'',go(int(a[2]))+a[3:])
if a[0]=='back': film('PB_',SRC[a[1]],f'Proc03F({ST}, 1)\nProc03F({DY}, 3)\nProc03F(403, 1)\n',go(int(a[2]))+a[3:])
if a[0]=='born': film('PC_',SRC[a[1]],f'Proc03F({ST}, 2)\nProc03F({DY}, 21)\n',go(int(a[2]))+a[3:])
if a[0]=='stu': film('PS_',SRC[a[1]],f'Proc03F({ST}, 2)\nProc03F({DY}, 21)\n','a 130 '.split()*8+'shot down:4 20 a 130 shot'.split()+'a 130 shot'.split()*int(a[2])+a[3:])
if a[0]=='no': film('PN_',SRC[a[1]],'','a 130 '.split()*5+'shot down:4 20 a 130 shot'.split()+'a 130 shot'.split()*int(a[2])+a[3:])
