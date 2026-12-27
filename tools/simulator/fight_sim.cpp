// Crit & Run fight simulator, for the v1.9.0 rules. Every number comes from the printed pages.
#include <functional>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <vector>
#include <string>
#include <algorithm>
#include <map>
using namespace std;
static uint64_t S[2]={88172645463325252ULL,0x9E3779B97F4A7C15ULL};
static inline uint64_t rn(){uint64_t a=S[0],b=S[1];S[0]=b;a^=a<<23;S[1]=a^b^(a>>17)^(b>>26);return S[1]+b;}
static inline int d(int n){return (int)((rn()>>11)%n)+1;}
static int dice(int n,int s){int t=0;for(int i=0;i<n;i++)t+=d(s);return t;}

struct Wpn{const char*n;int ap,ds,db,aim;int range;bool reflex,ign1,reload,twoH,magic;bool light;bool burst=false;};
// name AP die bonus aim range reflex ign1 reload twoH magic light
static Wpn DAGGER ={"dagger",2,4,0,3,0,false,false,false,false,false,true};
static Wpn SWORD  ={"sword",3,6,1,2,0,false,false,false,false,false,false};
static Wpn GREATAXE={"greataxe",3,8,1,1,0,false,false,false,true,false,false};
static Wpn RAPIER ={"rapier",2,6,0,2,0,true,false,false,false,false,false};
static Wpn FLAIL  ={"flail",3,6,1,2,0,false,true,false,false,false,false};
static Wpn KNIVES ={"knives",2,4,0,3,1,true,false,false,false,false,true};
static Wpn BOLAS  ={"bolas",2,2,0,3,1,true,false,false,false,false,true};
static Wpn BOW    ={"bow",3,6,1,2,2,true,false,false,true,false,false};
static Wpn XBOW   ={"crossbow",3,6,1,2,2,true,true,true,false,false,false};
static Wpn LONGBOW={"longbow",3,8,1,1,3,true,false,false,true,false,false};
static Wpn HXBOW  ={"heavy xbow",3,8,1,1,3,true,true,true,true,false,false};
// Burst: hits everyone in the zone, allies too. The Shotgun of Cyberpunk and its cousins (see "burst" in commands.h)
static Wpn SHOTGUN={"shotgun",3,6,0,2,1,true,false,true,false,false,false,true};
static Wpn SMG    ={"SMG",3,6,1,2,1,true,false,false,false,false,false};
static Wpn FIREBOLT={"fire bolt",3,6,1,2,2,false,false,false,false,true,false};

enum Sp{RAT=1,WOLF,SPIDER,BOAR,SNAKE,BEAR,BANDIT,CULT,GUARD,ARCHER,HMAGE,MERC,ASSN,KNIGHT,SKEL,ZOMB,GHOUL,GHOST,WRAITH,GOB,SHAMAN,ORC,HARPY,OGRE,TROLL,MINO,BKING,NECRO,DRAGON,HAG,BAT,PLAIN};
struct Hero{ // build
  const char*n;int body,refl,mind,soc;int skAtk;int wm;Wpn w;int armor;bool shield;int hpB;int med;int insight;
  bool shieldWall,backstab,rally,brutal,counter,charge,lastStand,healWave,arcane,storm,evasion,assassin,battlefield,toughness,fastMove,firstAider;
  int potions; bool fbMind; int dodgeSk; int bombs; int minor; int morale; bool quickFix; bool fbExtra; bool inspire,apRush,secondWind,precision,ironHealth,general,heroic,exploit,tacAware,reach,command,quickRec,quickRec1,fieldExpert,motiv,shadowStep;
 int wmd=0;int wmAim=0; bool hider=false;bool silentW=false;int stealth=0;int lvl=0;int greater=0;const Wpn*side=nullptr;/*second weapon of a hero with a Burst gun*/};
struct U{
  bool hero;int sp;int tier;int grp;int hp,mx,def,arm;int atk,ds,db;int wap,aim,range;bool light,ign1,magic,reflexW,reload;
  int apMax,ap;bool react;bool acted;int zone;bool in,down,dead;
  bool prone;int pois,stun,froz,burn,ghoul,grap,armHurt;bool fresh; // *_ = remaining flag cleared after next turn
  bool blessed;bool used1,used2,used3,phase;int bonusAP;int nextRoll;int jam;bool loaded;
  int potions;int minor;int fixUsed;bool toughUsed,brutalUsed,evasUsed,assUsed,lastUsed,arcOn,arcUsed,stormUsed;Hero*h;int extraReact;bool hidden;int attr;int nAtk;int burnAge;int downAge;bool fiery;bool inspUsed,rushUsed,windUsed,precUsed,ironUsed,heroUsed,fieldUsed,stepUsed;int exposed;bool fireHit;int shout;bool batHid;int relent;bool held;bool hHid;bool venom,pushy,coward,leader,mover;int quickOnce;bool advNext;bool burst,gunLoaded;int san;bool fled;
};
struct Opt{int oneRoll=1;/*Elemental Storm and the Hedge mage's ice blast: one attack roll and one damage roll for all targets. 0 = a roll for each one, the rule until v1.9.0*/int endCond=1;/*a roll to end a condition: Body for yourself, Mind + Medicine for an ally. 0 = the best of Body, Reflex and Mind + Medicine*/int silent=1;/*a miss with a Silent weapon keeps you Hidden*/int sanity=0;/*Nightmare: the Sanity each hero starts a mission with. 0 = the rule is off*/int shock=0;/*extra Sanity lost at the start of each fight*/int calmDC=10;/*Social + Persuasion to bring a hero back who fled*/int backSan=1;/*the Sanity a hero comes back with*/int sanRule=2;/*0: each new kind of Horror costs 1. 1: only the first Horror of a fight. 2: the same, and the last hero never flees*/bool sanKeep=false;/*true: Sanity goes on from fight to fight*/bool guns=false;/*Wild West: Outlaws (Bandit) and Deputies (Town guard) shoot at Short range*/int calm=0;/*Folclore: below half HP, 2 AP and a roll vs 15 end the fight of a Harpy, Troll or Minotaur (Matinta Pereira, Mapinguari, Mula sem cabeça). The number is the bonus for training*/bool kindInit=false;/*true: one Initiative roll per kind of enemy, the rule until v1.5.6*/bool lastQuits=true,bombHalf=true,standFirst=false,dodge20=false,flashStun=false,allDice=false,cover0=false;int reloadAP=2,swD=4,rallyN=1;int cmdR=9;int hwR=0;int called=0;int sw=0;bool hwOnce=false;int lairEvery=1;int lairDie=6;int dragArm=3;int dragHP=0;int adv=0;int perLvl=0;int L=1;int hb1=3,hb4=5;bool useRow=false;int row[6]={3,6,10,14,20,30};int refr=0;int potN=1,potD=6,minN=1,minD=4,grN=1,grD=8;int potAt=4;int qfN=1;int inspN=1;int swN=1;int aidN=1;int hw=2;int shamN=1;int phN=1;int bombN=1;int wmDmg=0;int brN=1;int prec=2;int trollH=2;int base=10;int phHalf=0;int dist=1;int foeTarget=0;/*0 random 1 lowest hp*/bool foeAim=false;bool stackWall=false;bool symbol=true;int burnMode=0;/*0 printed: conditions end after next turn, lair before burn;1 burn first*/bool downTargeted=false;bool noPotion=false;bool noFirstAid=false;bool healerOnly=true;int maxR=40;bool heavyFix=false;int cover=0;bool lightOnce=false;int slowAdd=0;int smallMove=2;bool ghostHalf=false;int dodge=0;int bomb=0;/*1 one target 2 whole zone*/bool kite=false;bool burnFix=false;bool putRoll=false;bool downGrace=false;bool foeDodge=false;bool bombBurn=false;bool wallAll=false;int aidSpare=0;int surprise=0;bool specials=false;int swarm=1;int swarmCap=99;bool guardOnce=false;int guardMax=99;int assn=0;int wraith=0;bool dodgeCrit=false;bool heroReach=false;int tough=0;bool cmd=false;bool pool=false;int insp=0;int inspDie=6;int qr=2;int bandit=0;bool noPush=false;bool gobSwarm=false;int endRule=0;double hpMul=1;double dmgMul=1;int waveAt=0;int waveHeal=0;bool waveRefresh=false;bool lull=true;int foeDmgCut=0;int heroHP=0;int foeDmgAdd=0;int focus=0;int capHP=0;int capTough=0;int bolasMode=0;int hide=0;int found=0;bool groshGrudge=false;int expl=1;bool smart=false;int halfUp=0;int twist=0;int twistN=0;bool spread=false;int maxZ=99;double hitAllies=0;/*Burst: 0 = never shoots a zone with an ally in it. Above 0: does it when the enemies there are worth this many times the allies*/bool spareSelf=false;/*Burst in your own zone doesn't hit you*/};
struct Res{long n=0,win=0,tpk=0,deaths=0,downs=0,fightsDown=0,rounds=0,timeouts=0;double hpLeft=0;long pot=0,rolls=0,turns=0,burnDeaths=0,noTurn=0,noFoe=0,one=0,two=0;};
static Opt O;static int curR=0;static long R0=0;static vector<vector<struct U>> WV;static size_t wi=0;static int gPool=0;static int ratOn[64];static vector<U> V;static int SAN[8];static bool SEEN[64];static long gFled,gFledFights,gFledTurns;static long gRolls,gPot,gBurnDeaths;static int gDowns;static long gAid=0;

