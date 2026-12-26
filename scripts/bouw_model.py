"""Café & Vestzaktheater Het Zwijnshoofd, Moeregrebstraat 18, Bergen op Zoom - FreeCAD-model van de buitenkant.
Draaien: scripts/bouw.sh. Document in mm. x = oost, y = noord, z = 0 = straat bij de poort (NAP +6,22 m). Alles is getekend in gevelassen: u langs de straatgevel naar rechts, v (= y) naar achteren, z omhoog.
Herkomst van de maten: [F] teruggerekend uit foto B01 samen met de luchtfoto (ca. 5 cm), [L] laserhoogte, [B] BAG-omtrek, [O] luchtfoto, [A] aangenomen."""
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NAAM='Zwijnshoofd'
for f_ in('gereedschap','bekleding','vrij','hulp'): exec(compile(open(ROOT+'/scripts/%s.py'%f_).read(),f_+'.py','exec'))
sys.path.insert(0,ROOT+'/scripts/lokaal'); import lok
from scipy import ndimage
uu=shapely.union_all; sbox=shapely.box; pol=lambda l:Polygon([tuple(p) for p in l]).buffer(0)
G1,G2,G3,G4,G5,G6,G9='1 Straatgevel','2 Zijgevel en achtergevel','3 Dak','4 Poort','5 Lantaarns en borden','6 Achterbouw en binnenplaats','9 Straat'
# ================================================================ plaats [B]
aF=math.radians(7.38); C=np.array([-4.679,-20.521]); U=np.array([math.cos(aF),math.sin(aF)]); Vv=np.array([-U[1],U[0]]); LB=17.51; W=lambda u,v:tuple(C+U*u+Vv*v)
rm=lambda a,o:App.Matrix(math.cos(a),-math.sin(a),0,o[0]*1000, math.sin(a),math.cos(a),0,o[1]*1000, 0,0,1,0, 0,0,0,1); MF=rm(aF,C); wz=lambda v:-.0791*v                                                          # wz = westgevel, loopt schuin weg
class Vak:
    """verzamelt onderdelen in gevelassen per naam en zet ze als een object op hun plaats"""
    def __init__(s,M,g,pre=''): s.M,s.g,s.d,s.t,s.p=M,g,{},{},pre
    def __call__(s,nm,kl,*q): s.d.setdefault((nm,kl),[]).extend(x for l in q for x in(l if isinstance(l,(list,tuple)) else [l]))
    def m(s,nm,kl,T): s.t.setdefault((nm,kl),[]).append(np.asarray(T,float).reshape(-1,3,3))
    def uniek(s,n,k):
        if n in OB and n+' ('+k+')' in OB: raise ValueError('dubbele naam '+n)
    def klaar(s):
        for (n,k),l in s.d.items(): s.uniek(s.p+n,k); zet(s.p+n if s.p+n not in OB else s.p+n+' ('+k+')',_tr(comp(l),s.M),s.g,k)
        M=nm4(s.M)
        for (n,k),l in s.t.items(): s.uniek(s.p+n,k); mesh(s.p+n if s.p+n not in OB else s.p+n+' ('+k+')',zetm(np.concatenate(l),M),s.g,k)
ring=lambda P,b:P.difference(P.buffer(-b,join_style=2))
def gordijn(x0,x1,z0,z1,y,st=26,a=9):
    n=max(8,int((x1-x0)/st)); f=lambda i:y+a*math.sin(i*2.1)+a*.5*math.sin(i*.9+x0); xs=np.linspace(x0,x1,n+1); t=[]
    for i in range(n): a_,b_,c_,d_=(xs[i],f(i),z0),(xs[i+1],f(i+1),z0),(xs[i+1],f(i+1),z1),(xs[i],f(i),z1); t+=[(a_,b_,c_),(a_,c_,d_)]
    return t
def glyf(t,fam,gew='bold'):
    P=Polygon()
    for p in TextPath((0,0),t,size=100,prop=FontProperties(family=fam,weight=gew)).to_polygons():
        if len(p)>3: P=P.symmetric_difference(Polygon(p).buffer(0))
    return P
def letters(t,x,z,h,fam='DejaVu Serif',breed=1.):
    P=glyf(t,fam); a=P.bounds; k=h/(a[3]-a[1]); P=shapely.affinity.scale(P,k*breed,k,origin=(0,0)); a=P.bounds; return shapely.affinity.translate(P,x-(a[0]+a[2])/2,z-(a[1]+a[3])/2).simplify(.4)
def rev(p,pr,n=40,a0=0.): a=np.linspace(0,2*math.pi,n+1)+a0; q=np.array([[(p[0]+r*math.cos(t),p[1]+r*math.sin(t),p[2]+z) for t in a] for r,z in pr]); a_,b_,c_,d_=q[:-1,:-1],q[:-1,1:],q[1:,1:],q[1:,:-1]; return np.concatenate([np.stack([a_,b_,c_],2).reshape(-1,3,3),np.stack([a_,c_,d_],2).reshape(-1,3,3)])
rond=lambda P,r,n=8:veeg(np.array(P,float),[(r*math.cos(t),r*math.sin(t)) for t in np.linspace(0,2*math.pi,n,endpoint=False)],dicht=False)
def boogvak(a,b,z0,zs,r,n=16):                                                                                        # opening met segmentboog: zs = aanzet, r = pijl
    m=(a+b)/2; h=(b-a)/2
    if r<=0: return sbox(a,z0,b,zs)
    R=(h*h+r*r)/(2*r); t=math.asin(min(1,h/R)); return Polygon([(a,z0),(b,z0)]+[(m+R*math.sin(q),zs+r-R+R*math.cos(q)) for q in np.linspace(t,-t,n+1)])
def lijst(F,nm,kl,pr_,u0,u1,links=True,rechts=True,diep=.6):                                                            # profiel langs de gevel, in verstek terug naar het dak
    pts=([(u0,diep)] if links else [])+[(u0,0),(u1,0)]+([(u1,diep)] if rechts else []); F(nm,kl,omloop(pr_,pts))
S1=Vak(MF,G1,'Straatgevel - ')
# ================================================================ 1. straatgevel [F]: wit pleisterwerk, blauwgrijze plint
BOV=[(940,1980),(2790,3830),(4630,5410),(6380,7500),(8440,9550),(10490,11620),(12530,13660),(15240,16390)]; ONR=[(920,2000),(2780,3870),(6410,7490),(8460,9550),(10490,11610),(12540,13670)]; DEUR=(4610,5460); UK=5.90; KN=UK*1000
PC,PA,PB,PS,PR=15920,1240,2780,3130,460; poort=lambda d=0:Polygon([(PC-PA+d,-400),(PC+PA-d,-400)]+[(PC+(PA-d)*math.cos(t),PS+(PR-d)*math.sin(t)) for t in np.linspace(0,math.pi,49)])
ob=[boogvak(a,b,4700,6950 if a<UK*1000 else 7060,150 if a<KN else 175) for a,b in BOV]; oo=[boogvak(a,b,830,3490,160) for a,b in ONR]; od=boogvak(*DEUR,-110,3490,140)
P=sbox(0,-500,KN,7900).union(sbox(KN,-500,LB*1000,8500)).difference(uu(ob+oo+[od,poort()])); S1('muur','gevelwit',pp(P,0,330))
PL=sbox(0,-500,LB*1000,400).difference(uu([sbox(DEUR[0],-600,DEUR[1],500),sbox(PC-PA,-600,PC+PA,500)])); S1('plint','plintblauw',pp(PL,-16,0),*[box(x-(4 if s<0 else 0),x+(0 if s<0 else 4),0,150,-500,400) for x,s in((DEUR[0],1),(DEUR[1],-1),(PC-PA,1),(PC+PA,-1))]); S1('plint - afschuining','plintblauw',*[profiel([(-16,400),(0,416),(0,400)],a,b) for a,b in((0,DEUR[0]),(DEUR[1],PC-PA),(PC+PA,LB*1000))])
S1('donkere ruimte achter de ramen','nacht',box(60,14540,470,485,300,8000),box(14540,LB*1000-60,470,485,3700,8000))
S1('waterlijst verdieping','oker',profiel([(0,4460),(-28,4470),(-40,4500),(-40,4520),(-85,4540),(-90,4560),(-90,4592),(-78,4600),(0,4625)],-20,LB*1000-10)); S1('waterlijst verdieping - vensterbanken','oker',*[box(a,b,-5,200,4660,4702) for a,b in BOV])
def raam(F,K,a,b,z0,zt,zk,d,bov):
    """een schuifraam: okeren kozijn, donkere ramen, okeren kalf; bovenlicht in glas-in-lood"""
    F('kozijnen','oker',pp(K.difference(sbox(a+46,z0+40,b-46,zt).intersection(K.buffer(-46,join_style=2))),d,d+110),box(a+40,b-40,d-22,d+100,zk-34,zk+34)); I=K.buffer(-46,join_style=2)
    for k,R_ in enumerate((I.intersection(sbox(a,z0,b,zk-34)),I.intersection(sbox(a,zk+34,b,9e3)))):
        y=d+(34 if k==0 else 14); F('ramen','groenhout',pp(ring(R_,52),y,y+46)); G_=R_.buffer(-52,join_style=2); F('ramen - sponning','groenhout',pp(ring(G_.buffer(6),8),y-6,y)); F('glas','glas',pp(G_,y+20,y+24)); x0,g0,x1,g1=G_.bounds
        if k==1:
            n=5; m=max(2,round((g1-g0)/140)); F('glas in lood','loodwit',pp(uu([sbox(x0+(x1-x0)*i/n-3.5,g0,x0+(x1-x0)*i/n+3.5,g1) for i in range(1,n)]+[sbox(x0,g0+(g1-g0)*i/m-3.5,x1,g0+(g1-g0)*i/m+3.5) for i in range(1,m)]).intersection(G_),y+16,y+20)); mx=(x0+x1)/2; mz=(g0+g1)/2-20
            F('glas in lood - ruit','loodwit',pp(ring(Polygon([(mx-120,mz),(mx,mz-120),(mx+120,mz),(mx,mz+120)]),8).intersection(G_),y+15,y+20)); F('glas in lood - gekleurd glas','verfgeel',pp(Polygon([(mx-50,mz),(mx,mz-50),(mx+50,mz),(mx,mz+50)]),y+14,y+20))
        elif bov: F('ramen - middenstijl','groenhout',box((x0+x1)/2-46,(x0+x1)/2+46,y-8,y+46,g0-20,g1+20)); F.m('vitrage','vitrage',gordijn(x0,x1,g0,g0+(g1-g0)*.42,y+17,st=22,a=3)); F.m('gordijnen opzij','vitrage',np.concatenate([gordijn(x0,x0+150,g0,g1,y+15,st=20,a=3),gordijn(x1-150,x1,g0,g1,y+15,st=20,a=3)]))
        else: F.m('vitrage','vitrage',gordijn(x0,x1,g0,g0+(g1-g0)*.55,y+17,st=22,a=3)); F('gordijnroeden','messing',buis((x0,y+13,g0+(g1-g0)*.55),(x1,y+13,g0+(g1-g0)*.55),6))
