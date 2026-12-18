import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from align import *
W=re.compile(r"\b(boy|boys|man|men|guy|guys|sir|son|sonny|husband|wife|wives|bride|groom|mister|mr|lad|handsome|bachelor|brother|dude|gentleman|gentlemen|girlfriend|fella|buddy|bro|daddy|dad|papa|father|macho|manly|he|him|his|girl|girls|marry|married|lady|ladies|miss|dress|beard)\b",re.I)
tot=0
for n in sorted(F):
    for k,x in F[n][0].items():
        y=re.sub(r'(\\x05|\\x0C|\\r|\\n)+',' ',x)
        if W.search(y): tot+=1; print(n,k[8:],y)
