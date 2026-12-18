"""A day with the Harvest Goddess: the table sets the clock (first press) and stands him beside her (second press), then he talks."""
import sys; sys.argv=['x','Rick']
from goddess_save import *
from family import *
def day_at(tag,src,h,steps,pre=[],hold=None,setup=''):
    give=f'Proc04B({hold})\n' if hold is not None else ''
    s=f'''if Func03E(4) != 10
{{
{setup}Proc034(1, 1)
Proc0F7({h}, 10)
Proc12A()
Proc035(1, 1)
}}
else
{{
{give}Proc038({romance.GODDESS if h < 20 else 343})
}}
'''
    for x in glob.glob(A+f'shots/{tag}*'): os.remove(x)
    return run(tag,src,s,['left:4','200','left:4','10']+pre,['300','shot']+steps)