for (a,b),K in zip(BOV,ob): raam(S1,K,a,b,4700,7300,6400,205,True)
for (a,b),K in zip(ONR,oo): raam(S1,K,a,b,830,3700,2670,150,False)
for a,b in((600,DEUR[0]-70),(6120,14010)): S1('onderdorpel','plintblauw',profiel([(0,660),(-90,672),(-128,690),(-146,722),(-146,762),(-128,794),(-90,812),(150,868),(150,660)],a,b)); S1('onderdorpel - eindstukken','plintblauw',*[Part.makeCylinder(66,146,V(x,0,742),V(0,-1,0)) for x in() ])
S1('vensterbanken begane grond','oker',*[box(a+4,b-4,60,190,842,884) for a,b in ONR])
# ---- cafedeur [F: plaats en maat; indeling A]: donker, okeren kalf, bovenlicht
a,b=DEUR; I=od.buffer(-60,join_style=2); zk=2640; S1('deurkozijn','groenhout',pp(od.difference(sbox(a+60,-120,b-60,9e3).intersection(od.buffer(-60,join_style=2).union(sbox(a+60,-120,b-60,1000)))),190,310)); S1('deurkozijn - kalf','oker',box(a+50,b-50,170,300,zk-34,zk+34)); R_=I.intersection(sbox(a,zk+34,b,9e3)); S1('deur - bovenlicht','groenhout',pp(ring(R_,45),215,262)); S1('glas','glas',pp(R_.buffer(-45,join_style=2),236,240)); S1('deur - huisnummer','oker',pp(letters('18',(a+b)/2,3060,150),232,236))
x0,x1=a+64,b-64; D=sbox(x0,-90,x1,zk-38); gl=sbox(x0+120,1050,x1-120,zk-170); pn=[sbox(x0+120,120,x1-120,820)]; S1('deur','deurgroen',pp(D.difference(gl).difference(uu(pn)),215,262),pp(ring(gl,16),205,215),*[pp(ring(p,22),205,235) for p in pn],*[pp(p,240,255) for p in pn],*[pp(p.buffer(-70,join_style=2),226,240) for p in pn]); S1('glas','glasdonker',pp(gl,238,242)); S1('deur - roeden','deurgroen',box((x0+x1)/2-13,(x0+x1)/2+13,222,238,1050,zk-170),box(x0+120,x1-120,222,238,1780,1806)); S1('deur - beslag','messing',box(x0+42,x0+82,207,215,900,1120),buis((x0+62,215,1040),(x0+62,160,1040),9),buis((x0+62,162,1040),(x0+182,162,1040),9),box(x0+230,x1-230,205,215,905,965)); S1('stoep','hardsteen',box(a-60,b+60,-330,320,-420,-100))
# ---- kroonlijsten [F]: rechts zwaar en doorlopend, links lager met vier voluutconsoles
OKL=[(0,8.27),(.045,8.29),(.06,8.33),(.06,8.38),(.10,8.42),(.115,8.45),(.115,8.47),(.36,8.485),(.375,8.50),(.375,8.585),(0,8.585)]; lijst(S1,'kroonlijst - okeren deel','oker',OKL,UK,LB); lijst(S1,'kroonlijst - bruin bovendeel','okerbruin',[(0,8.585),(.38,8.585),(.385,8.615),(.40,8.66),(.43,8.71),(.455,8.76),(.465,8.80),(.465,8.835),(0,8.86)],UK,LB); lijst(S1,'kroonlijst - zinken goot','zink',[(.02,8.862),(.02,8.872),(.455,8.848),(.472,8.848),(.472,8.832),(.452,8.832)],UK,LB)
S1('fries - architraaf rechts','oker',profiel([(0,7850),(-18,7856),(-26,7880),(-26,7905),(-44,7915),(-44,7950),(-26,7958),(-26,7985),(-52,8005),(-58,8022),(0,8040)],KN-30,LB*1000-10))
LL=[(0,7.77),(.04,7.79),(.05,7.83),(.08,7.86),(.33,7.87),(.345,7.885),(.345,7.97),(0,7.97)]; lijst(S1,'kroonlijst links - okeren deel','oker',LL,-.02,UK-.005,rechts=False); lijst(S1,'kroonlijst links - bruin bovendeel','okerbruin',[(0,7.97),(.35,7.97),(.355,8.0),(.375,8.05),(.41,8.10),(.42,8.13),(.42,8.155),(0,8.17)],-.02,UK-.005,rechts=False); lijst(S1,'kroonlijst links - zinken goot','zink',[(.02,8.172),(.02,8.182),(.41,8.168),(.427,8.168),(.427,8.152),(.408,8.152)],-.02,UK-.005,rechts=False)
S1('fries - architraaf links','oker',profiel([(0,7215),(-20,7220),(-28,7245),(-28,7270),(-46,7280),(-46,7320),(-60,7340),(-60,7358),(0,7370)],-20,KN-8))
def console(x,z0,z1,d,b):                                                                                              # S-vormige voluut met bladnerf
    H=z1-z0; c=[(0,z1),(-d,z1),(-d,z1-H*.12)]+[(-d*(.80+.20*math.cos(t)),z1-H*(.25+.13*math.sin(t))) for t in np.linspace(-.5,2.2,12)]+[(-d*(.42+.08*math.cos(t*2)),z1-H*(.52+.1*t)) for t in np.linspace(0,1,6)]+[(-d*(.30+.20*math.cos(t)),z0+H*(.19-.17*math.sin(t))) for t in np.linspace(-1.1,1.8,12)]+[(0,z0)]
    P_=Polygon(c).buffer(0); P_=max(getattr(P_,'geoms',[P_]),key=lambda g:g.area); q=list(P_.exterior.coords)[:-1]; S1('consoles','oker',profiel(q,x-b/2,x+b/2)); q2=list(P_.buffer(9).intersection(sbox(-1e4,0,0,1e5)).exterior.coords)[:-1]; S1('consoles - nerven','oker',*[profiel(q2,x+s*b*.28-9,x+s*b*.28+9) for s in(-1,1)])
    for s in(-1,1): S1('consoles - voluutogen','okerbruin',Part.makeCylinder(H*.055,7,V(x+s*b/2,-d*.80,z1-H*.25),V(s,0,0)),Part.makeCylinder(H*.045,7,V(x+s*b/2,-d*.30,z0+H*.19),V(s,0,0)))
for x in(330,2385,4230,5735): console(x,7372,7800,265,150)
# ---- vier zonweringkasten op houten schouders [F]
for a,b in ONR[2:]:
    u0,u1=a-105,b+125; S1('zonwering - kast','okerbruin',box(u0+20,u1-20,-175,0,3215,3500)); S1('zonwering - voorplaat','zwart',box(u0+52,u1-52,-190,-175,3268,3452)); S1('zonwering - omlijsting','oker',pp(ring(sbox(u0,3205,u1,3510),52),-205,-170),box(u0-15,u1+15,-228,0,3510,3535),profiel([(-205,3205),(-190,3165),(0,3165),(0,3205)],u0+10,u1-10))
    so=[(0,3170),(-178,3170),(-172,3120),(-140,3085),(-95,3072),(-70,3040),(-62,2990),(0,2975)]; S1('zonwering - schouders','oker',*[profiel(so,x,x+42) for x in(u0+8,u1-50)]); S1('zonwering - doekrol','luifwit',buis((a+20,-95,3188),(b-20,-95,3188),24))
# ================================================================ 2. poort [F]: dubbele geploegde deuren, geschilderd boogveld in een krullende lijst
VA_=10.62; P4=Vak(MF,G4,'Poort - '); yv=190; T_=poort(6).intersection(sbox(0,PB,1e5,1e4)); DP=sbox(PC-PA+4,-60,PC+PA-4,PB-40)
PL_,PR_=PC-PA-70,PC+PA+70
for s_,x in((1,PC-PA+22),(-1,PC+PA-22)):                                                                               # beide deuren staan open tegen de wanden van de doorrit [F]
    for i in range(8): P4('deuren - delen','deurgroen',box(min(x,x+s_*45),max(x,x+s_*45),262+i*152,262+i*152+148,-20,PB-70))
    P4('deuren - regels','deurgroen',*[box(min(x,x-s_*28),max(x,x-s_*28),262,1476,z,z+130) for z in(180,1300,2380)]); P4('deuren - schopplaat','ijzer',box(min(x+s_*45,x+s_*50),max(x+s_*45,x+s_*50),270,1470,-10,170)); P4('deuren - gehengen','ijzer',*[box(min(x+s_*45,x+s_*53),max(x+s_*45,x+s_*53),262,1010,z-26,z+26) for z in(330,1450,2450)])
P4('paneel - rug','zwart',pp(poort(2).intersection(sbox(0,PB-40,1e5,1e4)),245,300)); ZP_=PB-35
GL=VA_*1000-330; fl=lambda y:y*.05
P4('doorrit - wanden','wandgeel',box(PL_-90,PL_,330,4000,-300,ZP_+60),box(PL_-90,PL_,4960,GL,-300,ZP_+60),box(PL_-90,PL_,4000,4960,2470,ZP_+60),box(PR_,PR_+60,330,GL,-300,ZP_+60)); P4('doorrit - plafond','roomwit',box(PL_-90,PR_+60,300,GL,ZP_,ZP_+60)); P4('doorrit - plafondlijst','zwart',box(PL_,PL_+22,330,GL,ZP_-34,ZP_),box(PR_-22,PR_,330,GL,ZP_-34,ZP_))
P4('doorrit - plint','zwart',*[profiel([(y0,-250),(y0,450+fl(y0)),(y1,450+fl(y1)),(y1,-250)],a_,b_) for y0,y1,a_,b_ in((330,3985,PL_,PL_+7),(4975,GL,PL_,PL_+7),(330,GL,PR_-7,PR_))]); P4('doorrit - deurkozijn','oker',box(PL_-120,PL_+24,3930,4030,100,2520),box(PL_-120,PL_+24,4930,5030,100,2520),box(PL_-120,PL_+24,4030,4930,2410,2520),box(PL_-120,PL_+34,3915,5045,2520,2550))
P4('doorrit - ruimte achter de deur','nacht',box(PL_-1000,PL_-995,3700,5300,100,2470),box(PL_-1000,PL_-95,3700,3705,100,2470),box(PL_-1000,PL_-95,5300,5305,100,2470),box(PL_-1000,PL_-95,3700,5305,2470,2475)); P4('doorrit - drempel','hardsteen',box(PL_-120,PL_+30,4030,4930,120,232)); g=sbox(120,1180,780,2280); DR=App.Matrix(-1,0,0,PL_-100, 0,1,0,0, 0,0,1,0, 0,0,0,1)
P4('doorrit - cafedeur','deurbruin',box(PL_-1010+90,PL_-110,4885,4930,240,1120),box(PL_-920,PL_-820,4885,4930,1120,2400),box(PL_-210,PL_-110,4885,4930,1120,2400),box(PL_-820,PL_-210,4885,4930,2290,2400)); P4('doorrit - cafedeur glas','glas',box(PL_-820,PL_-210,4905,4909,1120,2290)); P4('doorrit - deurkruk','messing',buis((PL_-860,4885,1240),(PL_-860,4835,1240),9),buis((PL_-860,4835,1240),(PL_-750,4835,1240),9))
P4('doorrit - meterkast kader','oker',*[box(PL_,PL_+20,a,b,c_,d_) for a,b,c_,d_ in((5560,5610,470,1790),(6330,6380,470,1790),(5610,6330,1740,1790),(5610,6330,470,520))]); P4('doorrit - meterkast luik','staaldonker',box(PL_,PL_+14,5610,6330,520,1740)); P4('doorrit - meterkast rooster','kozijnwit',*[box(PL_+14,PL_+17,5880,6060,z,z+16) for z in(1530,1562,1594)])
P4('doorrit - schilderijlijst','hout',*[box(PL_,PL_+34,a,b,c_,d_) for a,b,c_,d_ in((7300,7335,1620,2320),(8265,8300,1620,2320),(7335,8265,2285,2320),(7335,8265,1620,1655))]); P4('doorrit - schilderij','verfdonker2',box(PL_,PL_+12,7335,8265,1655,2285)); R9=np.random.default_rng(9); P4('doorrit - schilderij verf','verfbruin',*[box(PL_+12,PL_+13,y,y+R9.uniform(30,90),1670,1670+R9.uniform(150,480)) for y in R9.uniform(7350,8170,14)]); P4('doorrit - schilderij licht','verfoker',*[box(PL_+13,PL_+14,y,y+R9.uniform(12,34),z,z+R9.uniform(20,90)) for y,z in zip(R9.uniform(7360,8220,12),R9.uniform(1700,2150,12))])
P4('doorrit - emaillebordje','kozijnwit',box(PL_,PL_+6,3480,3860,2130,2350)); P4('doorrit - emaillebordje rand','blauwbord',*[box(PL_+6,PL_+8,a,b,c_,d_) for a,b,c_,d_ in((3492,3848,2142,2148),(3492,3848,2332,2338),(3492,3498,2148,2332),(3842,3848,2148,2332))]); MB=App.Matrix(0,-1,0,PL_+8, 1,0,0,0, 0,0,1,0, 0,0,0,1)
for t_,z in(('VOLLEDIGE',2272),('VERGUNNING',2202)): P4('doorrit - emaillebordje tekst','blauwbord',_tr(pp(letters(t_,3670,z,40,'DejaVu Sans',.78 if len(t_)<10 else .7),-2,0),MB))
P4('doorrit - afvalbak','zwart',Part.makeCylinder(125,640,V(PL_+160,5260,255))); P4('doorrit - afvalbak deksel','staal',Part.makeCylinder(128,46,V(PL_+160,5260,895))); P4('doorrit - spots','lampglas',*[Part.makeCylinder(55,8,V(PC,y,ZP_-7)) for y in(1700,4700,7700)])
P4('tussendorpel','deurgroen',box(PC-PA+2,PC+PA-2,yv-95,yv+60,PB-50,PB+8),box(PC-PA+2,PC+PA-2,yv-115,yv+60,PB+8,PB+26))
el=lambda x,z,rx,rz:shapely.affinity.scale(shapely.Point(0,0).buffer(1,quad_segs=24),rx,rz,origin=(0,0)); el_=lambda x,z,rx,rz:shapely.affinity.translate(el(0,0,rx,rz),PC+x,z)
fm=lambda x,y:(PC+(180+x/1.9-600)*2.787,2780+(520-(270+y/1.9))*3.42)                                                    # beeldpunt op de poortfoto -> mm in het vlak van het paneel
def glad(p,n=5):                                                                                                        # vloeiende lijn door de punten (Catmull-Rom)
    p=np.array(p,float); q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); r=[]
    for a,b,c,d in zip(q,q[1:],q[2:],q[3:]):
        for t in np.linspace(0,1,n,endpoint=False): r.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(r+[p[-1]])
spg=lambda P_:shapely.affinity.scale(P_,-1,1,origin=(PC,0)); fp=lambda l:Polygon([fm(*q) for q in l]).buffer(0)
bl=glad([(52,300),(62,262),(88,218),(125,186),(170,166),(215,158),(255,164),(278,184),(284,204)]); bk=glad([(284,204),(300,212),(325,204),(345,184),(350,160),(338,134),(345,112),(366,96),(378,78),(376,60)]); LL=fp([(-60,300)]+list(map(tuple,bl))+list(map(tuple,bk))+[(376,-40),(-60,-40)])
mt=[(560,30),(570,54),(592,72),(618,76),(628,90),(613,106),(612,122),(632,136),(660,138),(680,126),(681,108),(669,95),(676,75),(715,56),(798,47)]; mt=glad(mt); MM=fp([(560,-40)]+list(map(tuple,mt))+[(798,-40)]); MM=MM.union(spg(MM)).buffer(1)
FR=uu([LL,spg(LL),MM,sbox(0,PB,PC-1040,3090),sbox(PC+1040,PB,1e5,3090)]).intersection(T_); FR=FR.buffer(-5).buffer(5); BVL=T_
P4('schildering - paneel','verfdonker',pp(T_,yv,yv+50)); P4('lijst - onderrand','okerbruin',pp(FR,yv-62,yv)); P4('lijst - creme krullen','oker',pp(FR.buffer(-5),yv-98,yv-62)); P4('lijst - afgeronde rand','oker',pp(FR.buffer(-11),yv-103,yv-98)); P4('lijst - wijnrode bies','bordeaux',pp(ring(FR.buffer(-26),11).difference(T_.boundary.buffer(44)).difference(sbox(0,3070,1e5,3150)),yv-106,yv-103)); bx=box
for s in(-1,1): P4('lijst - wijnrode banden','bordeaux',box(*sorted((PC+s*1243,PC+s*1030)),yv-128,yv-40,3088,3128),box(*sorted((PC+s*1243,PC+s*1040)),yv-118,yv-40,3072,3088)); P4('lijst - wijnrode bies','bordeaux',box(*sorted((PC+s*1066,PC+s*1055)),yv-106,yv-98,PB+10,3072))
for s in(-1,1):                                                                                                        # hangende klauwen onder de tussendorpel: krul, wijnrode banden, ronde voet
    kl_=glad([(150,532),(215,533),(238,546),(247,568),(241,588),(224,600),(211,592),(209,580),(199,574),(187,582),(184,600)]); K=Polygon([(PC-s*(600-x)*2.787*(1 if s<0 else 1) if False else PC+s*(600-x)*2.787,2780+(520-y)*3.42) for x,y in list(map(tuple,kl_))+[(152,600)]]).buffer(0); voet=Polygon([(PC+s*x,z) for x,z in((1240,2520),(1160,2520),(1150,2400),(1138,2330),(1150,2262),(1190,2235),(1225,2250),(1240,2290))]).buffer(8)
    for K_ in(K,voet): P4('hangconsoles - onderrand','okerbruin',pp(K_,yv-50,yv)); P4('hangconsoles','oker',pp(K_.buffer(-5),yv-96,yv-50))
    P4('hangconsoles - bies','bordeaux',pp(ring(K.buffer(-22),10).difference(sbox(PC-1e4,2700,PC+1e4,1e4)).difference(sbox(*((0,0,PC-1200,1e4) if s<0 else (PC+1200,0,1e5,1e4)))),yv-99,yv-96)); P4('hangconsoles - ringen','bordeaux',box(*sorted((PC+s*1243,PC+s*1122)),yv-116,yv-30,2492,2520),box(*sorted((PC+s*1243,PC+s*1128)),yv-108,yv-30,2430,2452))