static U mkFoe(int sp,int zone,int grp){
  U u;memset(&u,0,sizeof u);u.sp=sp;u.grp=grp;u.zone=zone;u.in=true;u.loaded=true;
  int tier=0;int wt=0;/*0 light1 med2 heavy*/u.range=0;
  switch(sp){case RAT:case BAT:tier=0;wt=0;break;case SKEL:tier=0;wt=1;break;case GOB:tier=0;wt=0;break;
   case WOLF:tier=1;wt=0;break;case BANDIT:tier=1;wt=1;break;case CULT:tier=1;wt=0;break;case ZOMB:tier=1;wt=0;break;case SHAMAN:tier=1;wt=1;break;
   case SPIDER:case SNAKE:case GHOUL:case GHOST:case HARPY:tier=2;wt=0;break;
   case BOAR:tier=2;wt=1;break;case GUARD:tier=2;wt=1;break;case ARCHER:tier=2;wt=1;u.range=2;break;case HMAGE:tier=2;wt=1;break;case ORC:tier=2;wt=2;break;
   case BEAR:case MERC:case OGRE:tier=3;wt=2;break;
   case ASSN:tier=4;wt=0;break;case KNIGHT:case WRAITH:tier=4;wt=1;break;case TROLL:case MINO:tier=4;wt=2;break;
   case BKING:case NECRO:case HAG:tier=5;wt=1;break;case DRAGON:tier=5;wt=2;break;}
  static int HP[]={3,6,10,14,20,30},DF[]={10,10,11,12,13,14},DS[]={4,4,6,6,8,8},DB[]={0,1,0,1,2,3},AT[]={2,3,4,5,6,7},AR[]={0,0,0,1,1,2},AP[]={3,3,5,5,5,6};
  u.tier=tier;u.hp=u.mx=O.useRow?O.row[tier]:(int)(HP[tier]*O.hpMul+0.5);u.def=DF[tier];u.arm=AR[tier];u.ds=DS[tier];u.db=DB[tier];u.atk=AT[tier];u.apMax=AP[tier];
  u.wap=wt==0?2:3;u.light=wt==0;u.aim=wt==0?3:wt==1?2:1;
  if(sp==ASSN&&(O.assn==1||O.assn==5||O.assn==6)){u.wap=3;u.light=false;}if(sp==ASSN&&(O.assn==7||O.assn==9)){u.hp=u.mx=O.useRow?O.row[3]:(int)(14*O.hpMul+0.5);u.def=12;u.ds=6;u.db=1;u.atk=5;u.arm=1;u.tier=3;}if(sp==ASSN&&O.assn==8)u.apMax=4;if(O.specials&&sp==BAT)u.batHid=true;if(sp==GUARD)u.def++; if(sp==KNIGHT)u.arm=3; if(sp==DRAGON){u.arm=O.dragArm;if(O.dragHP)u.hp=u.mx=O.dragHP;} if(sp==ASSN)u.hidden=true; if(sp==BKING)u.extraReact=1;
  if(O.guns&&(sp==BANDIT||sp==GUARD))u.range=1;
  if(O.slowAdd&&!u.light&&tier>=2&&tier<=4)u.db+=O.slowAdd;
  return u;}
static U mkPlain(int tier,int wt,int zone,int grp){U u=mkFoe(tier==0?BAT:tier==1?CULT:tier==2?BOAR:tier==3?BEAR:tier==4?TROLL:BKING,zone,grp);u.sp=PLAIN;u.batHid=false;{static int DB2[]={0,1,0,1,2,3};u.db=DB2[tier]+((O.slowAdd&&wt!=0&&tier>=2&&tier<=4)?O.slowAdd:0);}u.wap=wt==0?2:3;u.light=wt==0;u.aim=wt==0?3:wt==1?2:1;u.arm=(tier>=5?2:tier>=3?1:0);u.extraReact=0;return u;}
static int heroMax(const Hero*h){int b=h->hpB;return O.base+h->body+O.perLvl*(h->lvl?h->lvl:O.L)+(b%5==3?O.hb1:0)+(b>=5?O.hb4:0)+O.heroHP;}
static U mkHero(Hero*h){U u;memset(&u,0,sizeof u);u.hero=true;u.h=h;u.in=true;u.loaded=true;u.zone=0;
  u.mx=u.hp=heroMax(h);u.def=10+h->refl+(h->shield?1:0);u.arm=h->armor;
  int at=h->w.magic?h->mind:h->w.reflex?h->refl:h->body;u.attr=h->w.magic?(h->fbMind?h->mind:0):at;u.atk=at+h->skAtk+h->wm;u.ds=h->w.ds;u.db=h->w.db+(h->w.magic?(h->fbMind?h->mind:0):at)+h->wmd+(O.wmDmg?h->wm:0);
  u.wap=h->w.ap;u.fixUsed=0;u.aim=h->w.aim+h->wmAim;u.range=h->w.range;u.light=h->w.light;u.ign1=h->w.ign1;u.magic=h->w.magic;u.reflexW=h->w.reflex;u.reload=h->w.reload;u.burst=h->w.burst;u.apMax=5;u.potions=O.noPotion?0:h->potions;u.minor=O.noPotion?0:h->minor;return u;}

static int auraDef(const U&t){ // Shield Wall / Formation
  int b=0;for(auto&o:V){if(&o==&t||!o.in||o.down||o.zone!=t.zone||o.hero!=t.hero)continue;
    if(o.hero&&o.h->shieldWall)b++; if(!o.hero&&o.sp==MERC)b++;}
  if(!O.stackWall&&b>1)b=1;return b;}
static void drop(U&t,bool dot);
static bool horror(int sp){switch(sp){case SNAKE:case ASSN:case KNIGHT:case SKEL:case ZOMB:case GHOUL:case GHOST:case WRAITH:case GOB:case SHAMAN:case ORC:case HARPY:case OGRE:case TROLL:case MINO:case BKING:case NECRO:case DRAGON:case HAG:return true;}return false;}
static void loseSanity(U&u){if(!O.sanity||!u.hero||!u.in||u.san<=0)return;if(O.sanRule==2&&u.san==1){bool other=false;for(auto&o:V)if(o.hero&&&o!=&u&&o.in&&!o.down)other=true;if(!other)return;}if(--u.san==0&&!u.down){u.fled=true;u.in=false;gFled++;}}
static void seeHorrors(){if(!O.sanity)return;for(size_t i=0;i<V.size();i++){int sp=V[i].sp;if(V[i].hero||!V[i].in||!horror(sp)||(O.sanRule?SEEN[63]:SEEN[sp]))continue;SEEN[O.sanRule?63:sp]=true;for(auto&u:V)loseSanity(u);}}
static void doTurnHero(U&u,bool last);
static bool lastFlag=false;
static void hurt(U&t,int dmg,bool crit,bool fire,bool dot,U*src){
  if(!t.in||t.dead)return;if(fire&&!t.hero)t.fireHit=true;
  if(t.hero&&t.down){ t.dead=true;t.in=false; if(dot)gBurnDeaths++; return;}
  t.hp-=dmg;
  if(src&&src->sp==WRAITH&&!src->hero&&O.wraith!=9)src->hp=min(src->mx,src->hp+(O.wraith==1?dmg/2:O.wraith==3?min(2,dmg):dmg));
  if(!t.hero){
    if(t.hp<=0){ if(t.sp==ZOMB&&!t.used1&&!crit&&!fire){t.used1=true;t.hp=1;return;} t.in=false;return;}
    if(t.coward&&t.hp*2<=t.mx){t.in=false;return;}
    if(t.sp==BANDIT&&t.hp*2<=t.mx){bool L=false;for(auto&o:V)if(!o.hero&&o.in&&o.sp==BKING)L=true;if(O.bandit==1)for(auto&o:V)if(&o!=&t&&!o.hero&&o.in)L=true;if(O.bandit==2)L=true;if(!L){t.in=false;return;}}
  } else if(t.hp<=0)drop(t,dot);
}
static void drop(U&t,bool dot){
  if(t.h->lastStand&&!t.lastUsed&&!lastFlag){t.lastUsed=true;t.hp=1;lastFlag=true;doTurnHero(t,true);lastFlag=false;t.hp=1;return;}
  if(t.h->ironHealth&&!t.ironUsed){t.ironUsed=true;t.hp=max(1,t.mx/2);return;}
  t.hp=0;t.down=true;t.downAge=curR;t.prone=true;gDowns++;for(auto&o:V)if(&o!=&t&&!o.down)loseSanity(o);}
