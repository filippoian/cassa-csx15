import json,sys,glob
A=[json.loads(l[4:]) for f in sys.argv[2:] for l in open(f)]; A.sort(key=lambda a:a["ass"]["std"]+.25*a["nudo"]["std"]); print(len(A))
for a in A[:int(sys.argv[1])]+A[-2:]: g=a["g"]; print("ass std %.2f rip %.1f port %.1f | nudo std %.2f rip %.1f fb %s | ext %.0f D %.0f S %.0f yp %.0f"%(a["ass"]["std"],a["ass"]["ripple"],a["ass"]["port"],a["nudo"]["std"],a["nudo"]["ripple"],a["nudo"]["fb"],a["ext"]*1e3,a["D"]*1e3,a["S"]*1e4,a["yp"]*1e3),{k:([round(x*1e3) for x in v] if isinstance(v,list) else round(v*1e3)) for k,v in g.items()})
json.dump(A[0]["g"],open("best.json","w"))