# ---- paneel boven de poort: eigen geschilderde versie met dezelfde onderwerpen (zie schildering.py), geen kopie en zonder handtekening
def schildering():
    """kleurvakjes van 4 mm; gelijke vakjes naast en boven elkaar worden een rechthoek"""
    d=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'schildering.npz')); I=d['i'].astype(int); mm=float(d['mm']); h,w=I.shape; x0=PC+(180-600)*2.787; z0=2780+950*.9; X=x0+(np.arange(w)+.5)*mm; Z=z0-(np.arange(h)+.5)*mm; g=T_.buffer(3); import shapely.vectorized as sv
    xx,zz=np.meshgrid(X,Z); I[~sv.contains(g,xx,zz)]=-1; Q={}; open_={}
    for r in range(h+1):
        nu={}
        if r<h:
            k=np.r_[0,np.flatnonzero(np.diff(I[r]))+1,w]
            for a,b in zip(k,k[1:]):
                if I[r,a]>=0: nu[(a,b,I[r,a])]=open_.pop((a,b,I[r,a]),r)
        for (a,b,c),r0 in open_.items(): Q.setdefault(c,[]).append((x0+a*mm,x0+b*mm,z0-r*mm,z0-r0*mm))
        open_=nu
    m=np.array(MF.A).reshape(4,4)
    for c,l in Q.items():
        a=np.array(l); o=np.ones(len(a)); y=o*(yv-1.); f=lambda u,z:(np.c_[u,y,z,o]@m.T)[:,:3]; p,q,r,t=f(a[:,0],a[:,2]),f(a[:,1],a[:,2]),f(a[:,1],a[:,3]),f(a[:,0],a[:,3]); mesh('Poort - schildering kleur %02d'%c,np.r_[np.stack([p,q,r],1),np.stack([p,r,t],1)],G4,'schild%02d'%c)
schildering()
# ================================================================ 3. letters en zwijnskop [F]
L5=Vak(MF,G5,'')
def naam():
    """wijnrode penletters op de gevel geschilderd, streek voor streek getekend naar de foto van de poort; de staart van de j loopt om de zwijnskop [F]"""
    lm=lambda x,y:(PC+(130+x/1.75-600)*2.787,2780+(520-(50+y/1.75))*3.36); sc=2.787/1.75
    def streek(l):
        q=glad(l,7); D=[shapely.Point(*lm(x,y)).buffer(max(w,1.6)*sc*.56,quad_segs=5) for x,y,w in q]; return uu([a.union(b).convex_hull for a,b in zip(D,D[1:])])
    ring_=lambda x,y,rx,ry,w0,w1:streek([(x+rx*math.cos(t),y+ry*math.sin(t),w1+(w0-w1)*abs(math.cos(t+.45))**1.3) for t in np.linspace(0,2*math.pi,17)])
    vl=lambda l:Polygon([lm(*q) for q in l]).buffer(3).buffer(-1.5)
    G=dict(H=[streek([(78,247,4),(48,238,9),(32,210,15),(37,180,12),(58,164,9),(84,153,8)]),streek([(90,152,27),(104,218,28),(118,283,27)]),streek([(64,160,4),(92,150,9),(112,146,4)]),streek([(86,292,6),(118,284,11),(146,274,4)]),streek([(181,134,27),(196,200,28),(209,262,27)]),streek([(152,142,4),(182,132,9),(197,125,4)]),streek([(168,270,5),(208,262,11),(231,250,4)]),streek([(98,220,6),(132,198,9),(172,184,9),(214,181,4)])],
     e1=[streek([(238,184,6),(272,174,9),(297,154,13),(290,142,10),(264,146,14),(240,166,22),(231,192,27),(242,216,25),(266,228,19),(290,220,11),(307,203,4)])],
     t=[streek([(331,100,4),(336,130,20),(344,176,26),(354,208,23),(367,217,12),(378,200,4)]),streek([(312,144,4),(335,137,9),(361,130,4)])],
     Z=[vl([(400,72),(428,54),(560,30),(528,74),(428,92),(414,99),(421,109),(442,115),(418,120),(397,111),(389,94)]),vl([(520,72),(560,30),(478,138),(428,207),(414,238),(416,200),(452,138)]),vl([(394,171),(426,140),(546,110),(520,140),(432,161)]),vl([(414,239),(421,206),(528,190),(558,167),(572,141),(578,206),(561,218)])],
     w=[streek([(547,100,3),(572,90,18),(600,128,26),(628,170,12)]),streek([(628,170,6),(650,122,9),(662,88,6)]),streek([(640,92,3),(660,86,18),(679,124,26),(697,166,12)]),streek([(697,167,8),(720,122,15),(729,88,17),(716,73,9),(703,80,3)])],
     i=[streek([(750,94,3),(772,82,17),(777,120,24),(781,152,24),(792,166,12),(805,148,3)])],
     j=[streek([(818,94,3),(838,82,17),(842,130,23),(843,196,21)]),streek([(886,236,12),(894,286,20),(872,338,22),(822,362,21),(772,345,20),(745,306,18),(740,266,14),(727,254,11),(711,271,3)])],
     n=[streek([(858,90,3),(879,84,18),(885,130,26),(887,172,25)]),streek([(889,112,6),(914,86,12),(938,90,23),(945,128,25),(948,158,21),(957,169,10),(968,153,3)])],
     s=[streek([(1051,94,4),(1026,87,14),(999,94,20),(989,112,22),(1011,130,24),(1037,148,23),(1030,170,19),(1002,175,13),(979,170,4)])],
     h=[streek([(1127,48,4),(1098,46,13),(1081,62,22),(1076,120,27),(1070,186,26)]),streek([(1080,122,6),(1106,104,13),(1128,114,23),(1130,156,26),(1136,187,17),(1153,187,4)])],
     o1=[ring_(1207,157,40,38,25,9)],o2=[ring_(1312,176,42,42,25,9)],
     f=[streek([(1479,119,4),(1447,108,13),(1416,113,20),(1399,138,26),(1388,200,27),(1377,262,25),(1355,292,17),(1331,301,13),(1311,294,4)]),streek([(1374,150,4),(1406,155,11),(1442,158,4)])],
     d=[streek([(1572,146,4),(1548,144,14),(1529,165,24),(1513,214,26),(1497,258,24),(1504,271,12),(1519,268,3)]),streek([(1520,186,7),(1484,180,13),(1448,194,23),(1432,221,26),(1446,244,21),(1474,240,12),(1506,214,6)])])
    for k,l in G.items():
        P_=uu(l).simplify(.4); L5('Naam - letters Het Zwijnshoofd','letterrood',pp(P_,-2.5,0))
naam()
def kop():
    """zwijnskop: vloeiend geboetseerd, met slurf, oren, manen, slagtanden en een ruwe vacht"""
    pr=[('k',(0,30,0),(0,-90,4),142,136),('b',(0,-135,14),(116,125,126)),('k',(0,-165,0),(0,-330,-26),100,64),('k',(0,-325,-26),(0,-428,-28),60,52),('b',(0,-436,-26),(62,15,56)),('b',(70,-160,-46),(56,86,72)),('b',(-70,-160,-46),(56,86,72)),('k',(0,-150,-84),(0,-345,-92),58,34),('b',(52,-205,60),(30,48,20)),('b',(-52,-205,60),(30,48,20)),('b',(0,-250,52),(46,60,20))]
    for s in(-1,1): pr+=[('k',(s*84,-80,84),(s*140,-120,128),44,46),('k',(s*140,-120,128),(s*166,-190,104),44,34),('k',(s*166,-190,104),(s*160,-236,66),30,10)]
    for s in(-1,1): pr+=[('k',(s*20,-446,-22),(s*20,-470,-22),13,13,'gat'),('k',(s*66,-392,-74),(s*84,-250,-62),6,5,'gat')]
    T=klei(pr,6.,24); c=T.reshape(-1,3).copy(); u_,inv=np.unique(c.round(2),axis=0,return_inverse=True); inv=inv.ravel(); n=np.zeros_like(u_); fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
    for j in range(3): np.add.at(n,inv.reshape(-1,3)[:,j],fn)
    n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; ri=np.exp(-((u_[:,1]+350)/52)**2)*np.clip(u_[:,2]+50,0,50)/50; vl=np.exp(-((u_[:,1]+90)/60)**2); u_=u_+n*(np.sin(u_[:,1]*.30)*3.2*ri+np.sin(u_[:,1]*.16+u_[:,2]*.03)*2.6*vl)[:,None]; T=u_[inv].reshape(-1,3,3)      # plooien in slurf en nek
    KP=App.Matrix(.74,0,0,PC-6, 0,.74,0,-6, 0,0,.74,3800, 0,0,0,1); K_=KP*App.Placement(V(0,0,0),App.Rotation(V(1,0,0),-5)).toMatrix(); M=nm4(K_); L5.m('Zwijnskop','zwijn',zetm(T,M))
    for s in(-1,1):
        for kl,r,p in(('zwijndonker',15,(s*77,-226,44)),('zwart',11,(s*83,-233,45)),('ivoor',3.2,(s*89,-241,50))): L5('Zwijnskop - ogen',kl,_tr(Part.makeSphere(r,V(*p)),K_))
kop()
# ================================================================ 4. lantaarns, uithangbord, straatlamp, leidingen
def lantaarn(i,x,zv=2830):
    F=Vak(MF*schuif(x,0,zv),G5,'Lantaarn %d - '%i); y=-335
    F('wandplaat','zwart',box(-22,22,-14,0,-20,235),Part.makeSphere(20,V(0,-8,250)),Part.makeSphere(18,V(0,-8,-36))); F('arm','zwart',box(-9,9,y-10,-10,196,214))
    def kr(y0,z0,r,s,w): t=np.linspace(0,w,34); q=np.c_[np.zeros(34),y0+s*r*(1-t/(w*1.12))*np.cos(t),z0+r*(1-t/(w*1.12))*np.sin(t)]; F.m('krulwerk','zwart',rond(q,5,7))
    q=np.array([(0,b_,c_) for b_,c_ in bez((-12,-10),(-60,20),(-190,60),(y+20,196),n=18)]); F.m('krulwerk','zwart',rond(q,8,8)); kr(-68,138,46,-1,9.5); kr(-150,154,34,1,9); kr(-218,168,24,-1,8.5); kr(-262,180,14,1,7); kr(-40,64,26,1,8)
    F('voet','zwart',Part.makeCylinder(12,40,V(0,y,200)),Part.makeCone(20,42,22,V(0,y,236)),Part.makeCylinder(42,8,V(0,y,258)),Part.makeSphere(18,V(0,y,190)),buis((0,y,190),(0,y,150),6)); n=6; r0,r1,z0,z1=62,108,266,520; h=[math.pi*(2*j+1)/n for j in range(n)]; c=lambda r,z:[(r*math.cos(t),y+r*math.sin(t),z) for t in h]
    F('brander','ijzer',Part.makeCylinder(15,70,V(0,y,266)),Part.makeCone(26,16,20,V(0,y,266))); F('gloeikous','lampglas',Part.makeCylinder(17,80,V(0,y,338)),Part.makeSphere(17,V(0,y,418))); F('glas','helderglas',veelvlak([c(r0,z0)[::-1],c(r1,z1)]+[[c(r0,z0)[j],c(r0,z0)[(j+1)%n],c(r1,z1)[(j+1)%n],c(r1,z1)[j]] for j in range(n)])); F('ribben','kopermet',*[buis(a_,b_,5.5) for a_,b_ in zip(c(r0+2,z0),c(r1+2,z1))],*[buis(c(r1+2,z1)[j],c(r1+2,z1)[(j+1)%n],6) for j in range(n)],*[buis(c(r0+2,z0)[j],c(r0+2,z0)[(j+1)%n],5) for j in range(n)])
    F.m('koperen kap','kopermet',rev((0,y,0),[(100,519),(146,522),(146,530),(118,548),(92,590),(56,622),(46,632),(46,660),(58,668),(40,688),(20,700),(14,716),(24,734),(18,752),(0,762)],28)); F.klaar()