static int armorOf(const U&t,const U*src){int a=t.arm;if(t.arcOn)a+=2;if(a>3)a=3;if(src&&src->ign1&&a>0)a--;return a;}
static struct{bool on;int r1,r2,d1,d2;}SH; // a Burst shot: one attack roll and one damage roll for everyone in the zone
static bool strike1(U&a,U&t,int aimN,bool reaction);
static bool strike(U&a,U&t,int aimN,bool reaction){ // returns hit
  bool hid=O.silent&&a.hero&&a.hHid&&a.h->silentW;bool hit=strike1(a,t,aimN,reaction);if(hid&&!hit&&a.in&&!a.down&&t.in)a.hHid=true;return hit;}
static bool strike1(U&a,U&t,int aimN,bool reaction){
  if(!t.in)return false;gRolls++;
  int up=0,dn=0;if(O.adv){if(t.prone&&a.range==0&&!a.magic)up=1;if(a.hidden||(a.hero&&a.hHid))up=1;if(a.hero&&a.advNext){up=1;a.advNext=false;}if(a.armHurt)dn=1;if(O.cover0&&!a.hero&&a.range>0&&t.zone==0)dn=1;}
  int roll=SH.on?SH.r1:d(20);if(up!=dn){int r2=SH.on?SH.r2:d(20);roll=up?max(roll,r2):min(roll,r2);}int th=20-aimN;
  int mod=a.atk+a.nextRoll;a.nextRoll=0;
  if(a.pois&&(!a.hero||(!a.reflexW&&!a.magic)))mod-=2; if(a.armHurt&&!O.adv)mod-=2;
  if(!a.hero&&a.sp==RAT){int n=0;if(O.swarm==2){int k=0;for(auto&o:V)if(o.hero&&o.in&&!o.down&&o.zone==t.zone)k++;for(auto&o:V)if(&o!=&a&&!o.hero&&o.in&&o.sp==RAT&&o.zone==t.zone)n++;n=k?n/k:0;}else for(auto&o:V)if(&o!=&a&&!o.hero&&o.in&&o.sp==RAT&&o.zone==t.zone)n++;mod+=min(n,O.swarmCap);}
  if(a.hidden&&!a.hero){if(!O.adv)mod+=2;a.hidden=false;}if(a.hero&&a.hHid){if(!O.adv)mod+=2;a.hHid=false;}
  if(!a.hero){bool L=false;for(auto&o:V)if(&o!=&a&&!o.hero&&o.in&&o.leader&&o.zone==a.zone)L=true;if(L)mod++;}
  if(a.hero){bool g=false;for(auto&o:V)if(&o!=&a&&o.hero&&o.in&&!o.down&&o.h->general&&abs(o.zone-a.zone)<=1)g=true;if(g)mod++;if(t.exposed>0)mod+=O.expl;}
  int df=t.def+auraDef(t)-((t.prone&&a.range==0&&!a.magic&&!O.adv)?2:0);
  if(O.cover&&a.range>0)df+=O.cover*(t.hero?1:0);
  if(roll==1){ if(a.magic){} else if(a.range==0)a.prone=true; else a.jam=2;
     if(t.hero&&!t.down&&t.h->counter&&a.range==0&&t.ap>=1&&t.react&&t.acted&&!reaction){t.ap--;t.react=false;strike(t,a,0,true);} return false;}
  bool cs=O.called&&a.hero&&!reaction&&t.tier>=O.called&&!t.stun&&a.ap>=1&&t.sp!=SKEL;if(cs){a.ap--;mod-=4;}
  if(O.sw==1&&a.hero&&!a.used2){int need=df-mod;if(roll<need&&roll<th){a.used2=true;roll=d(20);}}
  bool crit=roll>=th;bool hit=crit||roll+mod>=df;
  if(hit&&reaction){gRolls++;int dr=d(20);if(dr+(t.hero?t.h->refl+t.h->dodgeSk:(t.def-10))>=roll+mod||(O.dodge20&&dr==20))hit=false;}
  if(hit&&!crit&&!reaction&&!t.hero&&O.foeDodge&&t.react&&t.ap>=1&&t.acted){t.react=false;t.ap--;gRolls++;if(d(20)+(t.def-10)>=roll+mod)return false;}
  if(hit&&(!crit||O.dodgeCrit)&&!reaction&&t.hero&&!t.down&&O.dodge){bool can=O.dodge==1||(t.react&&t.ap>=1&&t.acted);if(can){if(O.dodge==2){t.react=false;t.ap--;}gRolls++;int dr=d(20);if(dr+t.h->refl+t.h->dodgeSk>=roll+mod||(O.dodge20&&dr==20))return false;}}
  if(!hit){ if(t.hero&&!t.down&&t.h->counter&&a.range==0&&!a.magic&&t.ap>=1&&t.react&&t.acted&&!reaction){t.ap--;t.react=false;strike(t,a,0,true);} 
    if(!t.hero&&t.sp==KNIGHT&&a.range==0&&!a.magic&&t.ap>=1&&t.react&&t.acted&&!reaction&&t.in){t.ap--;t.react=false;strike(t,a,0,true);} return false;}
  if(t.hero&&t.h->evasion&&!t.evasUsed&&t.react&&t.ap>=1&&t.acted&&!t.down&&(crit||t.hp<=6)){t.evasUsed=true;t.react=false;t.ap--;return false;}
  int assX=0;if(!a.hero&&a.sp==ASSN&&!a.used1){a.used1=true;if(O.assn==4||O.assn==6)assX=d(4);else if(O.assn!=2&&O.assn!=5&&O.assn!=9)crit=true;}
  bool twice=false;if(a.hero&&a.h->assassin&&!a.assUsed){a.assUsed=true;crit=true;twice=true;}
  a.nAtk++;int dm=(SH.on?SH.d1+(crit?SH.d2:0):dice(crit?2:1,a.ds))+a.db+assX;if(O.lightOnce&&a.hero&&a.wap==2&&a.nAtk>1)dm-=a.attr;if(twice)dm*=2; if(a.pois&&a.hero&&!a.reflexW&&!a.magic)dm-=2;
  if(a.hero&&a.h->backstab){bool f=false;for(auto&o:V)if(&o!=&a&&o.hero&&o.in&&!o.down&&o.zone==t.zone)f=true;if(f)dm++;}
  if(a.hero&&a.h->brutal&&!a.brutalUsed&&t.hp>dm-armorOf(t,&a)){a.brutalUsed=true;dm+=dice(O.brN*(O.allDice&&crit?2:1),6);}
  if(a.hero&&a.h->precision&&!a.precUsed&&t.hp>dm-armorOf(t,&a)){a.precUsed=true;dm+=O.prec;}
  if(!a.hero&&a.sp==ORC&&a.hp*2<a.mx)dm+=dice(O.allDice&&crit?2:1,4);
  int bp=0;if(crit&&aimN>0&&roll>=th){bp=d(6);if(bp==6)dm++;}
  if(O.sw==2&&a.hero&&!a.used2&&t.hp>dm-armorOf(t,&a)){a.used2=true;dm+=d(6);}if(O.sw==3&&a.hero&&!a.used2){a.used2=true;dm+=1;}
  int ar=armorOf(t,&a);if(O.sw==4&&a.hero&&ar>0)ar--;if(t.hero&&t.h->toughness&&!t.toughUsed&&dm-ar>=4){t.toughUsed=true;if(O.tough==0)ar=3;else if(O.tough==1)ar+=3;else if(O.tough==2)ar=99;else ar=dm-(dm-ar)/2;}
  dm=max(1,dm-ar);
  if((t.sp==GHOST||t.sp==WRAITH)&&!t.hero&&!a.magic&&!a.blessed)dm=O.ghostHalf?max(1,(dm+O.halfUp)/2):0;
  hurt(t,dm,crit,a.magic,false,&a);
  if(t.in&&!(t.hero&&t.down)){
    if(a.hero&&a.h->w.n[0]=='b'&&a.h->w.n[1]=='o'&&a.h->w.n[2]=='l'&&!reaction&&!(O.bolasMode==2&&t.held)){t.prone=true;t.grap=2;t.held=true;}
    if(cs)t.stun=2;if(bp==1&&t.sp!=SKEL)t.stun=2; if(bp==2)t.armHurt=2; if(bp==3)t.ghoul=2; if(bp==4)t.froz=2; if(bp==5){t.prone=true;t.grap=2;} if(bp==6)t.pois=2;
    if(a.fiery&&!t.burn){t.burn=1;t.burnAge=curR;}
    if(!a.hero){ if(a.sp==WOLF){for(auto&o:V)if(&o!=&a&&!o.hero&&o.in&&o.sp==WOLF&&o.zone==t.zone)t.prone=true;}
      if(a.sp==SPIDER||a.venom)t.pois=2;if(a.pushy&&!O.noPush&&t.zone==a.zone)t.zone-=1;if(O.specials&&!O.noPush&&a.sp==BEAR&&a.nAtk==1&&t.zone==a.zone)t.zone-=1; if(a.sp==OGRE)t.prone=true; if(a.sp==GHOUL)t.ghoul=max(t.ghoul,1); if(a.sp==SNAKE)t.grap=2;}
  }
  return true;}
