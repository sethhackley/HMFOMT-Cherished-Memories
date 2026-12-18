from st8 import *
import sys
def page(tag,src=SRC,wood=234,st=345,more=()): return run(tag,src,f'Proc03F(40, {wood})\n'+at(2,700,130,0),NONE+bag([])+[day(1,1,5),H(10)]+list(more),stones(st)+('start 60 '+'right 20 '*4+'a 100 shot '+'down:8 30 shot '*7+f'mem=6000000:{A}vr mem=7000000:{A}oam mem=3000000:{A}iw').split())
if __name__=='__main__':
    page('EP_'); film(['EP_'],4)
