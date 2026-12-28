from cam import *; import sys
p=np.load("cam.npy"); C={1:p[:4],2:p[4:8]}; Z1=lambda x,y:(400+x*.53846,220+y*.53846); Z2=lambda x,y:(40+x*.56923,500+y*.56923); Z3=lambda x,y:(130+x*.95385,720+y*.95385)
def rf(px,ph,z,g=(100,0)): # r,phi noto z
    s=least_squares(lambda q:proj([[q[0]*np.sin(q[1]),q[0]*np.cos(q[1]),z]],C[ph],ph==1)[0]-px,g); return round(s.x[0],1),round(np.degrees(s.x[1]),1)
def rz(px,ph,fi,g=(120,60)):
    f=np.radians(fi); s=least_squares(lambda q:proj([[q[0]*np.sin(f),q[0]*np.cos(f),q[1]]],C[ph],ph==1)[0]-px,g); return round(s.x[0],1),round(s.x[1],1),round(s.cost,2)
print("piedi razze foto2 (z=15):",[rf(Z2(*q),2,15,(170,-.5)) for q in((825,1000),(520,900),(170,700),(600,985),(870,1035),(480,945),(790,1000))])
print("  destra foto2:",[rf(q,2,15,(170,.5)) for q in((980,1075),(1115,1035),(1160,1010),(1350,870))])
print("teste razze foto2 (z=113):",[rf(Z2(*q),2,113,(95,-.5)) for q in((980,220),(900,200),(700,70))])
print("piedi foto1 (z=15):",[rf(Z3(*q),1,15,(170,.3)) for q in((465,115),(285,100),(960,110),(1130,85))],"basi (z=118)",[rf(Z3(*q),1,118,(95,.3)) for q in((530,400),(440,385),(840,385),(910,365))])
for fi in(-75,-80,-85,-90): print("razza laterale fi",fi,"esterno",[rz(Z2(*q),2,fi)[:2] for q in((165,680),(270,420),(400,230),(540,90),(650,60))],"interno",[rz(Z2(*q),2,fi)[:2] for q in((240,650),(350,450),(470,310),(620,215),(780,195))])
print("centratore: R,z dai bordi",[ (R,z,[round(v) for v in ext(R,z,C[1],1)]) for R,z in((74,85),(76,90),(78,95))],"foto x 483-1010, y basso ~1000")
print("fondo cono foto1 R~",[ (R,z,[round(v) for v in ext(R,z,C[1],1)]) for R,z in((40,85),(42,88))],"foto x 607-903 y~957")
print("morsetti acuti (z=178)",rf(Z1(955,240),2,178,(50,.8)),rf(Z1(365,110),2,178,(50,-2.5)))
print("alette punta (z=179):",[rf(Z1(*q),2,179,(62,0)) for q in((255,205),(320,225),(400,245),(505,255),(615,255),(725,255),(835,240))])
print("mozzo calotta (z=193):",rf(Z1(450,118),2,193,(30,-1.5)),rf(Z1(850,118),2,193,(30,1.5)),rf(Z1(650,170),2,193,(30,0)),"etichetta",rf(Z1(500,122),2,193,(22,-1.5)),rf(Z1(797,122),2,193,(22,1.5)))
print("linguette (r 96):",[rz(Z2(*q),2,f) for q,f in(((1142,215),-9),((1142,280),-9))],"blocco",[rz(Z1(*q),2,f,(90,110)) for q,f in(((497,800),-13),((800,800),13),((647,885),0))])
print("cavetti foto1 attacco cono",[rf(Z3(*q),1,80,(50,0)) for q in((580,192),(755,188))],"tasche flangia (z=13)",[rf(Z2(*q),2,13.2,(185,-.3)) for q in((905,1125),(1160,1140),(650,1085),(890,1130),(410,1030),(620,1080),(355,1000),(1245,1155),(905,1160))])