for i,x in enumerate((2300,7860,14290,17330)): lantaarn(i+1,x)
B=Vak(MF*App.Matrix(0,-1,0,4960, 1,0,0,-575, 0,0,1,3900, 0,0,0,1),G5,'Uithangbord - '); ov=lambda a,b:shapely.affinity.scale(shapely.Point(0,0).buffer(1,quad_segs=40),a,b)     # ovaal bord haaks op de gevel; biermerk weggelaten [A: opschrift]
B('rand','loodwit',pp(ov(430,262).difference(ov(384,220)),-62,62)); B('binnenrand','luifwit',pp(ov(384,220).difference(ov(366,203)),-56,56)); B('vlak','luifgroen',pp(ov(366,203),-52,52)); t_=uu([letters('Café',0,64,92),letters('Zwijnshoofd',0,-50,98,breed=.86)]); B('opschrift','luifwit',pp(t_,-53,-52),_tr(pp(t_,-53,-52),App.Matrix(-1,0,0,0, 0,-1,0,0, 0,0,1,0, 0,0,0,1))); B('arm','ijzer',box(425,575,-14,14,-18,18),box(557,573,-55,55,-140,140)); B.klaar()
def straatlamp():
    x=17440; y=-650; L5('Straatlamp - muurplaat','voeg',box(x-60,x+60,-70,0,4240,4580)); L5.m('Straatlamp - arm','staaldonker',rond([(x,p,q) for p,q in bez((-60,4420),(-300,4380),(y-10,4150),(y-6,4360),n=16)],17,10)); L5.m('Straatlamp - beugel','staaldonker',np.concatenate([rond([(x+s*a_,y,z) for a_,z in bez((0,4340),(150,4400),(190,4560),(170,4880),n=14)],11,8) for s in(-1,1)]))
    L5.m('Straatlamp - kap','staaldonker',rev((x,y,0),[(176,4860),(190,4872),(190,4900),(168,4960),(120,5005),(100,5012),(100,5032),(60,5058),(0,5066)],32)); L5.m('Straatlamp - onderkant','voeg',rev((x,y,0),[(0,4868),(178,4862)],32)); L5.m('Straatlamp - glas','lampopaal',rev((x,y,0),[(0,4590),(38,4602),(74,4660),(98,4740),(92,4800),(70,4862)],28))
straatlamp()
L5('Leidingen','gevelwit',buis((17450,-24,-150),(17450,-24,2560),32),buis((17450,-20,2560),(17450,-20,4240),11),buis((14090,-16,3420),(5000,-16,3640),9),buis((17200,-20,3560),(17450,-20,3580),12)); L5('Leidingen - aansluitkastje','luifwit',box(17330,17405,-75,0,1880,2230)); L5('Oranje lampje','oranje',Part.makeCylinder(46,95,V(14080,0,3560),V(0,-1,0))); L5('Oranje lampje - voet','luifwit',Part.makeCylinder(52,22,V(14080,0,3560),V(0,-1,0)))
for x in(4300,8050,10020,12080): L5('Schijnwerpers','staal',box(x-55,x+55,-150,-60,3560,3630),box(x-14,x+14,-70,0,3575,3610))
L5('Regenpijp links','zink',buis((70,-58,-200),(70,-58,7650),40),buis((70,-58,7650),(70,-250,7830),40),Part.makeSphere(41,V(70,-58,7650)),*[Part.makeCylinder(46,60,V(70,-58,z)) for z in(1500,3900,6300)]); L5('Regenpijp links - voetstuk','ijzer',Part.makeCylinder(50,1500,V(70,-58,-250)))
L5.klaar()
# ================================================================ 5. dak [L,F,O]: mansarde, felszink met staande naden; links lager
def kopmuur(F,nm,kl,pr_,uf,d):
    """kopgevel: profiel (v,z) in meters, buitenkant op u = uf(v), dikte d"""
    a=[(uf(v)*1000,v*1000,z*1000) for v,z in pr_]; b=[((uf(v)+d)*1000,v*1000,z*1000) for v,z in pr_]; n=len(a); F(nm,kl,veelvlak([a,b[::-1]]+[[a[i],b[i],b[(i+1)%n],a[(i+1)%n]] for i in range(n)]))
D3=Vak(MF,G3,'Dak - ')
def fels(q0,q1,q2,q3,st=.42,dik=40,rib=26):
    """vlak q0-q1 (onder, links-rechts) en q3-q2 (boven) in m: plaat met staande naden"""
    q=[np.array(p,float)*1000 for p in(q0,q1,q2,q3)]; n_=np.cross(q[1]-q[0],q[3]-q[0]); n_/=np.linalg.norm(n_); l=[p-n_*dik for p in q]; D3('zinken platen','felszink',veelvlak([[tuple(p) for p in q],[tuple(p) for p in l[::-1]]]+[[tuple(l[i]),tuple(l[(i+1)%4]),tuple(q[(i+1)%4]),tuple(q[i])] for i in range(4)])); m=max(1,round(np.linalg.norm(q[1]-q[0])/st/1000)); R=np.random.default_rng(int(q[0][1])%97)
    for i in range(m+1):
        t=min(max(i/m,.003),.997); a,b=q[0]+(q[1]-q[0])*t,q[3]+(q[2]-q[3])*t; e=(q[1]-q[0])/np.linalg.norm(q[1]-q[0])*7; p4=[a-e,a+e,b+e,b-e]; h=n_*rib; D3('staande naden','felszink',veelvlak([[tuple(p+h) for p in p4],[tuple(p) for p in p4[::-1]]]+[[tuple(p4[j]),tuple(p4[(j+1)%4]),tuple(p4[(j+1)%4]+h),tuple(p4[j]+h)] for j in range(4)]))
VA=10.62; RK=[(-.02,8.84),(.62,10.27),(5.35,11.85),(9.95,10.30),(VA+.05,8.80)]; LK=[(-.02,8.16),(.62,9.72),(5.32,11.40),(9.95,9.86),(VA+.05,8.40)]                 # knikpunten (v,z) rechts en links
for K_,ul,ur in((LK,lambda v:wz(v)+.30,lambda v:UK-.02),(RK,lambda v:UK,lambda v:LB-.12+.02*v)):
    for (v0,z0),(v1,z1) in zip(K_,K_[1:]):
        if z1>z0: fels((ul(v0),v0,z0),(ur(v0),v0,z0),(ur(v1),v1,z1),(ul(v1),v1,z1))
        else: fels((ur(v1),v1,z1),(ul(v1),v1,z1),(ul(v0),v0,z0),(ur(v0),v0,z0))
    n_=[(ul(K_[2][0])*1000,K_[2][0]*1000,K_[2][1]*1000),(ur(K_[2][0])*1000,K_[2][0]*1000,K_[2][1]*1000)]; D3('nokkap','felszink',profiel([(n_[0][1]-150,n_[0][2]-28),(n_[0][1]-150,n_[0][2]-8),(n_[0][1],n_[0][2]+48),(n_[0][1]+150,n_[0][2]-8),(n_[0][1]+150,n_[0][2]-28),(n_[0][1],n_[0][2]+20)],n_[0][0],n_[1][0])); k_=K_[1]; D3('kniklijst','felszink',profiel([(k_[0]*1000-30,k_[1]*1000-60),(k_[0]*1000-42,k_[1]*1000-30),(k_[0]*1000-10,k_[1]*1000+42),(k_[0]*1000+60,k_[1]*1000+50),(k_[0]*1000+60,k_[1]*1000)],ul(k_[0])*1000,ur(k_[0])*1000))
ps=[(v,z+.03) for v,z in RK]+[(VA,7.6),(.0,7.6)]; kopmuur(D3,'opstand tussen beide daken','zink',ps,lambda v:UK-.03,.05)
WM=[(0,7.9),(.02,8.40),(.60,9.98),(5.30,11.66),(9.97,10.12),(VA,8.70),(VA,7.9)]; D2=Vak(MF,G2,'Westgevel - '); kopmuur(D2,'muur','gevelwit',[(0,8.0),(VA,8.0),(VA,-.5),(0,-.5)],wz,.33); T=WM[1:6]; kopmuur(D2,'afdekking','zinkdonker',[(v,z+.05) for v,z in T]+[(v,z-.02) for v,z in T[::-1]],lambda v:wz(v)+.15,.24); kopmuur(D2,'plint','plintblauw',[(.36,.4),(VA,.55),(VA,-.5),(.36,-.5)],lambda v:wz(v)-.016,.02)
kopmuur(D2,'hoekpilaster','gevelwit',[(0,7.96),(.36,7.96),(.36,.4),(0,.4)],lambda v:wz(v)-.045,.05); kopmuur(D2,'hoekpilaster - plint','plintblauw',[(-.012,.4),(.372,.4),(.372,-.5),(-.012,-.5)],lambda v:wz(v)-.06,.07)          # [F]
for nm,kl,z0,z1,u in(('kroonlijst - onderlat','okerbruin',7.90,7.95,-.07),('kroonlijst - vlak','oker',7.95,8.08,-.13),('kroonlijst - holle lijst','oker',8.08,8.12,-.19),('kroonlijst - bovenlijst','okerbruin',8.12,8.20,-.27),('kroonlijst - zink','zinkdonker',8.20,8.215,-.285)): kopmuur(D2,nm,kl,[(u-.01,z1),(VA+.02,z1),(VA+.02,z0),(u-.01,z0)],lambda v,u=u:wz(v)+u,.26-u)          # lijst loopt om de hoek; topgevel ligt ca. 25 cm terug [L,F]
D2.klaar(); cw=App.Matrix(.0789,.9969,0,0, -.9969,.0789,0,0, 0,0,1,0, 0,0,0,1); D2=Vak(MF*cw,G2,'Westgevel - '); wp=lambda v,z:(-v*1000/.9969,z*1000)
top=Polygon([wp(*q) for q in WM]); rr=shapely.Point(*wp(5.15,9.98)); D2('topgevel','gevelwit',pp(top.difference(rr.buffer(430,quad_segs=16)),200,330)); D2('rond raam - lijst','oker',pp(rr.buffer(475,quad_segs=16).difference(rr.buffer(425,quad_segs=16)),170,260)); D2('rond raam - raam','okerbruin',pp(rr.buffer(430,quad_segs=16).difference(rr.buffer(375,quad_segs=16)),225,265)); D2('rond raam - glas','glasdonker',pp(rr.buffer(380,quad_segs=16),245,249)); D2('rond raam - donker','nacht',pp(rr.buffer(428,quad_segs=16),300,304))
def gedicht():
    """muurgedicht (Jabik Veenbaas): de grote woorden in twee kleuren over elkaar. Getoond zoals het op de muur staat. Plaats teruggerekend uit een foto [F]"""
    def wl(X,Y):
        x,y=X/2.3,130+Y/2.3; t=math.radians(15.9)+math.atan((493-y)/713); z=1.33+7.7*math.tan(t); xc=398+10*(838-y)/670; return wp((xc-x)*(7.7*.962+(z-1.33)*.274)/713,z)
    def woord(t,x0,x1,yb,ya,gew='medium'):
        P_=glyf(t,'Noto Serif',gew); a=P_.bounds; h=glyf('d','Noto Serif',gew).bounds[3]; P_=P_.simplify(.35); return shapely.ops.transform(lambda x,y:tuple(np.array([wl(x0+(u-a[0])/(a[2]-a[0])*(x1-x0),yb-v/h*(yb-ya)) for u,v in zip(np.atleast_1d(x),np.atleast_1d(y))]).T),P_).buffer(0)
    M_=uu([woord('de',663,768,291,215),woord('stad',557,757,460,380),woord('spreekt',399,750,633,552)]); C_=uu([woord('va',668,770,291,215),woord('sten',553,744,460,380),woord('avond',434,738,633,552)]); D2('gedicht - magenta','magenta',pp(M_.difference(C_),-3,0)); D2('gedicht - blauw','cyaan',pp(C_.difference(M_),-3,0)); D2('gedicht - overlap','paarsblauw',pp(M_.intersection(C_),-3,0))
    l=[shapely.ops.transform(lambda x,y:tuple(np.array([wl(a,b) for a,b in zip(np.atleast_1d(x),np.atleast_1d(y))]).T),shapely.wkb.loads(str(q),hex=True)).buffer(0) for q in np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'gedicht.npz'))['w']]      # letters als vormen
    D2('gedicht - regels','inktgrijs',pp(uu(l),-2.5,0)); D2('gedicht - naam van de dichter','lichtpaars',pp(woord('Jabik Veenbaas',621,745,806,790,'normal'),-2.5,0))
import shapely.ops,shapely.wkb
gedicht(); K_=lambda v0,v1,y0,y1,z0,z1:box(-v1*1000,-v0*1000,y0,y1,z0,z1)
D2('kabelkast - onder','plintblauw',K_(1.13,1.78,-420,-20,-120,520)); D2('kabelkast - boven','luifwit',K_(1.13,1.78,-420,-20,520,1200)); D2('kabelkast - deksel','loodwit',K_(1.10,1.81,-445,0,1200,1245)); D2('kabelkast - naden','staal',K_(1.445,1.455,-423,-419,-60,1170)); D2('kabelkast - slot','staal',K_(1.66,1.70,-450,-420,560,760)); D2.klaar()
D2=Vak(MF,G2,'Oostgevel - '); kopmuur(D2,'muur','gevelwit',[(0.02,8.25),(.02,8.88),(.62,10.40),(5.35,11.98),(9.95,10.43),(VA,8.95),(VA,-.5),(.02,-.5)],lambda v:LB-.28+.022*v,.27); T=[(.02,8.88),(.62,10.40),(5.35,11.98),(9.95,10.43),(VA,8.95)]; kopmuur(D2,'afdekking','loodwit',[(v,z+.04) for v,z in T]+[(v,z) for v,z in T[::-1]],lambda v:LB-.31+.022*v,.32); D2.klaar()
def dakkapel(i,u0,u1):
    F=Vak(MF*schuif(0,40,0),G3+'/Dakkapellen','Dakkapel %d - '%i); z0,z1=8900,10250; d=1250; a,b=u0*1000,u1*1000; m=(a+b)/2; K=sbox(a,z0,b,z1); vk=[sbox(a+75,z0+330,m-30,z1-75),sbox(m+30,z0+330,b-75,z1-75)]
    F('zijwangen','leidonker',box(a,a+40,40,d,z0,z1),box(b-40,b,40,d,z0,z1)); F('zijwangen - naden','leidonker',*[box(x0_,x0_+14,y,y+12,z0,z1) for x0_ in(a-12,b-2) for y in range(230,1200,240)]); F('binnen','nacht',box(a+40,b-40,190,200,z0,z1)); F('kozijn','oker',pp(K.difference(uu(vk)),0,80)); F('kozijn - hoeklatten','oker',*[box(x-(18 if s<0 else 0),x+(18 if s>0 else 0),-14,60,z0,z1) for x,s in((a,-1),(b,1))])
    for r in vk: F('ramen','groenhout',pp(ring(r,48),14,58)); G_=r.buffer(-48,join_style=2); F('glas','glas',pp(G_,36,40)); x0,g0,x1,g1=G_.bounds; F.m('gordijnen','vitrage',gordijn(x0,x1,g0,g0+(g1-g0)*.5,31,st=20,a=3))
    F('waterslag','loodwit',profiel([(-70,z0+290),(-70,z0+296),(0,z0+330),(0,z0+290)],a-20,b+20)); F('dakrand','oker',box(a-170,b+170,-165,-125,z1+10,z1+165),box(a-170,a-130,-125,d,z1+10,z1+165),box(b+130,b+170,-125,d,z1+10,z1+165)); F('dakrand - kraal','okerbruin',box(a-185,b+185,-180,-120,z1+165,z1+190),box(a-185,a-120,-120,d,z1+165,z1+190),box(b+120,b+185,-120,d,z1+165,z1+190)); F('overstek','oker',box(a-130,b+130,-125,d,z1,z1+20)); F('dak','loodwit',box(a-130,b+130,-125,d+60,z1+130,z1+182)); F('loodslab','loodwit',box(a-90,b+90,-95,30,z0-20,z0+14)); F.klaar()