template<class F,class G> static void strikeAll(U&a,F who,G onHit){ // an attack on many targets
  int r1=d(20),r2=d(20),d1=d(a.ds),d2=d(a.ds),nr=a.nextRoll,n=0;bool av=a.advNext,hi=a.hHid;
  for(size_t i=0,m=V.size();i<m;i++){if(!a.in||(a.hero&&a.down))break;U&t=V[i];if(!t.in||!who(t))continue;if(O.oneRoll){a.nextRoll=nr;a.advNext=av;a.hHid=hi;SH={true,r1,r2,d1,d2};if(n++)gRolls--;}bool hit=strike(a,t,0,false);SH.on=false;if(hit)onHit(t);}
  if(O.oneRoll&&n){a.nextRoll=0;a.advNext=a.hHid=false;}}
static bool mindless(int sp){return sp==SKEL||sp==ZOMB;}
static bool anyFoe(){if(O.endRule==0&&O.lastQuits){int n=0;U*l=nullptr;for(auto&u:V)if(!u.hero&&u.in){n++;l=&u;}return n>0&&!(n==1&&l->tier<5&&!mindless(l->sp)&&l->hp*2<=l->mx);}if(O.endRule==6){int n=0,g=0;U*l=nullptr;for(auto&u:V)if(!u.hero&&u.in){n++;if(u.sp==GOB)g++;else l=&u;}return n>g&&!(n==1&&l->hp*2<=l->mx);}
  if(O.endRule==1){for(auto&u:V)if(!u.hero)return u.in;return false;}
  if(O.endRule==4){int n=0,k=0;for(auto&u:V)if(!u.hero){n++;if(!u.in)k++;}return k*2<n;}
  for(auto&u:V)if(!u.hero&&u.in&&(O.endRule==0||(O.endRule==2&&u.sp==ORC)||(O.endRule==3&&u.sp!=GOB)))return true;return false;}
static bool anyHero(){for(auto&u:V)if(u.hero&&u.in&&!u.down)return true;return false;}
static void leave(U&m,int nz){ // change zone, provoke
  bool free=(!m.hero&&m.sp==GOB);if(m.hero&&m.h->shadowStep&&!m.stepUsed){bool any=false;for(auto&o:V)if(o.in&&!o.down&&!o.hero&&o.zone==m.zone&&o.acted&&o.react&&o.ap>=1)any=true;if(any){m.stepUsed=true;free=true;}}
  if(!free){
   for(size_t i=0;i<V.size();i++){U&o=V[i];if(!o.in||o.down||o.hero==m.hero||o.zone!=m.zone)continue;if(o.acted&&o.react&&o.ap>=1&&o.range==0){o.ap--;if(o.relent>0)o.relent--;else o.react=false;strike(o,m,0,true);if(!m.in||(m.hero&&m.down))return;}}}
  m.zone=nz;if(O.found&&!m.hero)for(auto&o:V)if(o.hero&&o.zone==nz)o.hHid=false;if(m.hero)m.hHid=false;
  for(size_t i=0;i<V.size();i++){U&o=V[i];if(!o.in||o.down||o.hero==m.hero||o.zone!=m.zone)continue;if(((!o.hero&&(o.sp==MERC||(o.sp==GUARD&&!O.guns)))||(o.hero&&O.heroReach&&o.h->reach))&&o.acted&&o.react&&o.ap>=1){o.ap--;o.react=false;strike(o,m,0,true);if((m.hero&&m.down)||!m.in)return;}}
}
static bool hurtable(const U&a,const U&t){return !((t.sp==GHOST||t.sp==WRAITH)&&!a.magic&&!a.blessed);}
static U* pickFoe(U&u){if(O.bolasMode==3&&u.hero&&u.h->w.n[0]=='b'&&u.h->w.n[1]=='o'&&u.h->w.n[2]=='l'){U*b=nullptr;int bs=1e9;for(auto&t:V){if(t.hero||!t.in||t.hidden||t.batHid||abs(t.zone-u.zone)>1||t.prone)continue;bool mel=false;for(auto&o:V)if(o.hero&&o.in&&!o.down&&o.range==0&&o.zone==t.zone)mel=true;int sc=t.hp+t.arm*2-(mel?1000:0);if(sc<bs){bs=sc;b=&t;}}if(b)return b;}
  if(O.bolasMode<3&&u.hero&&u.h->w.n[0]=='b'&&u.h->w.n[1]=='o'&&u.h->w.n[2]=='l'){U*b=nullptr;for(auto&t:V)if(!t.hero&&t.in&&!t.hidden&&!t.batHid&&t.range==0&&!t.grap&&!(O.bolasMode==2&&t.held)&&abs(t.zone-u.zone)<=1){bool melee=false;for(auto&o:V)if(o.hero&&o.in&&!o.down&&o.zone==t.zone)melee=true;if(melee)continue;if(!b||t.tier>b->tier)b=&t;}if(b)return b;}
  if(O.focus==1){for(auto&t:V)if(!t.hero){if(t.in&&!t.hidden&&abs(t.zone-u.zone)<=u.range)return &t;break;}}
  if(O.focus==3){U*b=nullptr;for(auto&t:V)if(!t.hero&&t.in&&!t.hidden&&t.sp!=GOB&&abs(t.zone-u.zone)<=u.range&&(!b||t.hp<b->hp))b=&t;if(b)return b;}
  if(O.focus==2){int me=(int)(&u-&V[0]);int nh_=0;for(auto&t:V)if(t.hero)nh_++;vector<U*>c;for(auto&t:V)if(!t.hero&&t.in&&!t.hidden&&abs(t.zone-u.zone)<=u.range)c.push_back(&t);if(!c.empty())return c[me%c.size()];return nullptr;}
  U*b=nullptr;int bs=1e9;for(auto&t:V){if(t.hero||!t.in||t.hidden||t.batHid)continue;int dz=abs(t.zone-u.zone);if(dz>u.range)continue;
   if(!hurtable(u,t)&&!O.symbol&&!O.ghostHalf)continue;int sc=t.hp+t.arm*2;if(!hurtable(u,t))sc+=8;if(sc<bs){bs=sc;b=&t;}}return b;}
static int nearestZone(U&u,bool wantHero){int bz=-99,bd=99;for(auto&t:V){if(t.hero!=wantHero||!t.in||(t.hero&&t.down)||t.hidden||(t.hero&&t.hHid&&!O.found))continue;if(!wantHero&&!hurtable(u,t)&&!O.symbol&&!O.ghostHalf)continue;int dz=abs(t.zone-u.zone);if(dz<bd){bd=dz;bz=t.zone;}}return bz;}
static void condStart(U&u){u.ap=u.apMax+u.bonusAP;u.bonusAP=0;if(u.stun)u.ap-=2;if(u.ghoul==2)u.ap-=2;else if(u.ghoul==1)u.ap-=1;if(u.ap<0)u.ap=0;}
static void condEnd(U&u){u.pois=u.stun=u.froz=u.ghoul=u.grap=u.armHurt=0;if(O.burnMode<2&&!O.burnFix)u.burn=0;}
static void equip(U&u,const Wpn&w){const Hero&h=*u.h;bool was=u.burst;if(was)u.gunLoaded=u.loaded;int at=w.reflex?h.refl:h.body;u.attr=at;u.atk=at+h.skAtk+h.wm;u.ds=w.ds;u.db=w.db+at+h.wmd+(O.wmDmg?h.wm:0);
  u.wap=w.ap;u.aim=w.aim;u.range=w.range;u.light=w.light;u.ign1=w.ign1;u.reflexW=w.reflex;u.reload=w.reload;u.burst=w.burst;u.loaded=w.burst?u.gunLoaded:true;}
