// Test parties, encounters and the main table
static Hero mk(const char*n,int b,int r,int m,int so,int sk,int wm,Wpn w,int ar,bool sh,int hpB){Hero h;memset(&h,0,sizeof h);h.n=n;h.body=b;h.refl=r;h.mind=m;h.soc=so;h.skAtk=sk;h.wm=wm;h.w=w;h.armor=ar;h.shield=sh;h.hpB=hpB;h.potions=1;return h;}
static vector<Hero> party(int lvl,int kit){ // kit 0 = sensible armor, 3 = everyone takes free Plate
  Hero W=mk("Warrior",2,0,0,0,2,0,SWORD,2,true,3);W.shieldWall=true;
  Hero R=mk("Rogue",0,2,0,0,2,1,BOW,1,false,0);R.backstab=true;
  Hero M=mk("Mystic",0,0,2,0,2,0,FIREBOLT,1,true,3);M.med=2;M.firstAider=true;
  Hero L=mk("Leader",0,0,0,2,2,1,SWORD,2,true,0);L.rally=true;L.firstAider=true;
  if(lvl>=2){W.brutal=true;W.toughness=true;R.fastMove=true;}
  if(lvl>=3){W.counter=true;W.body=3;R.skAtk=4;M.healWave=true;M.skAtk=4;L.body=1;}
  if(lvl>=4){W.charge=true;W.hpB+=5;R.evasion=true;R.hpB+=5;M.arcane=true;M.hpB+=5;L.hpB+=5;}
  if(lvl>=5){W.lastStand=true;W.body=4;R.assassin=true;R.skAtk=6;M.storm=true;M.skAtk=6;L.battlefield=true;L.body=2;}
  if(kit==3){W.armor=R.armor=M.armor=L.armor=3;}
  return {W,R,M,L};}
static Res sim(vector<Hero>&H,const vector<U>&f,int N){vector<Hero*>P;for(auto&h:H)P.push_back(&h);Res R;for(int i=0;i<N;i++)fight(P,f,R);return R;}
struct E1{const char*n;vector<pair<int,int>> l;};
static vector<E1> ENC={{"1 Road ambush",{{BANDIT,3},{ARCHER,2}}},{"2 Wolf pack",{{WOLF,4},{BAT,4}}},{"3 Crypt",{{SKEL,6},{GHOST,1},{GHOUL,1}}},{"4 Goblin camp",{{GOB,7},{SHAMAN,1},{ORC,1}}},{"5 Cult ritual",{{CULT,3},{HMAGE,1},{SKEL,3}}},{"6 Spider nest",{{SPIDER,2},{RAT,6}}},{"7 Sellswords",{{MERC,1},{ARCHER,1},{BANDIT,2}}},{"8 Brute and band",{{OGRE,1},{SHAMAN,1},{GOB,5}}},{"9 Knife in the dark",{{ASSN,1},{BANDIT,2}}},{"10 The labyrinth",{{MINO,1},{BAT,4}}},{"11 Haunted mill",{{WRAITH,1},{SKEL,4}}},{"12 Harpy roost",{{HARPY,2},{BOAR,1},{BAT,3}}}};
static vector<E1> BOSS={{"Bandit King + 2 Bandits",{{BKING,1},{BANDIT,2}}},{"Necromancer + 4 Skeletons",{{NECRO,1},{SKEL,4}}},{"Young dragon + 4 Giant bats",{{DRAGON,1},{BAT,4}}},{"Swamp hag + 4 Giant rats",{{HAG,1},{RAT,4}}}};
static void table(const char*t,int lvl,int kit,int N){printf("\n== %s\n",t);auto H=party(lvl,kit);Res T;for(auto&e:ENC){auto R=sim(H,enc(e.l),N);show(e.n,R);T.n+=R.n;T.win+=R.win;T.fightsDown+=R.fightsDown;T.downs+=R.downs;T.deaths+=R.deaths;T.hpLeft+=R.hpLeft;T.rounds+=R.rounds;T.turns+=R.turns;T.rolls+=R.rolls;T.pot+=R.pot;}show("   ALL 12 RANDOM ENCOUNTERS",T);for(auto&e:BOSS){auto R=sim(H,enc(e.l),N);show(e.n,R);}}
static int THR[]={1,2,3,5,8,12};
static vector<int> POOL={RAT,BAT,WOLF,SPIDER,BOAR,SNAKE,BEAR,BANDIT,CULT,GUARD,ARCHER,HMAGE,MERC,ASSN,KNIGHT,SKEL,ZOMB,GHOUL,GHOST,WRAITH,GOB,SHAMAN,ORC,HARPY,OGRE,TROLL,MINO};
static vector<U> randEnc(int T){ // random bestiary group worth exactly T threat, at most 10 enemies
  for(int tr=0;tr<500;tr++){int left=T;vector<pair<int,int>> l;int cnt=0;
    while(left>0&&cnt<10){vector<int> ok;for(int s:POOL){U u=mkFoe(s,0,0);if(THR[u.tier]<=left)ok.push_back(s);}int s=ok[d(ok.size())-1];U u=mkFoe(s,0,0);left-=THR[u.tier];cnt++;bool f=false;for(auto&p:l)if(p.first==s){p.second++;f=true;}if(!f)l.push_back({s,1});}
    if(left==0)return enc(l);} return enc({{BOAR,T/3}});}
