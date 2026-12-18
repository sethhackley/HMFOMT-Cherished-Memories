import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from sprmap import *
print([a for a in range(26,514) if any(len(frame(d,F,x[0])[1])<len(frame(m,M,y[0])[1]) for x,y in zip(steps(d,F,a),steps(m,M,a)))])
