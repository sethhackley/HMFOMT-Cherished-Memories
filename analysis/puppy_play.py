"""The whole story from build/puppy-test as Seth plays it, with real nights: Data 1, lend the dog, sleep, he comes back."""
import sys; sys.argv=['x']; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from puppy import *
tag='PP_'
for x in glob.glob(A+f'shots/{tag}*'): os.remove(x)
rom('pp',{i:SLEEP for i in t}); tmp=R+'build/tmp-pp.sav'; shutil.copy(R+'build/puppy-test.sav',tmp); W=[]
def mark(): W.append(1); return [f'mem=2000000:{A}pp{len(W)}.bin','shot']
night='left:4 10 a 900 b 150 b 150 b 150 b 150 b 150'.split()                        # the table sends him to bed
st='600 start 120 start 120 left 40 a 120 a 480'.split()+mark()+OUT['boy']+'a 130 '.split()*11+['400']+mark()
st+='up:60 100 a 400 up:90 10 right:40 10 up:20 60 up:50 10 shot right:80 20 shot'.split()
first='a 100 a 100 a 900 b 150 b 150 b 150'.split(); bed='up:34 10 right:80 20 a 100 a 100 a 900 b 150 b 150 b 150'.split()
st+=first+mark()+OUT['boy']+mark()                       # the next morning: no visit, no dog
st+='up:60 100 a 400 up:90 10 right:40 10 up:20 60 up:50 10 right:80 20'.split()+first+mark()+bed+mark()
st+=OUT['boy']+['shot']+'a 130 shot'.split()*3+['600']+mark()
# 382,82 is the dog house, to the right of the door
st+='right:80 60 shot up:30 60 shot'.split()
play(R+'build/tmp-pp.gba',tag,st,tmp); sheet(tag,'kai.png',8)
for k in range(len(W)):
    f=A+f'pp{k+1}.bin'; m=open(f,'rb').read(); os.remove(f); print('>>',k,'day',m[G+17]&3,(m[G+17]>>2)+1,m[G+18]&31,'state',m[D+0x2E]>>5,'days',m[D+0x2F]&63,'away',m[G+0x219C]>>4&1)
os.remove(tmp); os.remove(R+'build/tmp-pp.gba')
