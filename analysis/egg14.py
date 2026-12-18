from stew_test_saves import *
d=run('EM0_',SRC,SLEEP,EMPTY+stands((2,4,0),(2,4,1),(2,3,2),(1,0,3))+D,'a 150 900 shot'.split()); print('EGG night',d[G+16:G+19].hex(),[(d[FLD+4*(694+4*n)+3],d[FLD+4*(695+4*n)+3]) for n in range(4)])
