from glk import *
B=S+"/../%s120/"%G
SC.update(walk=(B+("route1" if G=="black" else "castelia")+".mln",SC["walk"][1]),surf=(B+"surf.mln",SC["walk"][1]),
  pre=("prebat",[(os.environ.get("D","LEFT"),None,60),(0,None,700)]+touch(128,80,60)+touch(60,40,400)))
main(sys.argv[1:])
