import sys; sys.path.insert(0,'out'); from io_ import *
d=rec('bt',24,'--keys',h.BOOT,shots=np.arange(.5,24,.75)); sheet('bt','out/usm/bt.png',8,.5); summary(d)