static Res budget(vector<Hero>&H,int T,int N){vector<Hero*>P;for(auto&h:H)P.push_back(&h);Res R;for(int i=0;i<N;i++)fight(P,randEnc(T),R);return R;}
static vector<Hero> same(Hero h,int n){return vector<Hero>(n,h);}
#include "starter_heroes.h"
static void v142();
static void v14(){O.lightOnce=true;O.dodge=2;O.burnMode=1;O.burnFix=true;O.putRoll=true;O.downGrace=true;O.ghostHalf=true;O.symbol=false;O.healerOnly=false;if(getenv("V142")){O.specials=true;O.heroReach=true;O.guardOnce=true;O.assn=7;O.wraith=1;O.tough=3;O.insp=2;O.inspDie=4;O.qr=2;O.noPush=true;O.dodgeCrit=true;}}
static void v142(){v14();O.specials=true;O.heroReach=true;O.guardOnce=true;O.assn=7;O.wraith=1;O.tough=3;O.insp=2;O.inspDie=4;O.qr=2;O.noPush=true;O.dodgeCrit=true;}
static void addR(Res&T,const Res&R){T.n+=R.n;T.win+=R.win;T.fightsDown+=R.fightsDown;T.downs+=R.downs;T.deaths+=R.deaths;T.hpLeft+=R.hpLeft;T.rounds+=R.rounds;T.turns+=R.turns;T.rolls+=R.rolls;T.pot+=R.pot;T.timeouts+=R.timeouts;T.noTurn+=R.noTurn;T.noFoe+=R.noFoe;T.one+=R.one;T.two+=R.two;}
// ---- v1.5 commands. Options as key=value on the command line.
static int thr(int sp){if(sp==ASSN)return 8;U u=mkFoe(sp,0,0);return u.sp==DRAGON?24:u.tier==5?20:THR[u.tier];}
static vector<U> randE(int T){for(int tr=0;tr<500;tr++){int left=T,cnt=0;vector<pair<int,int>> l;
    while(left>0&&cnt<10){vector<int> ok;for(int s:POOL)if(thr(s)<=left)ok.push_back(s);int s=ok[d(ok.size())-1];left-=thr(s);cnt++;bool f=false;for(auto&p:l)if(p.first==s){p.second++;f=true;}if(!f)l.push_back({s,1});}
    if(left==0)return enc(l);}return enc({{BOAR,T/3}});}
static Res bud(vector<Hero>&H,int T,int N){vector<Hero*>P;for(auto&h:H)P.push_back(&h);Res R;for(int i=0;i<N;i++)fight(P,randE(T),R);return R;}
static vector<Hero> altP(int L,int which){auto H=party(L,0);int at=L>=5?2:L>=3?1:0;
  if(which==1){H[0].w=GREATAXE;H[0].shield=false;H[1].w=RAPIER;H[1].shield=true;H[2]=mk("Archer",0,2+at,0,0,2,1,LONGBOW,1,false,L>=4?5:0);H[2].firstAider=true;H[2].med=2;}
  if(which==2){H[0].shieldWall=false;H[3].rally=false;H[2].firstAider=false;H[2].healWave=false;H[3].firstAider=false;H[1].w=KNIVES;H[2].storm=false;}
  for(auto&h:H){h.storm=false;h.fbMind=true;h.lvl=L;if(string(h.w.n)=="rapier"){h.w.ap=3;h.w.db=1;}}return H;}