for i,(a,b) in enumerate(((6.44,7.42),(11.22,12.18),(15.06,16.02))): dakkapel(i+1,a,b)
for x,y,r,h in((6750,7950,150,850),(5780,7900,70,420)): z=(RK[2][1]-(y/1000-5.35)*.337)*1000; D3('dakdoorvoeren','zink',Part.makeCylinder(r,h,V(x,y,z-60)),Part.makeCone(r*2.,r,160,V(x,y,z-40))); D3('dakdoorvoeren - kap','zinkdonker',Part.makeCone(r*1.6,r*.3,90,V(x,y,z+h-10)),*[box(x+s*r*.8-5,x+s*r*.8+5,y-5,y+5,z+h-80,z+h) for s in(-1,1)])
D3.klaar()
# ---- achtergevel aan de binnenplaats [L: hoogte; indeling A]
A2=Vak(MF,G2,'Achtergevel - '); MA=App.Matrix(-1,0,0,LB*1000, 0,-1,0,VA*1000, 0,0,1,0, 0,0,0,1); poA=boogvak(LB*1000-PC-1240,LB*1000-PC+1240,100,2900,420); rA=[boogvak(x,x+1100,4700,6950,150) for x in(1000,3000)]; A2.M=MF*MA; rA=[boogvak(x,x+1100,4640,6760,110) for x in(1320,4330)]; rB=sbox(3810,1260,4950,3330); P=sbox(180,-500,(LB-wz(VA)-.33)*1000,8800).difference(uu([poA,rB]+rA)); OH=['oudh0','oudh1','oudh2']
A2('muur','bakvoeg',pp(P.intersection(sbox(0,-600,6040,9e3)),0,330)); A2('muur boven de tussenbouw','gevelwit',pp(P.intersection(sbox(6040,-600,3e4,9e3)),0,330)); A2('donkere ruimte','nacht',box(300,6000,335,345,4400,8000),box(3780,4990,335,345,1200,3400))
bekleed(assen(MF*MA),P.intersection(sbox(0,-500,6040,8560)).difference(uu([boogvak(x-60,x+1160,6500,6790,115,16) for x in(1320,4330)]+[sbox(3790,3330,4970,3560)])),(TINT.update(bak=OH,bk2=OH,kop=OH),RB('bak'))[1],G2+'/Metselwerk achtergevel')
for x,K in zip((1320,4330),rA):                                                                                         # donkere ramen: bovenlicht en twee draairamen, strekken erboven [F]
    I=K.buffer(-52,join_style=2); m=x+550; vk=[I.intersection(sbox(x,4600,m-30,6130)),I.intersection(sbox(m+30,4600,x+1100,6130)),I.intersection(sbox(x,6200,x+1100,9e3))]; A2('ramen','groenhout',pp(K.difference(uu(vk)),120,190)); A2('glas','glas',*[pp(v,150,154) for v in vk]); A2('rolgordijnen','vitrage',*[pp(v,162,166) for v in vk[:2]]); A2('dorpels','hardsteen',profiel([(-70,4560),(-70,4630),(130,4650),(130,4560)],x-60,x+1160)); bg=K.boundary
    n=17; A2('strekken','rood2',*[pp(shapely.affinity.translate(shapely.affinity.rotate(sbox(-31,0,31,205),(i_-(n-1)/2)*-1.6,origin=(0,0)),x-20+1140*(i_+.5)/n,6765+110*(1-((i_+.5)/n*2-1)**2)),-11,30) for i_ in range(n)])
I=rB.buffer(-62,join_style=2); A2('raam beneden - kozijn','oker',pp(rB.difference(sbox(3872,1322,4888,2560)).difference(sbox(3872,2630,4888,3268)),90,190)); A2('raam beneden - glas','glas',box(3872,4888,140,144,1322,2560),box(3872,4888,140,144,2630,3268)); A2('raam beneden - rolgordijn','vitrage',box(3872,4888,152,156,1322,2560)); A2('raam beneden - glas in lood','loodwit',*[box(3872+k*1016/6-4,3872+k*1016/6+4,136,140,2630,3268) for k in range(1,6)],*[box(3872,4888,136,140,z-4,z+4) for z in(2790,2950,3110)]); A2('raam beneden - dorpel','hardsteen',profiel([(-60,1190),(-60,1250),(110,1265),(110,1190)],3770,4990)); A2('raam beneden - strek','rood2',*[box(3795+k*65,3795+k*65+55,-11,30,3338,3545) for k in range(18)])
A2('goot','zink',profiel([(-20,8790),(-20,8830),(-160,8830),(-160,8720),(-120,8690),(-20,8690)],150,17000)); A2('kraallijst','roomwit',profiel([(0,8560),(-30,8580),(-60,8660),(-130,8688),(0,8688)],150,17000)); A2('regenpijp','zink',buis((3560,-60,450),(3560,-60,8690),42)); A2.klaar()
# ================================================================ 6. achterbouw [L,O,B]: pannendaken, toneelgebouw, torentje; gevels eenvoudig gehouden [A]
def rand(A_,B_,z0,s):
    A_,B_=np.array(A_),np.array(B_); n=np.array([-(B_-A_)[1],(B_-A_)[0]])/np.linalg.norm(B_-A_); return (s*n[0],s*n[1],z0-s*float(n@A_))
def lichaam(P0,pl_,z0):
    S=[]
    for i,p in enumerate(pl_):
        r=P0
        for j,q in enumerate(pl_):
            if j!=i: r=r.intersection(hv(p,q))
        for g in getattr(r,'geoms',[r]):
            if g.geom_type!='Polygon' or g.area<.01: continue
            c=list(shapely.geometry.polygon.orient(g).exterior.coords)[:-1]; b_=[(x*1000,y*1000,z0*1000) for x,y in c]; t_=[(x*1000,y*1000,max(z0+.01,zv(p,(x,y)))*1000) for x,y in c]; n=len(c); S.append(veelvlak([b_[::-1],t_]+[[b_[i_],b_[(i_+1)%n],t_[(i_+1)%n],t_[i_]] for i_ in range(n)]))
    return S
def pannen(P0,p,groep):
    n=V(-p[0],-p[1],1); n.normalize(); u=V(0,0,1).cross(n); u.normalize(); w=n.cross(u); TINT['pan']=['panr0','panr1','panr2']
    for g in getattr(P0,'geoms',[P0]):
        if g.geom_type!='Polygon' or g.area<.05: continue
        Q=[V(x*1000,y*1000,zv(p,(x,y))*1000) for x,y in list(g.exterior.coords)[:-1]]; o=min(Q,key=lambda k:k.z); golf((o,u,w,n),Polygon([((k-o).dot(u),(k-o).dot(w)) for k in Q]).buffer(0),groep)
wp=lambda *l:pol([W(u,v) for u,v in l]); W1,W2=(-.60,10.64),(-3.05,36.82); pW=rand(W(*W2),W(*W1),4.95,.83); pO=rand(W(10.40,15.03),W(9.20,27.33),4.55,.86); pZ=rand(W(9.2,27.33),W(19.03,28.22),4.55,.93); pN=rand(W(19.43,38.90),W(7.86,37.83),4.5,.93)
L1=wp(W1,(3.70,10.62),(2.95,17.36),(-1.23,17.34)); F1=wp((3.68,10.5),(10.3,10.5),(10.36,15.0),(6.1,15.0),(6.0,17.36),(2.93,17.36)); L2=wp((-1.23,17.34),(6.05,17.36),(6.12,14.98),(10.40,15.03),(9.20,27.33),(8.6,31.4),(-2.53,31.4)); N1=wp((5.4,27.0),(9.2,27.33),(19.03,28.22),(19.43,38.90),(8.0,37.84),(8.3,30.9),(5.2,30.7)); ST=wp((-2.44,30.4),(8.45,31.35),(7.86,37.83),(-3.05,36.82))
MG=MF*rm(math.atan2(28.22-27.33,19.03-9.2),(9.2,27.33))*schuif(0,0,520); MT=MF*rm(math.atan2(27.33-15.03,9.2-10.40),(10.40,15.03))*schuif(0,0,520); BG=[(700,3180),(3800,6300),(6900,9120)]      # MG = galerijgevel, MT = theatergevel aan de binnenplaats
TR=[(60,800),(1090,2300),(3150,5130),(5980,7350),(7750,9120),(10060,12150)]; ZR=[10,770,10,660,660,10]; tz=dict(zip([a for a,_ in TR],ZR)); to=lambda a,b,d=0:sbox(a-d,tz[a],b+d,2950+d)      # deur, raam, dubbele deur, raam, raam, dubbele deur
rg=_tr(pp(uu([to(a,b) for a,b in TR]),-60,1500),MT)
zet('Theatervleugel - muren en dakvolume',comp(lichaam(L1,[pW],-.4)+[q.cut(rg) for q in lichaam(L2,[pW,pO],-.4)]),G6,'geelvoeg')
bo=lambda a,b,d=0:Polygon([(a-d,-600),(b+d,-600),(b+d,2150)]+[((a+b)/2+((b-a)/2+d)*math.cos(t),2150+(700+d)*math.sin(t)) for t in np.linspace(0,math.pi,41)][1:-1]+[(a-d,2150)]); holte=comp([_tr(q,MG) for q in [box(420,9500,360,3300,-10,3150),pp(uu([bo(a,b) for a,b in BG]).intersection(sbox(0,-10,1e4,1e4)),-300,500)]])
zet('Noordvleugel - muren en dakvolume',comp([q.cut(holte) for q in lichaam(N1,[pZ,pN],-.4)]),G6,'geelvoeg')
ov_=.10; big=L1.union(L2).buffer(.02); gd=G6+'/Dakpannen'; zuid=N1.intersection(hv(pZ,pN)).difference(L2.intersection(hv(pZ,pO))).difference(ST); oost=L2.intersection(hv(pO,pW)).difference(N1.intersection(hv(pO,pZ))).difference(ST); west=big.intersection(hv(pW,pO)).difference(ST); noord=N1.intersection(hv(pN,pZ)).difference(ST)
westr=west.union(wp((W1[0]-ov_,W1[1]),W1,(-1.23,17.34),(-2.44,30.3),(-2.44-ov_,30.3),(-1.23-ov_,17.34))); [pannen(g.buffer(-.004),p,gd) for g,p in((westr,pW),(oost,pO),(zuid,pZ),(noord,pN))]
def nok(p,q,u,v,u2,v2):                                                                                                 # noklijn van twee vlakken op twee plaatsen
    r=[]
    for a_,b_ in((u,v),(u2,v2)):
        n=np.array([p[0]-q[0],p[1]-q[1]]); x=np.array(W(a_,b_)); t=(q[2]-p[2]-n@x)/(n@n); x=x+n*t; r.append((*x,zv(p,x)+.085))
    return vorst(*r)
