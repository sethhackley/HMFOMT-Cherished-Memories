"""Writes mod/data/mfomt_maps.json: More Friends number -> this game's number, and which scripts the girl gets."""
import overlay
from overlay import *
V3={k:v for k,v in V2.items() if v<600}; V3[435]=391
json.dump(dict(flag=V3,anim={k:v for k,v in AN.items() if v is not None},article=A,script={m:f for m,f in SM.items() if not 16<=m<88}|{i:i for i in range(1,16)},
  overlay=PICK,anims=[a for a in range(2635) if AN.get(a) is None]),open('mod/data/mfomt_maps.json','w'))
print(len(V3),len(PICK))
