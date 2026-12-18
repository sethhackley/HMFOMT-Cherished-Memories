from st10 import *
O='shot a 60 a 100 '+'down 10 '*2+'shot a 60 shot a 100 shot a 100 shot '
gotz('GA_',999,999,O+'down 20 shot a 100 shot a 100 shot')
gotz('GC_',50,999,O+'a 100 shot a 100 shot')
gotz('GD_',999,5,O+'a 100 shot a 100 shot')
gotz('GE_',50,5,O+'a 100 shot a 100 shot')
U='a 60 a 100 '+'down 10 '*8
gotz('GH_',999,999,U+'shot '+'a 60 shot '+'down 10 '*2+'shot a 100 shot a 100 shot a 100 shot down 20 a 100 shot',BOY)
film([f'G{c}_' for c in 'ACDEH'],8)
