from rt3 import *; import shutil
shutil.copy(R+'build/rings-test.sav',A+'c.sav')
play(R+'build/fomt-plus.gba','X0_','600 start 120 start 120 left:3 40 a 120 a 480 a 100 a 100 a 100 down:60 70 left:56 70 shot up:60 200 shot'.split()+'a 130 shot'.split()*14+[f'mem=2000000:{A}z1'],A+'c.sav')
d=open(A+'z1','rb').read(); os.remove(A+'z1'); os.remove(A+'c.sav'); print('EGG',own(d)); film(['X0_'],8)
