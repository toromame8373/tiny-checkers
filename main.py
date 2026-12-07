import json,os,sys
import urllib.request as U,urllib.error as E
RC=[(i//4,(i%4)*2+(i//4)%2)for i in range(32)]
S=[[-1]*4 for _ in range(32)];J=[[-1]*4 for _ in range(32)]
for i,(r,c)in enumerate(RC):
 for d,(x,y)in enumerate(((1,1),(1,-1),(-1,1),(-1,-1))):
  r1,c1=r+x,c+y
  if 0<=r1<8 and 0<=c1<8:
   S[i][d]=r1*4+c1//2
   r2,c2=r+2*x,c+2*y
   if 0<=r2<8 and 0<=c2<8:J[i][d]=r2*4+c2//2
NM=["abcdefgh"[c]+str(r+1)for r,c in RC]
FW={'b':(0,1),'w':(2,3)};LR={'b':7,'w':0};K4=(0,1,2,3)
def caps(b,i,p,s,path,out):
 en='wW'if s=='b'else'bB';ex=False
 for d in(K4 if p!=s else FW[s]):
  m=S[i][d];l=J[i][d]
  if m<0 or l<0:continue
  if b[m]in en and b[l]=='.':
   ex=True;n=b[:];n[i]='.';n[m]='.'
   cr=p==s and RC[l][0]==LR[s]
   n[l]=p.upper()if cr else p;np=path+(l,)
   if cr:out.append((np,n))
   else:caps(n,l,n[l],s,np,out)
 if not ex and len(path)>1:out.append((path,b))
def moves(b,s):
 o='bB'if s=='b'else'wW';cp=[]
 for i in range(32):
  if b[i]in o:caps(b,i,b[i],s,(i,),cp)
 if cp:return cp
 out=[]
 for i in range(32):
  p=b[i]
  if p not in o:continue
  for d in(K4 if p!=s else FW[s]):
   t=S[i][d]
   if t>=0 and b[t]=='.':
    n=b[:];n[i]='.';n[t]=p.upper()if p==s and RC[t][0]==LR[s]else p
    out.append(((i,t),n))
 return out
def iscap(p):return abs(RC[p[1]][0]-RC[p[0]][0])==2
RB=[0,4,8,12,18,26,36,0]
EB=[100+RB[r]+(4 if 2<=c<=5 else 0)for r,c in RC]
EW=[100+RB[7-r]+(4 if 2<=c<=5 else 0)for r,c in RC]
KB=[175+int((6-abs(3.5-r)-abs(3.5-c))*2)for r,c in RC]
def ev(b,s):
 v=0;m=0;n=0
 for i,p in enumerate(b):
  if p=='b':v+=EB[i];m+=100;n+=1
  elif p=='w':v-=EW[i];m-=100;n+=1
  elif p=='B':v+=KB[i];m+=175;n+=1
  elif p=='W':v-=KB[i];m-=175;n+=1
 v+=m*(24-n)//16
 if n<=8 and m:
  kb=next((RC[i]for i,p in enumerate(b)if p=='B'),None);kw=next((RC[i]for i,p in enumerate(b)if p=='W'),None)
  if kb and kw:
   d=abs(kb[0]-kw[0])+abs(kb[1]-kw[1]);wk=kw if m>0 else kb;cd=min(wk[0]+wk[1],14-wk[0]-wk[1]);t=(8-d)*4+(6-cd)*3
   v+=t if m>0 else-t
 return v if s=='b'else-v
CAP=12000;nd=0;TT={}
class Ab(Exception):pass
def sr(b,s,dp,a,be,pl,nc):
 global nd;nd+=1
 if nd>=CAP:raise Ab()
 if nc>=40:return 0
 k=None;bp=None
 if nc<24:
  k=(''.join(b),s);e=TT.get(k)
  if e:
   if e[0]>=dp:
    v,f=e[1],e[2]
    if f==0:return v
    if f==1 and v>=be:return v
    if f==2 and v<=a:return v
   bp=e[3]
 ms=moves(b,s)
 if not ms:return-100000+pl
 if dp<=0:
  if iscap(ms[0][0]):dp=1
  else:return ev(b,s)
 o='w'if s=='b'else'b';bs=-10**9;fl=2;bt=None
 if bp:ms.sort(key=lambda m:m[0]!=bp)
 for p,n in ms:
  v=-sr(n,o,dp-1,-be,-a,pl+1,0 if iscap(p)else nc+1)
  if v>bs:bs=v;bt=p
  if bs>a:a=bs;fl=0
  if a>=be:fl=1;break
 if k and abs(bs)<90000:
  if len(TT)>60000:TT.clear()
  TT[k]=(dp,bs,fl,bt)
 return bs
def choose(pos):
 global nd
 f=pos.split();b=list(f[0]);s=f[1];n0=int(f[2])if len(f)>2 else 0
 ms=moves(b,s)
 if len(ms)==1:return''.join(NM[i]for i in ms[0][0])
 o='w'if s=='b'else'b';bm=ms[0];dp=2;bv=-10**9
 while dp<=30:
  nd=0;cur=None;cv=-10**9
  try:
   a=-10**9
   for p,n in ms:
    v=-sr(n,o,dp-1,-10**9,-a,1,0 if iscap(p)else n0+1)
    if v>cv:cv=v;cur=(p,n)
    if v>a:a=v
   if cur:bm=cur;bv=cv
  except Ab:
   if cur and cv>bv:bm=cur
   break
  dp+=1
 return''.join(NM[i]for i in bm[0])
URL=os.environ.get("MAKEFUN_ENV_URL")or sys.exit("MAKEFUN_ENV_URL is not set")
def post(p,b):
 q=U.Request(URL+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})
 try:
  with U.urlopen(q,timeout=30)as r:return json.load(r)
 except E.HTTPError as e:sys.exit(f"{p}: HTTP {e.code}")
 except Exception:return None
while True:
 g=post("/game",{})
 if g is None:continue
 if g["status"]=="done":break
 if g["status"]!="your_move":sys.exit(f"unexpected status: {g['status']}")
 while g and g["status"]=="your_move":
  g=post("/move",{"game":g["game"],"move":choose(g["position"])})
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)
