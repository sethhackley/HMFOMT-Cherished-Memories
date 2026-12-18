from cellar import *
tag='CB_'; sc={'a':warp(0),'b':warp(0).replace('Proc016(576, 288, 176)','Proc016(23, 40, 248)').replace('288, 176','40, 248'),'c':'Proc034(2, 1)\nProc016(576, 288, 176)\nProc035(2, 1)\n'}[stage]
d=go(tag,sc,EMPTY+[H(10)],'10 shot 10 shot 10 shot 20 shot 60 shot down:60 30 shot right:60 30 shot'.split())
