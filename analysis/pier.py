"""Kai's pier scene, then off the beach and on: is everyone released? pier.py ROM"""
import sys; ROM=sys.argv[1]; sys.argv=['x','Rick']
from flow import *
import glob
for x in glob.glob(R+'analysis/shots/K*'): os.remove(x)
play(ROM,'K0_','600 start 120 start 120 a 120 a 480 shot right:60 150 shot'.split()+'a 110'.split()*7+['shot']+'a 110'.split()*9+['shot']+'left:215 5 down:252 10 shot left:143 10 shot up:110 10 shot left:90 200 shot 400 shot 400 shot left:150 200 shot 300 shot'.split(),R+'analysis/saves/kai_pier_test.sav')
sheet('K','kai.png',6)