static int burstZone(const U&u,int range,int*foes=nullptr){ // the best zone to shoot, or -99
  int bz=-99;double bs=0;for(int z=u.zone-range;z<=u.zone+range;z++){double s=0,a=0;int n=0;for(auto&t:V){if(!t.in||t.zone!=z)continue;if(!t.hero){if(!t.hidden&&!t.batHid){s+=min(5,t.hp);n++;}}else if(&t!=&u||!O.spareSelf)a+=t.down?99:5;}
    if(a>0&&(O.hitAllies<=0||s<a*O.hitAllies))continue;s-=a;if(s>bs){bs=s;bz=z;if(foes)*foes=n;}}return bz;}
static bool burstTurn(U&u){ // true: the turn is over. false: go on with the weapon in hand
  Hero&h=*u.h;int n=0,g=0;
  if(!u.burst){if(burstZone(u,h.w.range,&n)==-99||n<2||u.ap<5+(u.gunLoaded?0:1))return false;u.ap-=2;equip(u,h.w);}
  while(g++<8&&anyFoe()){
    if(u.jam){if(u.ap<2)break;u.ap-=2;u.jam=0;u.loaded=true;}
    int z=burstZone(u,u.range);
    if(z==-99){int nz=nearestZone(u,false);if(nz==-99)break;int c=2+(h.armor>=3?1:0)+(u.froz?1:0)+(u.prone?1:0);bool far=abs(nz-u.zone)>u.range,ally=false;for(auto&o:V)if(o.hero&&&o!=&u&&o.in&&o.zone==u.zone)ally=true;
      if(far||(nz==u.zone&&!ally&&u.ap>=c+u.wap+(u.loaded?0:1))){if(u.grap||u.ap<c)break;u.ap-=c;u.prone=false;leave(u,u.zone+(far&&nz>u.zone?1:-1));if(u.down||!u.in)return true;continue;} // closer, or one step back from the enemies
      if(h.side&&u.ap>=2){u.ap-=2;equip(u,*h.side);return false;}break;}
    if(!u.loaded){if(u.ap<O.reloadAP)break;u.ap-=O.reloadAP;u.loaded=true;}
    if(u.ap<u.wap)break;int aim=min(u.aim,max(0,u.ap-u.wap-O.reloadAP));u.ap-=aim+u.wap;
    int nr=u.nextRoll;bool av=u.advNext,hi=u.hHid;SH={true,d(20),d(20),d(u.ds),d(u.ds)};gRolls++;
    for(size_t i=0,m=V.size();i<m;i++){U&t=V[i];if(!t.in||t.zone!=z||t.hidden||t.batHid||(&t==&u&&O.spareSelf))continue;u.nextRoll=nr;u.advNext=av;u.hHid=hi;SH.on=true;strike(u,t,aim,false);gRolls--;SH.on=false;}
    u.nextRoll=0;u.advNext=u.hHid=false;u.loaded=false;if(!u.in||u.down)return true;}
  if(!u.loaded&&!u.jam&&u.ap>=O.reloadAP){u.ap-=O.reloadAP;u.loaded=true;}
  return true;}
