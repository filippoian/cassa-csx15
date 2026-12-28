import sys,json; sys.path.insert(0,"../v3"); import os; os.chdir("../v3")
import numpy as np; from drv import *
d=Drv(); a=np.load("ac5.npz"); s=np.load("sys5.npz"); f=np.array([20,40,45,50,55,60,70,80,90,100,115,130,145,160,180,200,225,250,275,300.]); g=np.maximum(f,40)
r=box(d,g,.0784,50.,S=.0303); D=np.interp(g,s["F"],s["LW"])-r["spl"]; print(json.dumps([f.tolist(),D.round(2).tolist()]))
