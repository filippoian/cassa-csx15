from final import *
for y in map(float,sys.argv[1:]): s=sc2(run(G4,D4,y,.07)); print("YP",y,json.dumps(s),flush=True)