TINT['pan']=['panr0','panr1','panr2']; zet('Pannendaken - nokvorsten',comp(nok(pW,pO,4.1,17.4,3.2,30.2)+nok(pZ,pN,8.6,33.2,19.2,33.6)),G6,'nokspecie')
E6=Vak(MF,G6,''); M6=App.Matrix(); 
def vol(nm,kl,P_,z0,z1): zet(nm,comp([Part.Face([Part.makePolygon([V(x*1000,y*1000,z0*1000) for x,y in q.coords]) for q in[g.exterior]+list(g.interiors)]).extrude(V(0,0,(z1-z0)*1000)) for g in getattr(P_,'geoms',[P_]) if g.area>.01]),G6,kl)
vol('Tussenbouw - muren','gevelwit',F1,-.4,7.42); vol('Tussenbouw - plat dak','dakleer',F1.buffer(-.05),7.42,7.50); vol('Tussenbouw - dakrand','loodwit',ring(wp((3.68,10.65),(10.3,10.65),(10.36,15.0),(6.1,15.0),(6.0,17.36),(2.93,17.36)),.14),7.42,7.62); vol('Toneelgebouw - muren','roodvoeg',ST,-.4,9.98); vol('Toneelgebouw - plat dak','dakgrijs',ST.buffer(-.1),9.85,9.90); vol('Toneelgebouw - opstand','roodvoeg',ring(ST,.24),9.90,10.06); vol('Toneelgebouw - dakrand','zinkdonker',ring(ST.buffer(.03,join_style=2),.30),10.06,10.09)
E6('Tussenbouw - witte opstand','gevelwit',box(6050,9620,14700,15020,6800,8420)); E6('Tussenbouw - witte opstand afdekking','loodwit',box(6010,9660,14660,15060,8420,8465)); E6('Tussenbouw - ventilatiepijpen','zink',*[Part.makeCylinder(120,520,V(x,14860,8440)) for x in(6700,7450,8200,8950)]); E6('Tussenbouw - ventilatiepijpen binnenkant','nacht',*[Part.makeCylinder(95,4,V(x,14860,8958)) for x in(6700,7450,8200,8950)])
for i,(x,y,b,d,h) in enumerate(((3550,13500,900,1100,900),(3650,15300,1100,800,1100),(4950,16300,700,1200,700))): E6('Installaties - kasten','staal',box(x,x+b,y,y+d,7620,7620+h)); E6('Installaties - roosters','ijzer',*[box(x+60,x+b-60,y-8,y,7680+k*52,7706+k*52) for k in range(int((h-120)/52))]); E6('Installaties - ventilatoren','staaldonker',Part.makeCylinder(min(b,d)*.36,60,V(x+b/2,y+d/2,7620+h))); E6('Installaties - poten','ijzer',*[box(x+p,x+p+60,y+40,y+d-40,7490,7620) for p in(80,b-140)])
E6('Installaties - kanalen','zink',buis((4100,14600,7850),(4100,15300,7850),160),buis((4750,15700,7900),(5300,16300,7900),130))
# ---- torentje: achtkant met ramen rondom en een spits [L,O,B]
tc=(10.68,13.2); O8=lambda R,z,a0=.3927:[(tc[0]*1000+R*math.cos(a0+i*math.pi/4),tc[1]*1000+R*math.sin(a0+i*math.pi/4),z) for i in range(8)]
def acht(R0,z0,R1,z1): a,b=O8(R0,z0),O8(R1,z1); return veelvlak([a[::-1],b]+[[a[i],a[(i+1)%8],b[(i+1)%8],b[i]] for i in range(8)])
def stenen(M,P_,tint,groep): TINT['bak']=TINT['bk2']=TINT['kop']=tint; bekleed(assen(M),P_,RB('bak'),groep)
GT=['geelb0','geelb1','geelb2']; RS,RL,RD=1600,1710,1890; aps,sbs=RS*math.cos(math.pi/8),RS*math.sin(math.pi/8); apl,sbl=RL*math.cos(math.pi/8),RL*math.sin(math.pi/8)
MV=lambda i,ap:MF*App.Matrix(math.cos(i*math.pi/4+math.pi/2),-math.sin(i*math.pi/4+math.pi/2),0,tc[0]*1000, math.sin(i*math.pi/4+math.pi/2),math.cos(i*math.pi/4+math.pi/2),0,tc[1]*1000, 0,0,1,0, 0,0,0,1)*schuif(0,-ap,0)
TW={0:[(-280,460,2790,3830),(-280,460,8390,9440)],2:[(-520,220,5830,6830)]}; TB=(2775,3795,5815,6835,8385,9425); tlaag={0:-400,1:-400,2:-400,7:-400,3:4400}      # raampjes volgen de wenteltrap; rode banden op boven- en onderkant van de raampjes [F]
rmp=[_tr(box(a-6,b+6,-60,240,z0-6,z1+6),MV(i,aps)) for i,l in TW.items() for a,b,z0,z1 in l]; E6.M=App.Matrix(); zet('Toren - kern',_tr(acht(RS-6,-400,RS-6,10960),MF).cut(comp(rmp)),G6,'geelvoeg'); E6.M=MF
E6('Toren - plint','hardsteen',acht(1700,-400,1700,1120),acht(1715,1120,RS+4,1215)); E6('Toren - lantaarnvloer','zinkdonker',acht(RS+10,10900,RL+45,11000),acht(RL+45,11000,RL+45,11060)); E6('Toren - binnen','roomwit',acht(420,11060,420,12640)); E6('Toren - lantaarnplafond','roomwit',acht(RL-60,12640,RL-60,12660))
for i in range(8):
    Mt=MV(i,aps); T_v=Vak(Mt,G6,'Toren vlak %d - '%(i+1)); z0=tlaag.get(i,7300); L=TW.get(i,[]); vl=sbox(-sbs+1,max(z0,1215) if z0<0 else z0,sbs-1,10900); gat=uu([sbox(a,q0,b,q1).union(sbox(a-50,q1-2,b+50,q1+222)) for a,b,q0,q1 in L]+[sbox(-2e3,z,2e3,z+62) for z in TB])
    stenen(Mt,vl.difference(gat),GT,G6+'/Metselwerk toren'); T_v('kantstenen','geelb1',*[])
    for z in TB:
        if z<z0: continue
        x=-sbs+4
        for k in range(7):
            x1=min(x+172,sbs-4)
            if not any(a-60<x1 and x<b+60 and q0-10<z+62 and z<q1+220 for a,b,q0,q1 in L): T_v('rode banden','rood%d'%((k+i)%3),box(x,x1-8,-11,20,z+4,z+56))
            x=x1
            if x>=sbs-6: break
    for a,b,q0,q1 in L:
        n=12; w=(b-a+100)/n; K=sbox(a,q0,b,q1); r=K.buffer(-70,join_style=2); T_v('rollagen','rood1',*[box(a-50+k*w+4,a-50+(k+1)*w-4,-11,30,q1+4,q1+216) for k in range(n)]); T_v('raampjes - kozijn','kozijnwit',pp(ring(K,70),-26,70)); T_v('raampjes - glas','glas',pp(r,20,24)); T_v('raampjes - ruimte erachter','nacht',pp(K,150,156)); T_v('raampjes - dorpel','kozijnwit',profiel([(-90,q0-62),(-90,q0-10),(40,q0+4),(40,q0-62)],a-45,b+45))
    T_v.klaar(); F=Vak(MV(i,apl),G6,'Toren lantaarn %d - '%(i+1)); K=sbox(-sbl+2,11060,sbl-2,12660); vk=[sbox(-sbl+80,11150,-38,12560),sbox(38,11150,sbl-80,12560)]; F('kozijn','kozijnwit',pp(K.difference(uu(vk)),0,95)); F('glas','glas',*[pp(v,40,45) for v in vk]); F('onderdorpel','kozijnwit',box(-sbl-14,sbl+14,-34,20,11060,11110)); F('kroonlijst','kozijnwit',box(-sbl-10,sbl+10,-26,40,12640,12840),box(-sbl-34,sbl+34,-84,40,12770,12840)); F.klaar()
E6('Toren - dak','leidonker',acht(RD,12840,RD,12875),acht(RD-8,12875,45,15370)); a,b=O8(RD-6,12885),O8(48,15375); E6('Toren - hoekkepers','zinkdonker',*[buis(p,q,24) for p,q in zip(a,b)]); E6('Toren - dakrand','zinkdonker',*[buis(a[i],a[(i+1)%8],22) for i in range(8)])
for r in range(1,12):                                                                                                  # leien: lagen als dunne ribben
    t=r/12; q=O8((RD-8)*(1-t)+45*t+4,12875+(15370-12875)*t); E6('Toren - leilagen','zinkdonker',*[buis(q[i],q[(i+1)%8],5) for i in range(8)])
X_,Y_=tc[0]*1000,tc[1]*1000; E6.m('Toren - bol','goud',rev((X_,Y_,15360),[(60,0),(52,40),(90,70),(140,130),(158,210),(140,290),(90,345),(40,370),(28,420),(28,560)],28))
pr=[('k',(0,20,-60),(0,75,190),95,205),('b',(0,60,270),(165,270,235)),('b',(0,170,250),(150,230,230)),('b',(0,-70,275),(130,190,170)),('k',(0,-110,275),(0,-390,248),120,62),('k',(0,-385,250),(0,-425,246),66,60),('k',(0,-150,190),(0,-340,186),60,30),('k',(70,40,440),(105,95,590),52,14),('k',(-70,40,440),(-105,95,590),52,14),('k',(52,-300,130),(82,-345,235),17,5),('k',(-52,-300,130),(-82,-345,235),17,5)]
E6.m('Toren - vergulde zwijnskop','goud',zetm(klei(pr,9.,20),nm4(App.Matrix(1,0,0,X_, 0,1,0,Y_, 0,0,1,15960, 0,0,0,1))))
# ---- glazen tussenstuk tussen voorhuis en toren [F]
vol('Tussenstuk - bouwdeel','gevelwit',wp((10.0,10.55),(11.30,10.55),(11.30,12.2),(10.0,12.6)),-.4,9.74); vol('Tussenstuk - dak','zink',wp((9.95,10.5),(11.52,10.5),(11.52,12.2),(9.95,12.65)),9.74,9.86)
TS=Vak(MF*App.Matrix(0,-1,0,11450, 1,0,0,0, 0,0,1,0, 0,0,0,1),G6,'Tussenstuk - '); K=sbox(10560,520,12050,9740); oL=[(600,2960),(3010,3750),(4680,6150),(6200,6810),(7480,8090),(8140,9420)]; TS('kozijn','kozijnwit',pp(K.difference(uu([sbox(10700,a,11560,b) for a,b in oL])),0,150)); TS('ruimte erachter','nacht',box(10600,12000,140,146,560,9700)); TS('glas','glas',*[box(10700,11560,60,64,a,b) for a,b in oL[1:]]); TS('ramen','zaaldeur',*[pp(ring(sbox(10700,a,11560,b),48),40,80) for a,b in oL[1:]])
g=sbox(10800,1290,11460,2850); TS('deur','zaaldeur',pp(sbox(10704,604,11556,2956).difference(g),40,90)); TS('deur - glas','glas',pp(g,62,66)); TS('deur - witte biezen','kozijnwit',pp(ring(g.buffer(9,join_style=2),16),34,41),pp(ring(sbox(10815,770,11445,1150),16),34,41)); TS('deur - kruk','ijzer',buis((11505,40,1620),(11505,-8,1620),9),buis((11505,-8,1620),(11390,-8,1620),9)); TS('lamp','zink',box(11080,11180,-120,0,7180,7260)); TS.klaar()
# ---- zinken wand en brandmuurtje op het zaaldak [F]
E6('Zinkwand - platen','zink',box(6050,10150,14985,15025,4600,8080)); E6('Zinkwand - felsen','zinkdonker',*[box(x-6,x+6,15025,15050,4600,8080) for x in range(6250,10100,430)]); E6('Zinkwand - afdekking','zinkdonker',box(6030,10170,14960,15060,8080,8110))
pOh=(pO[0],pO[1],pO[2]+.40); zO=lambda u,v=17.42:zv(pO,W(u,v))*1000; zet('Brandmuurtje - kern',comp(lichaam(wp((5.4,17.24),(10.22,17.24),(10.22,17.58),(5.4,17.58)),[pOh],3.)),G6,'geelvoeg')
for sg,vv_ in((1,17.24),(-1,17.58)): stenen(MF*(schuif(0,vv_*1000,0) if sg>0 else App.Matrix(-1,0,0,0, 0,-1,0,vv_*1000, 0,0,1,0, 0,0,0,1)),Polygon([(sg*5400,zO(5.4)-20),(sg*10220,zO(10.22)-20),(sg*10220,zO(10.22)+390),(sg*5400,zO(5.4)+390)]),GT,G6+'/Metselwerk brandmuurtje')
E6('Brandmuurtje - dekstenen','hardsteen',staaf((5400,17410,zO(5.4)+430),(10240,17410,zO(10.22)+425),430,60)); E6('Brandmuurtje - schouder','rood1',*[box(10080+j*4,10500-j*4,17225,17595,3760+j*66,3760+j*66+56) for j in range(17)]); E6('Brandmuurtje - schouder voeg','bakvoeg',box(10100,10480,17240,17580,3760,4880)); E6('Brandmuurtje - schouder deksteen','hardsteen',box(10040,10540,17190,17630,4880,4940))
z_=zO(5.2); E6('Brandmuurtje - schoorsteen','rood1',*[box(4950+(j%2)*6,5450-(j%2)*6,17200,17620,z_+j*66,z_+j*66+56) for j in range(17)]); E6('Brandmuurtje - schoorsteen voeg','bakvoeg',box(4970,5430,17220,17600,z_-300,z_+1120)); E6('Brandmuurtje - schoorsteen deksteen','hardsteen',box(4900,5500,17150,17670,z_+1120,z_+1180))
SP=(2260,2885); GB,RB_,DB=['geelb0','geelb1','geelb2'],['rood0','rood1','rood2'],['kerk0','kerk1','kerk2']; gb=G6+'/Metselwerk'
stenen(MT,sbox(-330,-300,12340,3880).difference(uu([to(a,b).union(sbox(a-60,2940,b+60,3204)) for a,b in TR]+[sbox(-330,z,12340,z+62) for z in SP])),GB,gb); stenen(MG,sbox(0,-300,9860,3880).difference(uu([bo(a,b,235) for a,b in BG]+[sbox(a_-245 if i else 380,1960,b_,2150) for i,(a_,b_) in enumerate(((0,BG[0][0]),(BG[0][1],BG[1][0]),(BG[1][1],BG[2][0]),(BG[2][1],9400)))]).difference(uu([bo(a,b,235).intersection(sbox(0,-600,1e5,1960)) for a,b in BG])).union(uu([bo(a,b) for a,b in BG]))),GB,gb)
AG=Vak(MG,G6,'Galerij - '); AT=Vak(MT,G6,'Theatergevel - ')
def toneel():
    """opgetrokken toneelgebouw: rode baksteen met drie banden van staande stenen, loodslabbe langs de pannen [F]"""
    h=[(-2.44,30.4),(8.45,31.35),(7.86,37.83),(-3.05,36.82)]; TK=['tkbak0','tkbak1','tkbak2']; BZ=((8480,8580),(8600,8810),(8830,8930)); t={0:[],1:[]}; ld=[]
    def dakz(w):
        P_=shapely.Point(*w); r=[]
        if big.buffer(.3).contains(P_): r.append(min(zv(pO,w),zv(pW,w)))
        if N1.buffer(.3).contains(P_): r.append(min(zv(pZ,w),zv(pN,w)))
        return max(r) if r else None
    for a,b in zip(h,h[1:]+h[:1]):
        L=math.dist(a,b)*1000; an=math.atan2(b[1]-a[1],b[0]-a[0]); M=MF*rm(an,a); stenen(M,sbox(0,-300 if a[0]<0 or a[0]>8 else 3500,L,10050).difference(uu([sbox(-1,z0,L+1,z1) for z0,z1 in BZ])),TK,G6+'/Metselwerk toneelgebouw')
        F=Vak(M,G6,'Toneelgebouw zijde %d - '%(1+h.index(a))); 
        for j,(z0,z1) in enumerate(BZ):
            n=int(L/66); q=[[],[]]
            for i in range(n): x=i*L/n; q[(i*5+j)%2].append(box(x+5,x+L/n-5,-13 if j==1 else -9,20,z0+4,z1-4))
            for k in(0,1): F('banden %d'%(k+1),'tkband%d'%k,*q[k])
        o=[]; N_=60; u_=np.array(((b[1]-a[1]),-(b[0]-a[0])))/math.dist(a,b)
        for i in range(N_+1):
            v=np.array(a)+(np.array(b)-np.array(a))*i/N_+u_*.06; o.append(dakz(W(*v)))
        for i in range(N_):
            if o[i] and o[i+1] and max(o[i],o[i+1])<9.6: ld.append((M,Polygon([(i*L/N_,o[i]*1000-40),((i+1)*L/N_,o[i+1]*1000-40),((i+1)*L/N_,o[i+1]*1000+190),(i*L/N_,o[i]*1000+190)])))
        F('loodslabbe','loodgrijs',*[pp(P_,-24,-10) for M_,P_ in ld if M_ is M]) if any(M_ is M for M_,_ in ld) else None; F.klaar()