static void doTurnHero(U&u,bool last){
  Hero&h=*u.h;  if(!last)condStart(u);else u.ap=5;
  if(!last&&h.apRush&&!u.rushUsed){u.rushUsed=true;u.ap+=2;}
  if(!last&&h.quickRec1&&!u.quickOnce&&u.hp<=u.mx-O.qr){u.quickOnce=1;u.hp=min(u.mx,u.hp+O.qr);}
  if(!last&&h.secondWind&&!u.windUsed&&u.hp<=u.mx-O.swN*O.swD*3/4){u.windUsed=true;u.hp=min(u.mx,u.hp+dice(O.swN,O.swD));}
  u.acted=true;int keep=0;u.nAtk=0;
  if(!last&&h.battlefield&&u.ap>=1){U*b=nullptr;for(auto&o:V)if(o.hero&&o.in&&!o.down&&&o!=&u&&abs(o.zone-u.zone)<=1&&o.bonusAP==0&&(!b||(o.wap==3)>(b->wap==3)||((o.wap==3)==(b->wap==3)&&o.ds+2*o.db>b->ds+2*b->db)))b=&o;if(b){b->bonusAP=1;u.ap--;}}
  if(u.jam&&u.ap>=2){u.ap-=2;u.jam=0;u.loaded=true;}
  if(!last&&O.sanity&&u.ap>=2)for(auto&o:V)if(o.fled){u.ap-=2;gRolls++;if(d(20)+h.soc>=O.calmDC){o.fled=false;o.in=true;o.san=O.backSan;o.zone=u.zone;}break;}
  // help the fallen
  if(!last){
    for(auto&o:V){if(!o.hero||!o.down||o.dead||o.zone!=u.zone||&o==&u)continue;
      if(u.ap<2)break; if(u.potions<=0&&u.minor>0){u.minor--;gPot++;u.ap-=2;o.down=false;o.hp=min(o.mx,dice(O.minN,O.minD));if(!O.burnFix)o.burn=0;o.fresh=true;break;} if(u.potions>0){u.potions--;gPot++;u.ap-=2;o.down=false;o.hp=min(o.mx,dice(O.potN,O.potD));if(!O.burnFix)o.burn=0;o.fresh=true;break;}
      if(!O.noFirstAid&&(h.firstAider||!O.healerOnly)){u.ap-=2;gRolls++;gAid++;int fx=(h.fieldExpert&&!u.fieldUsed)?2:0;u.fieldUsed=true;if(d(20)+h.mind+h.med+fx>=10){o.down=false;o.hp=1;o.fresh=true;}break;}
    }
    if(u.potions>0&&u.hp<=O.potAt&&u.ap>=2){u.potions--;gPot++;u.ap-=2;u.hp=min(u.mx,u.hp+dice(O.potN,O.potD));}
    else if(u.minor>0&&u.hp<=O.potAt&&u.ap>=2){u.minor--;gPot++;u.ap-=2;u.hp=min(u.mx,u.hp+dice(O.minN,O.minD));}
    if(h.quickFix&&u.ap>=5){U*w=nullptr;for(auto&o:V)if(o.hero&&o.in&&abs(o.zone-u.zone)<=O.hwR&&!o.fixUsed&&(o.down||o.hp<=o.mx-3*O.qfN)&&(!w||o.hp<w->hp))w=&o;if(w){w->fixUsed=1;u.ap-=2;w->down=false;w->hp=min(w->mx,w->hp+dice(O.qfN,4));}}
  }
  if(!last&&h.inspire&&!u.inspUsed&&u.ap>=2&&O.insp==1){int k=0;for(auto&o:V)if(o.hero&&o.in&&!o.dead&&&o!=&u&&abs(o.zone-u.zone)<=1&&(o.down||o.hp<o.mx))k+=o.down?3:1;if(k>=3){u.inspUsed=true;u.ap-=2;for(auto&o:V)if(o.hero&&o.in&&!o.dead&&&o!=&u&&abs(o.zone-u.zone)<=1){if(o.down)o.down=false;o.hp=min(o.mx,o.hp+1);}}}
  if(!last&&h.inspire&&!u.inspUsed&&u.ap>=2&&O.insp==2){U*w=nullptr;for(auto&o:V)if(o.hero&&o.in&&!o.dead&&&o!=&u&&(o.down||o.hp<=o.mx-4*O.inspN)&&(!w||o.hp<w->hp))w=&o;if(w){u.inspUsed=true;u.ap-=2;w->down=false;w->hp=min(w->mx,w->hp+dice(O.inspN,O.inspDie));}}
  if(!last&&h.inspire&&!u.inspUsed&&u.ap>=2&&O.insp==0)for(auto&o:V)if(o.hero&&o.in&&o.down&&!o.dead&&&o!=&u){u.inspUsed=true;u.ap-=2;o.down=false;o.hp=1;break;}
  if(!last&&h.motiv&&!u.used2&&u.ap>=5){int k=0;for(auto&o:V)if(o.hero&&o.in&&!o.down&&&o!=&u&&abs(o.zone-u.zone)<=1)k++;if(k>=2){u.used2=true;u.ap-=2;for(auto&o:V)if(o.hero&&o.in&&!o.down&&&o!=&u&&abs(o.zone-u.zone)<=1)o.advNext=true;}} // Motivation
  auto putOut=[&](U&o){u.ap-=2;if(O.putRoll){gRolls++;int b=!O.endCond?max(max(h.body,h.refl),max(h.mind+h.med,0)):&o==&u?h.body:h.mind+h.med;if(d(20)+b<10)return;}o.burn=0;};
  if(O.burnFix&&!last&&u.burn&&u.ap>=5&&u.hp<=3)putOut(u);
  if(O.burnFix&&!last)for(auto&o:V)if(o.hero&&o.in&&o.down&&o.burn&&o.zone==u.zone&&u.ap>=2){putOut(o);if(O.putRoll&&o.burn&&u.ap>=2)putOut(o);break;}
  if(h.storm&&!u.stormUsed&&u.ap>=3){int c=0;for(auto&t:V)if(!t.hero&&t.in&&!t.hidden&&abs(t.zone-u.zone)<=2)c++;if(c>=3){u.stormUsed=true;u.ap-=3;strikeAll(u,[&](U&t){return !t.hero&&!t.hidden&&abs(t.zone-u.zone)<=2;},[](U&){});}}
  if(h.arcane&&!u.arcUsed&&u.ap>=2&&u.arm<3){u.arcUsed=true;u.arcOn=true;u.ap-=2;}
  if(h.rally&&u.ap>=5&&!last){u.ap-=2;for(auto&o:V)if(o.hero&&o.in&&!o.down&&&o!=&u&&abs(o.zone-u.zone)<=1)o.nextRoll=max(o.nextRoll,O.rallyN);}
  if(h.morale&&u.ap>=3&&!last&&!pickFoe(u)&&nearestZone(u,false)!=-99&&u.ap<2+u.wap){U*w=nullptr;for(auto&o:V)if(o.hero&&o.in&&!o.down&&&o!=&u&&o.nextRoll<3)w=&o;if(w){gRolls++;u.ap-=3;if(d(20)+h.morale>=10)w->nextRoll=max(w->nextRoll,3);}}
  static long hwKey=-1;if(h.healWave&&u.ap>=5&&!(O.hwOnce&&hwKey==R0*1000+curR)){U*w=nullptr;for(auto&o:V)if(o.hero&&o.in&&abs(o.zone-u.zone)<=O.hwR&&(o.down||o.hp<=o.mx-O.hw)&&(!w||o.hp<w->hp))w=&o;if(w){u.ap-=2;if(w->down)w->down=false;w->hp=min(w->mx,w->hp+O.hw);hwKey=R0*1000+curR;}}
  if(h.exploit&&u.ap>=5&&!last){U*w=nullptr;for(auto&t:V)if(!t.hero&&t.in&&!t.hidden&&!t.batHid&&(!w||t.hp>w->hp))w=&t;if(w&&w->hp>=8){gRolls++;u.ap-=2;if(d(20)+h.mind>=10)w->exposed=2;}}
  if(h.counter||(O.dodge==2&&h.dodgeSk>0)||(O.smart&&h.evasion&&!u.evasUsed))keep=1;
  if(O.bomb&&h.bombs>0&&!u.used3&&!last&&u.ap>=2){int bz=-99,bc=0;for(int z=u.zone-1;z<=u.zone+1;z++){int c=0;bool ally=false;for(auto&t:V){if(t.zone!=z||!t.in)continue;if(t.hero&&!t.dead)ally=true;else if(!t.hero&&!t.hidden)c++;}if(!ally&&c>bc){bc=c;bz=z;}}
    if(bc>=(O.bomb==2?2:1)){u.used3=true;u.ap-=2;gRolls++;int ro=d(20);int left=O.bomb==1?1:99;for(size_t i=0;i<V.size();i++){U&t=V[i];if(t.hero||!t.in||t.hidden||t.zone!=bz||left<=0)continue;left--;if(O.bombHalf&&h.bombs!=3&&!(ro!=1&&(ro==20||ro+u.atk>=t.def+auraDef(t)))){hurt(t,max(1,max(1,dice(O.bombN,h.bombs==2?6:4)-min(3,t.arm))/2),false,h.bombs==2,false,&u);continue;}if(ro!=1&&(ro==20||ro+u.atk>=t.def+auraDef(t))){if(h.bombs==3){if(O.flashStun)t.stun=1;else t.ghoul=1;continue;}int dm=dice(O.bombN,h.bombs==2?6:4);dm=max(1,dm-min(3,t.arm));bool fire=h.bombs==2;if(!fire)t.froz=2;else if(O.bombBurn&&!t.burn){t.burn=1;t.burnAge=curR;}hurt(t,dm,false,fire,false,&u);}}}}
  if(O.kite&&u.range>=2&&!last){int nd=99,nz=0;for(auto&t:V)if(!t.hero&&t.in&&!t.hidden){int dz=abs(t.zone-u.zone);if(dz<nd){nd=dz;nz=t.zone;}}if(nd<=1&&u.ap>=2+u.wap&&!u.grap&&u.zone>-O.maxZ){u.ap-=2;leave(u,u.zone-1);if(u.down||!u.in)return;}}
  if(O.calm&&!last)for(auto&t:V)if(!t.hero&&t.in&&!t.hidden&&t.hp*2<t.mx&&(t.sp==HARPY||t.sp==TROLL||t.sp==MINO)&&abs(t.zone-u.zone)<=(t.sp==MINO?0:1))while(t.in&&u.ap>=2){u.ap-=2;gRolls++;if(d(20)+(t.sp==MINO?h.body:h.soc)+O.calm>=15)t.in=false;}
  if(h.w.burst&&burstTurn(u)){condEnd(u);return;}
  // move if needed
  U*t=pickFoe(u);bool charged=false;int guard=0;
  while(!t&&guard++<4){int z=nearestZone(u,false);if(z==-99)break;if(z==u.zone){break;}
    int c=2+(u.arm>=3&&h.armor>=3?1:0)+(u.froz?1:0);if(h.fastMove&&guard==1)c=1;if(O.standFirst&&u.prone){if(u.ap<c+1)break;u.ap--;u.prone=false;}
    if(h.charge&&u.range==0&&abs(z-u.zone)==1&&u.ap>=4+(c-2)&&u.wap==3){charged=true;c=c-1;}
    if(u.grap||u.ap<c)break;u.ap-=c;leave(u,u.zone+(z>u.zone?1:-1));if(u.down||!u.in)return;t=pickFoe(u);}
  if(u.prone&&u.ap>=1&&!last){int n0=u.ap/u.wap,n1=(u.ap-1)/u.wap;if(n1==n0){u.ap--;u.prone=false;}}
  int g2=0;
  while(t&&g2++<8){
    if(u.reload&&!u.loaded){if(u.ap>=O.reloadAP){u.ap-=O.reloadAP;u.loaded=true;}else break;}
    if(u.jam){if(u.ap>=2){u.ap-=2;u.jam=0;u.loaded=true;}else break;}
    if(!hurtable(u,*t)&&!(O.ghostHalf&&!O.symbol)){if(u.ap>=2){u.ap-=2;u.blessed=true;}else break;}
    if(O.pool&&!last){int m=u.ap%u.wap,need=u.wap-m;if(m>0&&need<=gPool&&!u.reload){gPool-=need;u.ap+=need;}}
    if(u.ap<u.wap)break;
    int n=u.ap/u.wap;int hk=0;if(O.hide&&!last&&h.hider){bool e=false;for(auto&q:V)if(!q.hero&&q.in&&q.zone==u.zone)e=true;if(!e){hk=2;while(n>1&&u.ap-n*u.wap<2)n--;}}int left=O.pool&&!u.reload?0:u.ap-n*u.wap-keep-hk;if(u.reload)left=max(0,u.ap-u.wap-O.reloadAP);if(left<0)left=0;int aim=min(left,u.aim);if(O.aidSpare&&!last&&left>=2){for(auto&o:V)if(o.hero&&o.in&&!o.dead&&&o!=&u&&o.zone==u.zone&&(o.down||o.hp*10<=o.mx*O.aidSpare)){aim=min(aim,left-2);break;}}
    u.ap-=aim+u.wap;strike(u,*t,aim,false);if(u.reload)u.loaded=false;
    if(!u.in||(u.down&&!last))return;
    t=pickFoe(u);
    if(!t&&anyFoe()){int z=nearestZone(u,false);int c=2+(h.armor>=3?1:0)+(u.froz?1:0);if(O.standFirst&&u.prone){if(u.ap<c+1+u.wap)break;u.ap--;u.prone=false;}if(z!=-99&&!u.grap&&u.ap>=c+u.wap&&z!=u.zone){u.ap-=c;leave(u,u.zone+(z>u.zone?1:-1));if(u.down)return;t=pickFoe(u);}else break;}
  }
  if(O.hide&&!last&&h.hider&&u.ap>=2&&!u.down&&u.in){bool e=false;for(auto&q:V)if(!q.hero&&q.in&&q.zone==u.zone)e=true;if(!e){u.ap-=2;gRolls++;if(d(20)+h.refl+h.stealth>=O.hide)u.hHid=true;}}
  if(u.reload&&!u.loaded&&u.ap>=O.reloadAP){u.ap-=O.reloadAP;u.loaded=true;}
  if(O.aidSpare&&!last)while(u.ap>=2){U*w=nullptr;for(auto&o:V)if(o.hero&&o.in&&!o.dead&&&o!=&u&&o.zone==u.zone&&(o.down||o.hp<=o.mx-2)&&(!w||o.hp<w->hp))w=&o;if(!w)break;u.ap-=2;gRolls++;gAid++;if(d(20)+h.mind+h.med>=10){if(w->down){w->down=false;w->hp=1;}else w->hp=min(w->mx,w->hp+dice(O.aidN,4));}}
  if(h.command&&!last&&u.ap>=1){for(auto&o:V)if(o.hero&&o.in&&!o.down&&&o!=&u&&abs(o.zone-u.zone)<=O.cmdR&&o.range==0&&!o.grap){bool foe=false;for(auto&t:V)if(!t.hero&&t.in&&t.zone==o.zone)foe=true;int z=nearestZone(o,false);if(!foe&&z!=-99&&z!=o.zone&&abs(z-o.zone)==1){u.ap--;leave(o,z);break;}}}
  if(O.pool&&!last){int g=min(u.ap,6-gPool);if(g>0){gPool+=g;u.ap-=g;}}
  condEnd(u);
}
static U* pickHero(U&u,int rng){static int packR=-1,packT=-1; vector<U*> c;for(auto&t:V)if(t.hero&&t.in&&!t.down&&!t.hHid&&abs(t.zone-u.zone)<=rng)c.push_back(&t);if(c.empty())return nullptr;
  if((u.sp==RAT||(u.sp==GOB&&O.gobSwarm))&&O.foeTarget==0&&O.swarm==1){if(packR!=curR*1000+(int)(R0%997)||packT<0||!V[packT].in||V[packT].down||abs(V[packT].zone-u.zone)>rng){packR=curR*1000+(int)(R0%997);packT=(int)(c[d((int)c.size())-1]-&V[0]);}return &V[packT];}
  if(O.foeTarget==1||(u.sp==RAT&&O.swarm==0)){U*b=c[0];for(auto*x:c)if(x->hp<b->hp)b=x;return b;}
  return c[d((int)c.size())-1];}
