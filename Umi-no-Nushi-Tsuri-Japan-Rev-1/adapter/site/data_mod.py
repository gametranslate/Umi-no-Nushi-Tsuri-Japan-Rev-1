import sys,json,os
R0='/home/claude/Umi-no-Nushi-Tsuri-Japan-Rev-1'; os.chdir(R0); sys.path.insert(0,R0+'/adapter')
from guide_data import *
AR=AREA; FISHL=[f for f in out['fish'] if f['i'] not in (32,73,111,112)]; assert len(FISHL)==109
FN={f['i']:f['name'] for f in FISHL}
CLS=['up to 50 cm','50–100 cm','100–200 cm','over 200 cm']
def W(r,k): return r[k]|r[k+1]<<8
RODS=[]
for i in range(25):
    r=rec('ROD',i); RODS.append(dict(name=n('I_ROD_%02d'%i),line=r[2],best=[FN[x-1] for x in (r[3],r[4])],cls=r[7],price=W(r,10)))
HOOKS=[]
for i in range(31):
    r=rec('HOOK',i); HOOKS.append(dict(name=n('I_HOOK_%02d'%i),best=FN.get(r[1]-1,''),cls=r[0],num=r[6],price=W(r,9)))
LURES=[]
for i in range(25):
    r=rec('LURE',i); LURES.append(dict(name=n('I_LURE_%02d'%i),cls=r[1],best=FN.get(r[2]-1,''),grp=[BG[b] for b in range(14) if W(r,6)>>b&1],price=W(r,8)))
BAITS=[]
for i in range(62):
    r=rec('BAIT',i); BAITS.append(dict(name=n('I_BAIT_%02d'%i),grp=[BG[b] for b in range(14) if W(r,8)>>b&1][0],price=W(r,10)))
RIGS=[dict(name=n('I_RIG_%02d'%i),price=W(rec('RIG',i),8)) for i in range(30)]
FOOD=[dict(name=n('I_FOOD_%02d'%i),st=rec('FOOD',i)[0],water=rec('FOOD',i)[1],price=W(rec('FOOD',i),6)) for i in range(12)]
TOOLS=[dict(name=n('I_TOOL_%02d'%i),price=W(rec('TOOL',i),4)) for i in range(28)]
ATT=['Stomp','Throw a stone','Punch','Harpoon','Stand your ground']
FOES=[]
for i in range(35):
    r=rec('FOE',i); g=r[9:73]
    FOES.append(dict(i=i,name=n('I_FOE_%02d'%i),area=AR[i//5],hp=r[0],flee=round(100*(r[1]+1)/256),friend=r[4],calm=round(100*(r[4]+1)/256),exp=r[5],eats=('fish' if r[6] else 'food') if r[7] else '',att=ATT[r[8]],weak=sum(1 for v in g if v==1),any=sum(1 for v in g if v)))
SHOP=json.load(open('data/guide/shops_raw.json'))
where={}
for a,L in SHOP.items():
    for h,l in L:
        for nm,p in l: where.setdefault(nm,{}); where[nm][a]=p
def sells(nm): return [a for a in AR if a in where.get(nm,{})]
if __name__=='__main__':
    for x in RODS: print(x,sells(x['name']))
    for x in HOOKS+LURES: print(x)
    for x in FOES: print(x)
    print(TOOLS); print(FOOD)
    print([ (f['name'],f['size']) for f in FISHL if f['size']>200])