toneel()
DP=Vak(App.Matrix(),G6,'Dakpijpen - ')
for i,(x,d,r,h_) in enumerate(((6050,2750,70,430),(6560,2900,82,820))):                                                    # twee keramische pijpen op het dak van de galerij [F]
    q=MG.multVec(V(x,d,0)); z=zv(pZ,(q.x/1000,q.y/1000))*1000; P=lambda k:V(q.x,q.y,z+k); DP('pijpen','terracotta',Part.makeCylinder(r,h_,P(-40)),Part.makeCylinder(r+16,46,P(h_*.55)),Part.makeCylinder(r+18,52,P(h_-70)),Part.makeCone(r+10,r*.5,60,P(h_-20))); DP('lood','loodgrijs',Part.makeCone(r*2.3,r+6,120,P(-60)))
DP.klaar()
for a,b in BG:                                                                                                        # rode rollagen, een voor een gemetseld
    c_=(a+b)/2; h_=(b-a)/2; n=round(math.pi*(h_+700)/2/78); tt=np.linspace(0,math.pi,n+1); E=lambda t,d:(c_+(h_+d)*math.cos(t),2150+(700+d)*math.sin(t)); AG('rollagen - voeg','geelvoeg',pp(bo(a,b,228).difference(bo(a,b)).intersection(sbox(0,2150,1e5,1e4)),-3,330))
    for i,(t0,t1) in enumerate(zip(tt,tt[1:])): g_=(t1-t0)*.07; AG('rollagen','rood%d'%(i*7%3),pp(Polygon([E(t0+g_,3),E(t1-g_,3),E(t1-g_,114),E(t0+g_,114)]),-11,330),pp(Polygon([E(t0+g_,122),E(t1-g_,122),E(t1-g_,228),E(t0+g_,228)]),-11,60))
PI=[(0,BG[0][0]),(BG[0][1],BG[1][0]),(BG[1][1],BG[2][0]),(BG[2][1],9560)]
for a,b in PI: AG('kapitelen','hardsteen',box(max(a-34,2),b+34,-40,400,1960,2150)); AG('plinten','hardsteen',box(max(a-14,2),b+14,-22,380,-250,170))
KR=[2750,5850,8900]; lg=lambda x:sbox(x-560,70,x+560,1190); hg=lambda x:sbox(x-560,2420,x+560,3095); stenen(MG*schuif(0,3290,0),sbox(430,0,9490,3140).difference(uu([sbox(500,0,1500,2250)]+[lg(x).union(sbox(x-600,1190,x+600,1400)) for x in KR]+[hg(x).union(sbox(x-600,2350,x+600,2421)) for x in KR[1:]])),GB,gb); AG('achterwand - voeg','geelvoeg',box(430,9490,3298,3310,0,3140)); AG('zijwanden','geelvoeg',box(405,425,360,3300,0,3150)); AG('plafond','roomwit',box(400,9520,355,3310,3100,3140)); AG('vloer','trottoir',box(420,9500,360,3300,-30,12))
for x in KR:                                                                                                            # lage witte ramen met rode strekken; daarboven creme panelen op een stenen dorpel [F]
    vk=[sbox(x-450,250,x-45,1090),sbox(x+45,250,x+450,1090)]; AG('achterwand - lage ramen','kozijnwit',pp(lg(x).difference(uu(vk)),3240,3300),box(x-590,x+590,3200,3300,30,75)); AG('achterwand - lage ruiten','glasdonker',*[pp(v,3270,3276) for v in vk]); AG('achterwand - ruimte','nacht',box(x-560,x+560,3296,3299,70,1190)); AG('achterwand - strekken','rood1',*[box(x-600+k*66.6+5,x-600+(k+1)*66.6-5,3278,3300,1196,1396) for k in range(18)])
for x in KR[1:]: AG('achterwand - panelen','paneelcreme',pp(hg(x),3262,3300),*[box(x-560+k*140-3,x-560+k*140+3,3256,3262,2420,3095) for k in range(1,8)]); AG('achterwand - paneeldorpels','hardsteen',box(x-620,x+620,3215,3300,2352,2420))
AG('theaterdeur - kozijn','roomwit',pp(ring(sbox(500,0,1500,2250),70),3260,3300),box(965,1035,3260,3300,70,2180)); AG('theaterdeur - glas','glas',box(570,1430,3284,3290,70,2180))
AG.m('luifel - doek','luifelrood',(lambda q:[(q[0],q[1],q[2]),(q[0],q[2],q[3]),(q[3],q[2],q[4]),(q[3],q[4],q[5])])([(3700,-20,2900),(6400,-20,2900),(6400,-760,2560),(3700,-760,2560),(6400,-775,2370),(3700,-775,2370)])); AG('luifel - kast','staaldonker',box(3690,6410,-90,-10,2890,2990),buis((3690,-760,2556),(6410,-760,2556),18),*[buis((x,-30,2480),(x,-755,2550),13) for x in(3740,6360)])
for i,x in enumerate((3490,6600)):
    AG.m('lantaarns - glas','lampglas',rev((x,-330,0),[(62,2905),(105,3170)],6)); AG.m('lantaarns - kap','kopermet',rev((x,-330,0),[(98,3168),(140,3172),(138,3182),(80,3245),(46,3280),(50,3300),(20,3330),(0,3375)],24)); AG('lantaarns - arm','lantgroen',Part.makeCylinder(52,14,V(x,-330,2892)),box(x-11,x+11,-330,0,2800,2822),box(x-24,x+24,-14,0,2650,2920),buis((x,-330,2811),(x,-330,2892),13),buis((x,-250,2811),(x,-12,2670),9)); R=np.random.default_rng(i); z_=2350
    AG.m('hangmanden','lantgroen',rev((x,-230,0),[(0,z_-190),(70,z_-190),(105,z_)],16)); AG('hangmanden - haak','ijzer',buis((x,0,z_+330),(x,-230,z_+330),6),*[buis((x+a_,-230,z_),(x,-230,z_+330),2.5) for a_ in(-95,95)]); o=np.c_[x+R.normal(0,95,420),-230+R.normal(0,85,420),z_+20+R.normal(0,55,420)]; d=R.normal(size=(420,3))*32; e=R.normal(size=(420,3))*22; AG.m('hangmanden - groen','blad',np.stack([o,o+d,o+e],1)); AG.m('hangmanden - bloemen','gwit',np.stack([o[:90]+[0,-20,30],o[:90]+[0,-20,30]+d[:90]*.5,o[:90]+[0,-20,30]+e[:90]*.6],1))
for a,b in TR:                                                                                                        # donkere deuren en ramen met witte biezen in witte kozijnen, rechte rode rollaag
    K=to(a,b); zo=tz[a]; dr=zo<50; n=round((b-a+120)/63); st=(b-a+120)/n; m=(a+b)/2; AT('neggen','geelvoeg',pp(K.buffer(12,join_style=2).difference(K),0,60)); AT('rollagen - voeg','geelvoeg',box(a-60,b+60,-3,20,2950,3204))
    for i in range(n): x=a-60+i*st; AT('rollagen','rood%d'%(i*7%3),box(x+5,x+st-5,-11,20,2956,3200))
    AT('kozijnen','kozijnwit',pp(K.difference(sbox(a+58,zo+(0 if dr else 50),b-58,2892)),-16,60)); AT('dorpels','hardsteen' if dr else 'kozijnwit',box(a-20,b+20,-70,110,-60,12) if dr else profiel([(-75,zo-70),(-75,zo-10),(60,zo+4),(60,zo-70)],a-50,b+50))
    AT('zaal erachter','zwart',box(a+1,a+8,61,1495,zo+2,2945),box(b-8,b-1,61,1495,zo+2,2945),box(a+8,b-8,1488,1495,zo+2,2945),box(a+8,b-8,61,1488,2938,2945)); AT('zaal - vloer','hout',box(a+1,b-1,60,1495,zo+1,zo+10))
    for x0,x1,s in(((a+62,b-62,1),) if b-a<900 else ((a+62,m-3,1),(m+3,b-62,-1))):
        z0,z1=zo+(12 if dr else 54),2888; r=92; g=sbox(x0+r,(z0+690) if dr else z0+r,x1-r,z1-r); q=[g]+([sbox(x0+r+20,z0+170,x1-r-20,z0+560)] if dr else [])
        AT('deuren en ramen','zaaldeur',pp(sbox(x0,z0,x1,z1).difference(g),6,52)); AT('deuren en ramen - witte biezen','kozijnwit',*[pp(ring(w.buffer(9 if w is g else 0,join_style=2),16),1,7) for w in q]); AT('glas','glas',pp(g,27,33)); xk=x1-44 if s>0 else x0+44
        if dr: AT('deuren - kruk','ijzer',buis((xk,6,1060),(xk,-40,1060),9),buis((xk,-40,1060),(xk-s*120,-40,1060),9),box(xk-18,xk+18,0,6,940,1130))
        if b-a>900:                                                                                                  # luiken met rood-witte zandlopers, opengeklapt naar binnen langs de dagkant [F: dicht op foto's van een voorstelling]
            w_=x1-x0-20; h=x0-46 if s>0 else x1+46; LU=Vak(MT*App.Matrix(0,s,0,h+(0 if s>0 else 0), 1,0,0,70, 0,0,1,0, 0,0,0,1),G6,'Zaalluik %d - '%(1+TR.index((a,b))*2+(s<0))); q2=sbox(70,z0+70,w_-70,z1-70); u0,v0,u1,v1=q2.bounds; c,w=(u0+u1)/2,(v0+v1)/2; ro=uu([Polygon([(u0,v1),(u1,v1),(c,w)]),Polygon([(u0,v0),(u1,v0),(c,w)])]); LU('raamwerk','antraciet',pp(sbox(0,z0+4,w_,z1-4).difference(q2),0,34)); LU('zandlopers rood','gordijnrood',pp(ro.intersection(q2),6,28)); LU('zandlopers wit','kozijnwit',pp(q2.difference(ro),6,28)); LU.klaar()
