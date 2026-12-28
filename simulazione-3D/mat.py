import numpy as np
# pannello appoggiato ai bordi: f11; proprieta tipiche indicative (E GPa, rho, smorzamento eta)
a,b=.30,.45
M={"Betulla multistrato 18":(10,680,.018,.02),"Betulla multistrato 15":(10,680,.015,.02),"MDF nero in massa 19":(3.2,800,.019,.025),"Bambu 20":(10,700,.020,.02),"Alluminio 5":(70,2700,.005,.002),"Superficie solida acrilica 12":(9,1700,.012,.02),"Betulla 12 + gomma 2 + betulla 6":(10,720,.018,.12),"Calcestruzzo fibrorinforzato 20":(30,2200,.020,.01)}
A=1.25
for n,(E,r,t,e) in M.items():
    B=E*1e9*t**3/12/(1-.09); m=r*t; f=np.pi/2*np.sqrt(B/m)*(1/a**2+1/b**2); 
    if "gomma" in n: f*=.75
    print(f"{n:34} f1 {f:5.0f} Hz  massa {m:5.1f} kg/m2  guscio(1,25 m2) {m*A:5.1f} kg  livello risonanza rel {20*np.log10(1/(m*f*f*e)):.1f}")