template<class F> static Res three(int L,F fn){O.L=L;Res T;for(int k:{0,1,2}){auto H=altP(L,k);addR(T,fn(H));}return T;}
static double pc(const Res&R){return 100.0*R.fightsDown/R.n;}
static void ln(const char*n,const Res&R){printf("%-46s rounds %4.1f  turns %3.0f  win %5.1f%%  a hero drops %4.1f%%  downs %4.2f  HP left %2.0f%%  potions %.1f%s\n",n,(double)R.rounds/R.n,(double)R.turns/R.n,100.0*R.win/R.n,pc(R),(double)R.downs/R.n,100*R.hpLeft/R.n,(double)R.pot/R.n,R.timeouts?"  (never ends)":"");fflush(stdout);}
static map<string,string> KV;static double kv(const char*k,double def){return KV.count(k)?atof(KV[k].c_str()):def;}
static void rowSet(double m){static int B[]={3,6,10,14,20,30};O.useRow=true;for(int i=0;i<6;i++)O.row[i]=(int)(B[i]*m+0.5);}
static vector<int> ROWS[6]; // printed enemy HP by hero level
static void apply15(int L){v142();O.adv=1;O.wmDmg=1;O.maxR=150;O.L=L;
  O.perLvl=(int)kv("per",5);O.refr=(int)kv("refr",5);O.hb1=(int)kv("hb1",5);O.hb4=(int)kv("hb4",10);O.base=(int)kv("base",10);
  double m=KV.count("mul")?kv("mul",1):L<=2?kv("m1",2):L<=4?(L==3?kv("m3",4):kv("m4",4)):kv("m5",5);rowSet(m);
  O.potN=(int)kv("potN",2);O.potD=(int)kv("potD",6);O.minN=(int)kv("minN",1);O.minD=(int)kv("minD",6);O.potAt=(int)kv("potAt",6);O.bombN=(int)kv("bombN",2);
  O.qfN=(int)kv("qfN",1);O.inspN=(int)kv("inspN",1);O.swN=(int)kv("swN",1);O.qr=(int)kv("qr",4);O.hw=(int)kv("hw",2);O.aidN=(int)kv("aidN",1);O.brN=(int)kv("brN",1);O.prec=(int)kv("prec",2);
  O.aidSpare=(int)kv("aid",0);O.sanity=(int)kv("san",0);O.foeTarget=(int)kv("focus",0);O.shamN=(int)kv("shamN",2);O.phN=(int)kv("phN",3);O.lairEvery=(int)kv("lair",2);O.adv=(int)kv("adv",1);O.wmDmg=(int)kv("wmd",1);O.noPotion=kv("nopot",0)>0;O.hwOnce=kv("hwo",1)>0;O.hwR=(int)kv("hwr",0);O.cmdR=(int)kv("cmdr",1);O.foeAim=kv("foeaim",1)>0;O.kindInit=kv("kind",0)>0;O.guns=kv("guns",0)>0;O.calm=(int)kv("calm",0);O.oneRoll=(int)kv("oneroll",1);O.endCond=(int)kv("endcond",1);O.silent=(int)kv("silent",1);
  O.standFirst=O.dodge20=O.flashStun=O.allDice=true;O.reloadAP=(int)kv("rl",1);O.swD=(int)kv("swD",8);O.rallyN=(int)kv("rally",2);}
static int addT(int L){return L==1?0:L<=3?1:L-2;}
static int run(int c,char**v){int N=20000;string w=c>1?v[1]:"tab";for(int i=2;i<c;i++){string s=v[i];size_t e=s.find('=');if(e!=string::npos)KV[s.substr(0,e)]=s.substr(e+1);}
  N=(int)kv("N",20000);
  if(w=="tab"){int lo=(int)kv("L",1),hi=KV.count("L")?lo:5;for(int L=lo;L<=hi;L++){int add=addT(L);apply15(L);printf("\n== LEVEL %d  enemy HP %d/%d/%d/%d/%d/%d\n",L,O.row[0],O.row[1],O.row[2],O.row[3],O.row[4],O.row[5]);for(int q:{2,3,4})ln(q==2?"Easy":q==3?"Normal":"Hard",three(L,[&](vector<Hero>&H){return bud(H,4*(q+add),N);}));}}
#include "commands.h"
  return 0;}
