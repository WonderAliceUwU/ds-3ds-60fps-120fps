import re,sys
s=open(sys.argv[1]).read().replace('c=S+"/%s_all.txt"%G','c=S+"/%s_old.txt"%G'); open(sys.argv[2],'w').write(s)