static void doTurnFoe(U&u){
  condStart(u);if(u.quickOnce){u.quickOnce--;u.ap+=2;}if(u.sp==SKEL&&u.stun)u.ap+=2;u.acted=true;u.nAtk=0;
  if(u.sp==TROLL&&!(O.specials&&u.fireHit))u.hp=min(u.mx,u.hp+O.trollH);u.fireHit=false;u.batHid=false;
  if(u.sp==HARPY&&!u.used1){u.used1=true;U*t=pickHero(u,9);if(t){gRolls++;if(d(20)+t->h->soc+t->h->insight<15)t->stun=1;}}
  if((u.sp==BKING||u.sp==NECRO||u.sp==HAG)&&!u.used1){u.used1=true;int z=u.zone;int g=u.grp;for(int i=0;i<2;i++){U m=mkFoe(u.sp==NECRO?SKEL:u.sp==HAG?RAT:SKEL,z,g);m.apMax=3;V.push_back(m);}}
  if(u.jam&&u.ap>=2){u.ap-=2;u.jam=0;u.loaded=true;}
  if(u.sp==SHAMAN&&!u.used1){U*w=nullptr;for(auto&o:V)if(!o.hero&&o.in&&&o!=&u&&o.hp<o.mx&&(!w||o.mx-o.hp>w->mx-w->hp))w=&o;if(w&&w->mx-w->hp>=3&&u.ap>=2){u.used1=true;u.ap-=2;w->hp=min(w->mx,w->hp+dice(O.shamN,6));}}
  if(u.sp==CULT&&!u.used1&&u.ap>=3){U*t=pickHero(u,2);if(t){u.used1=true;u.ap-=3;int s=u.ds,b=u.db,r=u.range;bool m=u.magic;u.ds=6;u.db=1;u.range=2;u.magic=true;strike(u,*t,0,false);u.ds=s;u.db=b;u.range=r;u.magic=m;}}
  if(u.sp==HMAGE&&!u.used1&&u.ap>=3){int bz=-1,bc=0;for(int z=-3;z<8;z++){int c=0;for(auto&t:V)if(t.hero&&t.in&&!t.down&&t.zone==z&&abs(z-u.zone)<=2)c++;if(c>bc){bc=c;bz=z;}}
    if(bc>0){u.used1=true;u.ap-=3;int s=u.ds,b=u.db;u.ds=4;u.db=0;u.magic=true;strikeAll(u,[&](U&t){return t.hero&&!t.down&&t.zone==bz;},[](U&t){t.froz=2;});u.ds=s;u.db=b;u.magic=false;}}
  if(O.specials&&u.sp==GUARD&&!u.used1&&u.ap>=2){int sh=0;for(auto&o:V)if(!o.hero&&o.sp==GUARD&&o.used1)sh++;if(!(O.guardOnce&&sh>0)&&sh<O.guardMax){u.used1=true;u.ap-=2;u.shout=curR+1;}}
  if(O.specials&&u.sp==SPIDER&&!u.used1&&u.ap>=5){U*t=pickHero(u,0);if(t){u.used1=true;gRolls++;}}
  if(u.hidden&&u.sp==ASSN){int z=nearestZone(u,true);if(z!=-99&&z!=u.zone&&u.ap>=2&&abs(z-u.zone)<=1){u.ap-=2;u.zone=z;}}
  int g=0;
  while(g++<8){
    U*t=pickHero(u,u.range);
    if(!t){int z=nearestZone(u,true);if(z==-99)break;int c=((u.tier<=1)?O.smallMove:2)+(u.froz?1:0)-(u.mover?1:0);int disc=((u.sp==BOAR||u.sp==MINO)&&!u.used2)?1:0;if(u.sp==MINO)disc=1;
      if(O.standFirst&&u.prone){if(u.grap||u.ap<c+1)break;u.ap--;u.prone=false;}if(u.grap||u.ap<c)break;if(disc&&u.ap>=c+u.wap-1&&abs(z-u.zone)==1){u.ap-=c-1;u.used2=true;}else u.ap-=c;leave(u,u.zone+(z>u.zone?1:-1));if(!u.in)return;continue;}
    if(u.ap<u.wap)break;
    if(u.prone){int n0=u.ap/u.wap,n1=(u.ap-1)/u.wap;if(n1==n0){u.ap--;u.prone=false;}}
    int aim=0;if(u.sp==ARCHER&&!u.used1){u.used1=true;aim=2;}
    if(O.foeAim&&aim==0){int n=u.ap/u.wap;aim=min(u.aim,u.ap-n*u.wap);u.ap-=aim;}
    u.ap-=u.wap;strike(u,*t,aim,false);if(!u.in)return;u.used2=false;
  }
  condEnd(u);
}
static bool phaseCheck(U&u){return u.sp==NECRO&&u.in&&!u.phase&&u.hp*2<=u.mx;}
static bool fight(vector<Hero*>&P,vector<U> foes,Res&R,vector<int>*hpIO=nullptr,vector<int>*potIO=nullptr){
  R0++;gPool=0;V.clear();V.reserve(400);wi=0;for(size_t i=0;i<P.size();i++){U u=mkHero(P[i]);if(hpIO)u.hp=(*hpIO)[i];if(potIO)u.potions=(*potIO)[i];if(O.spread)u.zone=-(int)(i%2);V.push_back(u);}
  for(auto&f:foes)V.push_back(f);
  gRolls=gPot=gBurnDeaths=0;gDowns=0;
  size_t nh=P.size(),rolled=nh;map<int,double> kind;vector<pair<double,int>> ord; // who acts when: Initiative, place in V
  for(size_t i=0;i<nh;i++)ord.push_back({d(20)+P[i]->mind+(P[i]->tacAware?2:0)+0.5+d(100)/1000.0,(int)i});
  auto rollFoes=[&](){ // every enemy rolls its own Initiative, new ones in the round they arrive
    for(;rolled<V.size();rolled++){const U&f=V[rolled];double x=d(20)+(f.tier>=4?2:0)+d(100)/1000.0;if(O.kindInit)x=kind.insert({f.grp,x}).first->second;ord.push_back({x-rolled*1e-6,(int)rolled});}
    sort(ord.rbegin(),ord.rend());};
  if(O.sanity){if(O.sanRule)memset(SEEN,0,sizeof SEEN);if(!O.sanKeep){memset(SEEN,0,sizeof SEEN);for(int&x:SAN)x=O.sanity;}for(size_t i=0;i<nh;i++)V[i].san=SAN[i];for(int k=0;k<O.shock;k++)for(size_t i=0;i<nh;i++)loseSanity(V[i]);seeHorrors();}long fled0=gFled;
  rollFoes();int r=0;
  int waveSize=(int)foes.size();
  for(r=1;r<=O.maxR&&(anyFoe()||wi<WV.size())&&anyHero();r++){
    {int alive=0;for(size_t i=nh;i<V.size();i++)if(V[i].in)alive++;
     if(r>1&&wi<WV.size()&&(alive==0||(O.waveAt&&alive*O.waveAt<=waveSize))){int zc[64]={0},bz=0;for(size_t i=0;i<nh;i++)if(V[i].in&&!V[i].down&&V[i].zone>=-20&&V[i].zone<40)zc[V[i].zone+20]++;for(int z=0;z<60;z++)if(zc[z]>zc[bz+20])bz=z-20;
       for(U f:WV[wi]){f.grp+=100*(int)(wi+1);f.zone+=bz;V.push_back(f);}
       waveSize=(int)WV[wi].size();wi++;
       for(size_t i=0;i<nh;i++){U&u=V[i];if(!u.in)continue;if(O.waveRefresh){u.brutalUsed=u.toughUsed=u.inspUsed=u.rushUsed=u.windUsed=u.precUsed=u.evasUsed=u.stepUsed=u.fieldUsed=u.assUsed=u.lastUsed=false;u.fixUsed=0;u.arcUsed=false;}
         if(O.waveHeal){int h=O.waveHeal>0?O.waveHeal:u.mx/(-O.waveHeal);if(u.down){u.down=false;u.hp=0;u.prone=true;}u.hp=min(u.mx,u.hp+h);}}}}
    if(O.refr&&r>1&&(r-1)%O.refr==0)for(auto&u:V){if(u.hero){u.brutalUsed=u.toughUsed=u.inspUsed=u.rushUsed=u.windUsed=u.precUsed=u.evasUsed=u.stepUsed=u.lastUsed=u.used2=false;u.quickOnce=0;}else if(u.sp!=ZOMB&&u.sp!=ASSN)u.used1=false;}
    curR=r;for(auto&u:V){u.react=true;u.relent=u.extraReact;}for(auto&u:V)if(u.exposed>0)u.exposed--;
    if(O.specials)for(size_t i=nh,nn=V.size();i<nn;i++)if(V[i].in&&V[i].shout==r){int z=V[i].zone,g=V[i].grp;V[i].shout=0;for(int k=0;k<2;k++)V.push_back(mkPlain(0,1,z,g));}
    if(rolled<V.size())rollFoes();
    seeHorrors();
    for(auto&o:ord){ if((!anyFoe()&&wi>=WV.size())||!anyHero())break;
      if(!anyFoe()){ if(V[o.second].hero){U&u=V[o.second];if(u.in&&!u.down&&O.lull){R.turns++;condStart(u);u.acted=true;while(u.ap>=2){U*w=nullptr;for(size_t i=0;i<nh;i++){U&q=V[i];if(&q!=&u&&q.in&&!q.dead&&q.zone==u.zone&&(q.down||q.hp<=q.mx-2)&&(!w||q.hp<w->hp))w=&q;}if(!w)break;u.ap-=2;gRolls++;if(d(20)+u.h->mind+u.h->med>=10){if(w->down){w->down=false;w->hp=1;}else w->hp=min(w->mx,w->hp+d(4));}}}} continue;}
      if(V[o.second].hero){U&u=V[o.second];int before[8];bool dn[8];for(size_t i=0;i<nh&&i<8;i++){before[i]=V[i].hp;dn[i]=V[i].down;}struct Rec{int*b;bool*dn;size_t nh;~Rec(){for(size_t i=0;i<nh&&i<8;i++)if(V[i].h->quickRec&&V[i].in&&!V[i].down&&V[i].hp>b[i])V[i].hp=min(V[i].mx,V[i].hp+1);}}rec{before,dn,nh};if(O.surprise<0&&r==1)continue;if(u.fled)gFledTurns++;if(u.in&&!u.down){R.turns++;doTurnHero(u,false);if(u.h->heroic&&!u.heroUsed&&r>=2&&anyFoe()&&u.in&&!u.down){u.heroUsed=true;R.turns++;doTurnHero(u,false);}} }
      else if(!V[o.second].hero&&V[o.second].in&&!(O.surprise>0&&r==1)){R.turns++;doTurnFoe(V[o.second]);}}
    for(size_t i=nh;i<V.size();i++)if(phaseCheck(V[i])){V[i].phase=true;V[i].hp=min(V[i].mx,V[i].hp+dice(O.phN,6));doTurnFoe(V[i]);}
    auto burnTick=[&](){for(auto&u:V)if(u.in&&u.burn){if(O.burnFix&&u.burnAge<r){if(O.downGrace&&u.hero&&u.down&&u.downAge>=r)continue;hurt(u,1,false,true,true,nullptr);}else if(!O.burnFix)hurt(u,1,false,true,true,nullptr);}};
    auto lair=[&](){for(size_t i=nh;i<V.size();i++)if(V[i].in&&(V[i].sp==DRAGON||V[i].sp==HAG)&&(r%O.lairEvery)==0){int bz=0,bc=0;for(int z=-3;z<8;z++){int c=0;for(auto&t:V)if(t.hero&&t.in&&!t.down&&t.zone==z)c++;if(c>bc){bc=c;bz=z;}}
        if(bc)for(auto&t:V)if(t.hero&&t.in&&t.zone==bz){if(V[i].sp==DRAGON){int x=max(1,d(O.lairDie)-min(3,t.arm+(t.arcOn?2:0)));hurt(t,x,false,true,false,nullptr);if(t.in){if(!t.burn)t.burnAge=r;t.burn=1;}}else t.prone=true;}}};
    if(O.burnMode>=1){burnTick();lair();}else{lair();burnTick();}
  }
  {bool nt=false,nf=true;for(size_t i=0;i<V.size();i++){if(V[i].hero&&!V[i].acted&&!V[i].down)nt=true;if(!V[i].hero&&V[i].acted)nf=false;}if(nt)R.noTurn++;if(nf)R.noFoe++;if(r-1==1)R.one++;if(r-1==2)R.two++;}
  R.n++;bool w=!anyFoe()&&wi>=WV.size();if(w)R.win++;else if(!anyHero())R.tpk++;else R.timeouts++;
  if(O.sanity){for(size_t i=0;i<nh;i++)SAN[i]=max(V[i].san,V[i].fled?O.backSan:0);if(gFled>fled0)gFledFights++;}
  int dd=0;double hp=0,mx=0;for(size_t i=0;i<nh;i++){if(V[i].dead)dd++;hp+=max(0,V[i].hp);mx+=V[i].mx;if(hpIO)(*hpIO)[i]=V[i].dead?-1:V[i].hp;if(potIO)(*potIO)[i]=V[i].potions;}
  R.deaths+=dd;R.downs+=gDowns;if(gDowns)R.fightsDown++;R.rounds+=r-1;R.hpLeft+=hp/mx;R.pot+=gPot;R.rolls+=gRolls;R.burnDeaths+=gBurnDeaths;return w;}
