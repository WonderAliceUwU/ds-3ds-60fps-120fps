from pg import *
c,secs,mode=sys.argv[1:4]; b=c.split("-")[0]
host("original",float(secs),"--state-in",state(name_(c)),"--pilot",f"{S}path_{b}.txt","--pilotmode",mode,"--pilotout",f"{S}keys_{c}_d{mode}.txt",binary=GH,env=ENV)