AT('plint','zandlicht',*[box(a+4,b-4,-20,30,-250,340) for a,b in zip([-330]+[b+20 for _,b in TR],[a-20 for a,_ in TR]+[12340]) if b-a>60])
for z in SP:                                                                                                          # rode speklagen
    x=-320.
    while x<12300:
        e=min(x+206,12300)
        for a,b in TR:
            if x<b+70 and e>a-70: e=a-14 if x<a-70 else x
        if e-x>60 and not any(a-14<x<b+14 for a,b in TR): AT('speklagen','rood%d'%(int(x)//216%3),box(x,e,-11,20,z+5,z+57))
        x+=216 if not any(a-230<x<b+14 for a,b in TR) else 54
    AT('speklagen - voeg','geelvoeg',*[box(a,b,-3,20,z,z+62) for a,b in zip([-330]+[b for _,b in TR],[a for a,_ in TR]+[12340])])
for F,L in((AT,12340),(AG,9860)): F('goot','zinkdonker',profiel([(0,3990),(-20,4010),(-160,4010),(-160,3900),(-120,3870),(0,3870)],0,L)); F('gootbeugels','zinkdonker',*[box(x-12,x+12,-168,0,3862,3872) for x in range(300,L,620)])
AG('regenpijp','zink',buis((9800,-60,-50),(9800,-60,3880),42),*[Part.makeCylinder(48,50,V(9800,-60,z)) for z in(900,2500)]); AT('regenpijp','zink',buis((2960,-60,-50),(2960,-60,3880),42),buis((12230,-60,-50),(12230,-60,3880),42)); AG.klaar(); AT.klaar()
stenen(MF*rm(math.atan2(-(36.82-10.64),2.45),(-3.05,36.82)),sbox(0,-300,26250,4850),GB,G6+'/Metselwerk steeg')                                 # steenzijde aan de steeg: zelfde steen aangenomen [A]
# ---- lichtslingers boven de binnenplaats [F]
LS=Vak(MF,G6,'Lichtslingers - ')
for (a,b),(c_,d_) in(((10.5,16.0),(18.7,18.5)),((10.2,19.5),(18.8,17.5)),((9.9,22.),(18.8,22.5)),((9.6,25.),(18.9,20.5)),((12.,27.3),(18.9,25.5))):
    n=26; t=np.linspace(0,1,n+1); q=np.c_[(a+(c_-a)*t)*1000,(b+(d_-b)*t)*1000,(4.25+(3.35-4.25)*t-.55*4*t*(1-t))*1000]; LS.m('draad','zwart',rond(q,6,5)); LS('fittingen','zwart',*[Part.makeCylinder(15,50,V(*(q[i]-[0,0,55]))) for i in range(2,n,3)]); LS('lampen','lampglas',*[Part.makeSphere(33,V(*(q[i]-[0,0,82]))) for i in range(2,n,3)])
LS.klaar()
# ---- tuinmuur, met pannen afgedekt, tafels en parasols op de binnenplaats [O]
mu=MF*rm(math.radians(-92.),(19.06,28.09)); T6=Vak(mu,G6,'Tuinmuur - '); rz=Polygon([(0,300),(0,1560),(2300,1560),(2300,1680),(6100,1680),(6100,1500),(9400,1500),(9400,1620),(12700,1620),(12700,300)]); stenen(mu,rz,['roodo0','roodo1','roodo2'],G6+'/Tuinmuur'); stenen(mu,sbox(0,300,12700,2950).difference(rz),['oud0','oud1','oud2'],G6+'/Tuinmuur'); T6('kern','bakvoeg',box(0,12700,0,220,-400,2950)); TM=[]
for i in range(58):                                                                                                    # een rij golfpannen, schuin naar de binnenplaats
    x=i*220.; r_=np.array([(x+220*k/8,46*math.sin(2*math.pi*k/8)) for k in range(9)]); y0,z0,y1,z1=-95,2968,300,3130
    for (a_,p_),(b_,q_) in zip(r_,r_[1:]): A1,B1,C1,D1=(a_,y0,z0+p_),(b_,y0,z0+q_),(b_,y1,z1+q_),(a_,y1,z1+p_); TM+=[(A1,B1,C1),(A1,C1,D1),((a_,y0,z0+p_-18),(b_,y0,z0+q_-18),B1),((a_,y0,z0+p_-18),B1,A1)]
T6.m('pannen','panr',TM); T6('mortel onder de pannen','geelvoeg',profiel([(0,2940),(-30,2955),(230,3065),(230,2940)],0,12700)); T6.klaar()
def erfz():
    g=ndimage.gaussian_filter(lok.vol(lok.T)-lok.N,3.); return lambda X,Y:ndimage.map_coordinates(g,[(lok.h-lok.O[1]-np.asarray(Y))*2-.5,(np.asarray(X)+lok.O[0]-lok.a)*2-.5],order=1,mode='nearest')
GZ=erfz(); gz=lambda p:float(GZ([p[0]],[p[1]])[0])*1000-30; HF=.52                                                        # binnenplaats ligt ca. een halve meter hoger dan de straat [L]
def parasol(i,u,v,R):
    F=Vak(MF*schuif(u*1000,v*1000,HF*1000),G6,'Parasol %d - '%i); t=[]; a=[k*math.pi/4+.2 for k in range(9)]; top=(0,0,3350); z=lambda r:3350-900*(r/R)**.92
    F('mast','hout',Part.makeCylinder(34,3380,V(0,0,0)),Part.makeSphere(48,V(0,0,3400))); F('voet','hardsteen',box(-420,420,-420,420,0,90)); rr=np.linspace(0,R,7)*1000
    for p,q in zip(a,a[1:]):
        for r0,r1 in zip(rr,rr[1:]):
            f=lambda r,h,s=0.:(r*math.cos(h),r*math.sin(h),z(r/1000)-s*70*(r/R/1000)); m=(p+q)/2; k=math.cos(math.pi/8); pts=lambda r:[f(r,p),(r*k*math.cos(m),r*k*math.sin(m),z(r/1000)-55*(r/R/1000)),f(r,q)]; A_,B_=pts(r0),pts(r1)
            for j in(0,1): t+=[(A_[j],B_[j],B_[j+1]),(A_[j],B_[j+1],A_[j+1])]
        e0,e1=(R*1000*math.cos(p),R*1000*math.sin(p),z(R)),(R*1000*math.cos(q),R*1000*math.sin(q),z(R)); t+=[(e0,(*e0[:2],e0[2]-190),(*e1[:2],e1[2]-190)),(e0,(*e1[:2],e1[2]-190),e1)]; F('baleinen','hout',buis((0,0,2300),((R*550)*math.cos(p),(R*550)*math.sin(p),z(R*.55)-30),12),buis((0,0,3300),(R*980*math.cos(p),R*980*math.sin(p),z(R*.98)-16),11))
    F.m('doek','parasolgroen',t); F.klaar()
parasol(2,15.0,18.0,1.95)
PD=Vak(MF*schuif(18350,21800,HF*1000),G6,'Parasol ingeklapt - '); PD('mast','hout',Part.makeCylinder(34,3380,V(0,0,0)),Part.makeSphere(48,V(0,0,3400))); PD('voet','hardsteen',box(-420,420,-420,420,0,90)); a_=np.linspace(0,2*math.pi,49); pz=[(40,3340),(95,3000),(150,2300),(165,1700),(130,1420),(175,1150)]; q=np.array([[((r+r*.22*math.cos(8*t))*math.cos(t),(r+r*.22*math.cos(8*t))*math.sin(t),z) for t in a_] for r,z in pz]); A_,B_,C_,D_=q[:-1,:-1],q[:-1,1:],q[1:,1:],q[1:,:-1]; PD.m('doek','parasolgroen',np.concatenate([np.stack([A_,B_,C_],2).reshape(-1,3,3),np.stack([A_,C_,D_],2).reshape(-1,3,3)])); PD('band','zwart',Part.makeCylinder(150,28,V(0,0,1410))); PD.klaar()
def picknick(i,u,v,a): F=Vak(MF*rm(a,(u,v))*schuif(0,0,HF*1000),G6,'Picknicktafel %d - '%i); F('blad','houtlat',*[box(-900,900,y,y+130,720,760) for y in(-355,-215,-70,75,220)]); F('banken','houtlat',*[box(-900,900,y,y+130,420,460) for y in(-790,-650,520,660)]); F('poten','houtlat',*[staaf((x,s*560,0),(x,s*160,720),90,45) for x in(-640,640) for s in(-1,1)],*[box(x-22,x+22,-790,790,350,420) for x in(-640,640)]); F.klaar()
for i,(u,v,a) in enumerate(((11.55,16.6,1.62),(11.0,21.9,1.65),(17.4,26.0,1.6),(17.5,17.2,1.55),(17.5,20.2,1.52),(17.6,23.4,1.56),(13.0,19.6,.1))): picknick(i+1,u,v,a)
E6.klaar(); S1.klaar(); P4.klaar()
# ================================================================ 9. straat [L,O]: maaiveld uit de laserhoogte, stoep van betontegels, klinkers
def grond(r,st):
    xs=np.arange(-r,r+.001,st); u,v=np.meshgrid(xs+8,xs+8); X,Y=C[0]+U[0]*u+Vv[0]*v,C[1]+U[1]*u+Vv[1]*v; Z=GZ(X,Y)-.03; w=np.clip((r-np.maximum(abs(u-8),abs(v-8)))/5,0,1); Z=Z*w-.65*(1-w); q=np.stack([X,Y,Z],-1)*1000; a,b,c,d=q[:-1,:-1],q[:-1,1:],q[1:,1:],q[1:,:-1]; m=lambda g:(g[:-1,:-1]+g[1:,1:])/2; return np.stack([np.stack([a,b,c],2),np.stack([a,c,d],2)],2),m(u),m(v)
t,u,v=grond(40.,.25); q_=np.asarray(t).reshape(*u.shape,-1,3).mean(-2)/1000; bn=shapely.contains_xy(N1.buffer(-.05),q_[...,0],q_[...,1]); t,u,v=t[~bn],u[~bn],v[~bn]; hof=((u>9)&(u<18.6)&(v>10.5)&(v<28.3))|((u>14.4)&(u<17.4)&(v>.4)&(v<11)); weg=v<-1.75; mesh('Bestrating - Moeregrebstraat',t[weg].reshape(-1,3,3),G9,'keien'); mesh('Bestrating - binnenplaats',(lambda q:np.dstack([q[...,:2],GZ(q[...,0]/1000,q[...,1]/1000)*1000]))(t[hof&~weg].reshape(-1,3,3)),G9,'voegzand'); mesh('Bestrating - steeg en omgeving',t[~weg&~hof].reshape(-1,3,3),G9,'klinker')
def koppen():
    """kinderkopjes op de binnenplaats en in de doorrit: bolle, ongelijke keien in zand en mos, in licht golvende rijen; dwars erdoor een strook grotere keien [F]"""
    R=np.random.default_rng(12); D={k:[] for k in range(4)}; v=11.35; nr=0; HK=(np.arange(8)+.5)*math.pi/4; f8=np.c_[np.cos(HK),np.sin(HK)]; f8=np.sign(f8)*np.abs(f8)**.62
    while v<28.2:
        groot=18.7<v<19.5; h=.185 if groot else R.uniform(.112,.142)
        lo,hi=(10.42-.098*(v-15.0) if v>15.0 else 12.4 if v<15 else 10.4,18.6); u=lo+R.uniform(-.1,0)
        while u<hi:
            b=R.uniform(.17,.24) if groot else R.uniform(.105,.175); w=v+h/2+(.022*math.sin(u*1.25+v*.2)+.018*math.sin(u*2.9+v*.9) if not groot else 0)+R.normal(0,.006)
            if w<27.2+.09*(u-9.2): a=R.normal(0,.07); r=f8*[b/2-.004,h*R.uniform(.46,.52)-.002]*(1+R.normal(0,.055,(8,1))); r=r@np.array([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]]); D[3 if groot and R.random()<.7 else R.choice(4,p=(.4,.25,.2,.15))].append((np.array([u+b/2,w]),r,R.normal(0,.0035),R.uniform(.013,.021)))
            u+=b
        v+=h
    X=lambda p:C+p[...,:1]*U+p[...,1:]*Vv
    for k,l in D.items():
        m=np.array([a for a,*_ in l]); r=np.array([a for _,a,*_ in l]); d=np.array([a for *_,a,_ in l]); H=np.array([a for *_,a in l]); c=X(m); z=GZ(c[:,0],c[:,1])+d+.004; ri=[np.dstack([X(m[:,None]+r*f),np.repeat((z+g)[:,None],8,1)]) for f,g in((1.,-.022),(.90,H*.45),(.56,H*.9))]; top=np.c_[c,z+H]; t=[]
        for j in range(8):
            n=(j+1)%8
            for A_,B_ in zip(ri,ri[1:]): t+=[np.stack([A_[:,j],A_[:,n],B_[:,n]],1),np.stack([A_[:,j],B_[:,n],B_[:,j]],1)]
            t.append(np.stack([ri[2][:,j],ri[2][:,n],top],1))
        mesh('Kinderkopjes %d'%(k+1),np.concatenate(t)*1000,G9,'kopje%d'%k)
koppen()
def visgraat(n=3,w=.068):
    """donkere gebakken klinkers in visgraatverband in de doorrit, onder 45 graden [F]"""
    R=np.random.default_rng(5); D={k:[] for k in range(3)}; c_=math.sqrt(.5); X=lambda p:C+p[...,:1]*U+p[...,1:]*Vv; N=130
    for i in range(-N,N):
        for j in range(-N,N):
            d=(i-j)%(2*n)
            if d==0: a=(i,j,n,1)
            elif d==2*n-1: a=(i,j,1,n)
            else: continue
            m=np.array([a[0]+a[2]/2,a[1]+a[3]/2])*w; q=np.array([15.92+(m[0]-m[1])*c_,5.9+(m[0]+m[1])*c_])
            if not (14.60<q[0]<17.24 and .36<q[1]<11.42) or (q[1]>10.7 and q[0]<14.9): continue
            e=.0035; k=np.array([(x,y) for x,y in((-a[2]*w/2+e,-a[3]*w/2+e),(a[2]*w/2-e,-a[3]*w/2+e),(a[2]*w/2-e,a[3]*w/2-e),(-a[2]*w/2+e,a[3]*w/2-e))]); k=np.c_[(k[:,0]-k[:,1])*c_,(k[:,0]+k[:,1])*c_]; D[R.choice(3,p=(.45,.3,.25))].append((q,k,R.normal(0,.0014)))
    for g,l in D.items():
        q=np.array([a for a,_,_ in l]); k=np.array([a for _,a,_ in l]); d=np.array([a for *_,a in l]); z=lambda P,h:np.dstack([P,(GZ(P[...,0],P[...,1])+d[:,None]+h)[...,None]]); A_,B_=z(X(q[:,None]+k),-.03),z(X(q[:,None]+k*.955),.012); M_=z(X(q[:,None]+k),.007); t=[B_[:,[0,1,2]],B_[:,[0,2,3]]]
        for a,b in((A_,M_),(M_,B_)):
            for j in range(4): o=(j+1)%4; t+=[np.stack([a[:,j],a[:,o],b[:,o]],1),np.stack([a[:,j],b[:,o],b[:,j]],1)]
        mesh('Klinkers doorrit %d'%(g+1),np.concatenate(t)*1000,G9,'oudk%d'%g)
visgraat()
mat0,mat1=[float(GZ(np.array([(C+15.*U+v_*Vv)[0]]),np.array([(C+15.*U+v_*Vv)[1]]))[0])*1000+14 for v_ in(4.06,4.9)]; DM=Vak(MF,G4,'Poort - '); DM('doorrit - deurmat','rubber',profiel([(4060,mat0-30),(4060,mat0+14),(4900,mat1+14),(4900,mat1-30)],PL_+40,PL_+620)); DM.klaar()
S9=Vak(MF,G9,'Stoep - '); zs=lambda u,d:gz(C+U*u-Vv*d)+30
for i in range(-4,70):
    if 14.55<i*.3+.15<17.3: continue
    for k_ in range(5): z=zs(i*.3+.15,k_*.3+.17); S9('tegels','trottoir',box(i*300+3,i*300+297,-k_*300-317,-k_*300-23,z-60,z+22))
for i in range(-1,21): z=zs(i+.5,1.62); S9('band','hardsteen',box(i*1000+3,i*1000+997,-1700,-1540,z-150,z+(24 if not 14<=i<=16 else 4)))
S9.klaar()
for (g,kl),l in sorted(BUF.items()): t=np.concatenate([x for x in l if len(x)] or [np.zeros((0,3,3))]); mesh('%s - %s'%(g.split(' ',1)[1].replace('/',' '),kl),t,g,kl)
print('driehoeken',sum(len(t) for t in MES.values())); opslaan()