static vector<U> enc(vector<pair<int,int>> l){vector<U> f;int g=0;for(auto&p:l){for(int i=0;i<p.second;i++){int z=O.dist+((p.first==ARCHER||p.first==HMAGE||p.first==SHAMAN||p.first==CULT)?1:0);f.push_back(mkFoe(p.first,z,g));}g++;}return f;}
static void twistIt(U&u,int k){if(k==1)u.arm=min(3,u.arm+1);if(k==2)u.apMax++;if(k==3)u.venom=true;if(k==4)u.fiery=true;if(k==5){u.mx=u.mx*3/2;u.hp=u.mx;u.pushy=true;}if(k==6)u.hidden=true;if(k==7)u.coward=true;if(k==8)u.leader=true;if(k==10)u.mover=true;if(k==11)u.quickOnce=1;if(k==12){u.mx=u.mx*3/2;u.hp=u.mx;}}
static vector<U> encP(int tier,int wt,int n){vector<U> f;for(int i=0;i<n;i++)f.push_back(mkPlain(tier,wt,O.dist,0));return f;}
static void show(const char*n,const Res&R){printf("%-34s win %5.1f%%  a hero drops in %5.1f%%  downs/fight %4.2f  deaths %.2f  HP left %3.0f%%  rounds %4.1f  turns %4.0f  rolls %4.0f  potions %.1f%s\n",n,100.0*R.win/R.n,100.0*R.fightsDown/R.n,(double)R.downs/R.n,(double)R.deaths/R.n,100*R.hpLeft/R.n,(double)R.rounds/R.n,(double)R.turns/R.n,(double)R.rolls/R.n,(double)R.pot/R.n,R.timeouts?"  *":"");}
#include "parties.h"
int main(int c,char**v){return run(c,v);}
