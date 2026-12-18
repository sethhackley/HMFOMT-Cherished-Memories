from rt3 import *; import shutil
shutil.copy(R+'build/rings-test.sav',A+'c.sav')
play(R+'build/fomt-plus.gba','W0_','600 start 120 start 120 left:3 40 a 120 a 480 a 100 a 100 a 100 down:30 40 right:200 210 left:170 180 shot'.split()+'a 120 shot'.split()*6+('a 4 shot'+' 6 shot'*16).split()+'right:200 210 shot left:200 210 shot right:200 210 shot left:200 210'.split()+('a 8 shot'+' 8 shot'*14).split()*8+'right:300 310 shot left:300 310 shot'.split()+[f'mem=2000000:{A}z1'],A+'c.sav')
d=open(A+'z1','rb').read(); os.remove(A+'z1'); os.remove(A+'c.sav'); print('EGG',own(d)); film(['W0_'],8)
