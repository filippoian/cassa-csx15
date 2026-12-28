from final5 import *; from rb import score
old=Drv(Mms=.0915,Bl=19.77,Sd=.1007,Le=1e-6)
for n,ab in(("nudo",False),("assorb",True)):
    o=run(G4,D4,YP4,.07,absorb=ab,d=old); print("EQV",n,score(np.c_[o["tot"],o["port"],o["cone"],o["x"]]))
