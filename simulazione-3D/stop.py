import json,sys
A=[json.loads(l[4:]) for f in sys.argv[2:] for l in open(f) if l.startswith("RES")]; A.sort(key=lambda a:a["std"]+.02*max(0,a["port"]+10)); print(len(A))
for a in A[:int(sys.argv[1])]+A[-1:]: print("std %.2f pp %.1f port %.1f fb %.0f ext %.0f D %.0f yp %.0f S %.0f"%(a["std"],a["pp"],a["port"],a["fb"],a["ext"]*1e3,a["D"]*1e3,a["yp"]*1e3,a["S"]*1e4),[round(x*1e3) for x in a["p"]])
json.dump(A[0]["p"],open("sbest.json","w"))
