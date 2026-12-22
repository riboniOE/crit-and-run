// A second, simpler simulator, written from the printed pages only, to check the first one. It shares no code with fight_sim.cpp.
#include <random>
#include <vector>
#include <algorithm>
#include <cstdio>
#include <string>
struct Dice{std::mt19937_64 g{20261222};int operator()(int s){return std::uniform_int_distribution<int>(1,s)(g);}} die;
struct Weapon{int ap,sides,plus,maxAim,reach;bool light,thrownOrShot;};
struct Creature{
  // sheet
  bool isHero;int maxHp,defense,armor,toHit,attribute;Weapon w;int initBonus,medicine,apPerRound;
  // state
  int hp,ap,zone;bool down,out,prone,jammed,hadTurn,reactionReady,potion;int stunned,armBad,lessAp,slow,stuck,weak;int lightHits;int kind;bool usedSpecial,unseen;int helpArrives;
};
struct Tally{long fights=0,wins=0,dropFights=0,rounds=0;double hpLeft=0;};
static bool wraithHalf=false,oneShout=false,foesAim=true;static int roundNow=0;
static void clearAfterTurn(Creature&c){c.stunned=c.armBad=c.lessAp=c.slow=c.stuck=c.weak=0;}
static int damageAfterArmor(int raw,int armor){return std::max(1,raw-std::min(3,armor));}
static void applyDamage(Creature&t,int n,bool&dropped){
  if(t.isHero&&t.down){t.out=true;return;}
  t.hp-=n;if(t.hp<=0){t.hp=0;if(t.isHero){t.down=true;t.prone=true;dropped=true;}else t.out=true;}}
static void bodyPart(Creature&t,int part){
  if(part==1)t.stunned=1;if(part==2)t.armBad=1;if(part==3)t.lessAp=1;if(part==4)t.slow=1;if(part==5){t.prone=true;t.stuck=1;}if(part==6)t.weak=1;}
static void attack(Creature&a,Creature&t,int aim,bool isReaction,bool&dropped){
  bool melee=a.w.reach==0;int good=(a.unseen||(t.prone&&melee))?1:0,bad=a.armBad?1:0;a.unseen=false;
  int r=die(20);if(good!=bad){int again=die(20);r=good?std::max(r,again):std::min(r,again);}
  int total=r+a.toHit;
  if(a.weak&&(!a.isHero||melee))total-=2;                              // a Body penalty; enemies: -2 to Attack
  int def=t.defense;
  if(r==1){if(melee)a.prone=true;else a.jammed=true;return;}
  bool crit=r>=20-aim;
  if(!crit&&total<def)return;
  if(isReaction){int dodge=die(20)+(t.isHero?(t.defense-10-1):t.defense-10);if(dodge>=total)return;}   // hero Defense = 10+Reflex+shield
  if(a.kind==2&&!a.usedSpecial){a.usedSpecial=true;crit=true;}
  int dmg=die(a.w.sides)+(crit?die(a.w.sides):0)+a.w.plus;
  bool addAttr=!(a.isHero&&a.w.light&&a.lightHits>0);if(addAttr)dmg+=a.attribute;if(a.isHero&&a.w.light)a.lightHits++;
  if(a.isHero&&a.weak&&melee)dmg-=2;
  int part=0;if(r>=20-aim&&aim>0){part=die(6);if(part==6)dmg++;}
  int dealt=damageAfterArmor(dmg,t.armor);if(t.kind==3)dealt=std::max(1,dealt/2);
  if(a.kind==3)a.hp=std::min(a.maxHp,a.hp+(wraithHalf?dealt/2:dealt));
  applyDamage(t,dealt,dropped);
  if(part&&!t.out&&!t.down)bodyPart(t,part);}
static std::vector<Creature> all;
static void leaveZone(Creature&m,int to,bool&dropped){
  for(auto&o:all)if(o.isHero!=m.isHero&&!o.out&&!o.down&&o.zone==m.zone&&o.hadTurn&&o.reactionReady&&o.ap>=1&&o.w.reach==0){
    o.ap--;o.reactionReady=false;attack(o,m,0,true,dropped);if(m.out||m.down)return;}
  m.zone=to;
  for(auto&o:all)if(o.kind==1&&!m.out&&!m.down&&o.isHero!=m.isHero&&!o.out&&o.zone==m.zone&&o.hadTurn&&o.reactionReady&&o.ap>=1){o.ap--;o.reactionReady=false;attack(o,m,0,true,dropped);}}
static Creature* target(Creature&a){Creature*b=nullptr;
  if(a.isHero){for(auto&t:all)if(!t.isHero&&!t.out&&!t.unseen&&std::abs(t.zone-a.zone)<=a.w.reach&&(!b||t.hp+2*t.armor<b->hp+2*b->armor))b=&t;return b;}
  std::vector<Creature*>v;for(auto&t:all)if(t.isHero&&!t.out&&!t.down&&std::abs(t.zone-a.zone)<=a.w.reach)v.push_back(&t);return v.empty()?nullptr:v[die(v.size())-1];}
static int towards(Creature&a){int best=999,z=a.zone;for(auto&t:all)if(t.isHero!=a.isHero&&!t.out&&!t.down&&!t.unseen&&std::abs(t.zone-a.zone)<best){best=std::abs(t.zone-a.zone);z=t.zone;}return z;}
static bool sideAlive(bool h){for(auto&c:all)if(c.isHero==h&&!c.out&&!c.down)return true;return false;}
static void turn(Creature&c,bool&dropped){
  c.ap=std::max(0,c.apPerRound-(c.stunned?2:0)-(c.lessAp?2:0));c.hadTurn=true;c.lightHits=0;
  if(c.jammed&&c.ap>=2){c.ap-=2;c.jammed=false;}
  if(c.isHero){
    for(auto&o:all)if(o.isHero&&o.down&&!o.out&&o.zone==c.zone&&&o!=&c&&c.ap>=2){c.ap-=2;
      if(c.potion){c.potion=false;o.down=false;o.hp=std::min(o.maxHp,die(6)+die(6));}
      else if(die(20)+c.medicine>=10){o.down=false;o.hp=1;}
      break;}
    if(c.potion&&c.hp<=6&&c.ap>=2){c.potion=false;c.ap-=2;c.hp=std::min(c.maxHp,c.hp+die(6)+die(6));}}
  if(c.kind==1&&!c.usedSpecial&&c.ap>=2){bool other=false;for(auto&o:all)if(o.kind==1&&o.usedSpecial)other=true;if(!(oneShout&&other)){c.usedSpecial=true;c.ap-=2;c.helpArrives=roundNow+1;}}
  for(int guard=0;guard<10;guard++){
    if(!sideAlive(!c.isHero))break;
    Creature*t=target(c);
    if(!t){int z=towards(c);if(z==c.zone||c.stuck)break;int cost=2+(c.slow?1:0)+(c.prone?1:0);if(c.ap<cost)break;c.ap-=cost;c.prone=false;leaveZone(c,c.zone+(z>c.zone?1:-1),dropped);if(c.out||c.down)return;continue;}
    if(c.jammed){if(c.ap<2)break;c.ap-=2;c.jammed=false;}
    if(c.prone&&c.ap>=1&&(c.ap-1)/c.w.ap==c.ap/c.w.ap){c.ap--;c.prone=false;}
    if(c.ap<c.w.ap)break;
    int aim=0;if(c.isHero||foesAim){int n=c.ap/c.w.ap;aim=std::min(c.w.maxAim,c.ap-n*c.w.ap);}
    c.ap-=aim+c.w.ap;attack(c,*t,aim,false,dropped);if(c.out||c.down)return;}
  clearAfterTurn(c);}
static Tally play(const std::vector<Creature>&setup,int n){Tally T;
  for(int f=0;f<n;f++){all.clear();all.reserve(64);for(auto&c:setup)all.push_back(c);bool dropped=false;
    std::vector<std::pair<double,int>>order;int groupRoll=die(20);
    for(size_t i=0;i<all.size();i++)if(all[i].isHero)order.push_back({die(20)+all[i].initBonus+0.5+die(1000)/1e4,(int)i});
    order.push_back({(double)groupRoll,-1});std::sort(order.rbegin(),order.rend());int r=0;
    while(sideAlive(true)&&sideAlive(false)&&r<150){r++;roundNow=r;for(auto&c:all)c.reactionReady=true;
      {int z=0,k=0;for(auto&c:all)if(!c.out&&c.helpArrives==r){k+=2;z=c.zone;}for(int i=0;i<k;i++){Creature m{};m.maxHp=m.hp=3;m.defense=10;m.toHit=2;m.w={3,4,0,0,0,false,false};m.apPerRound=3;m.zone=z;m.reactionReady=true;all.push_back(m);}}
      for(auto&o:order){if(!sideAlive(true)||!sideAlive(false))break;
        if(o.second>=0){if(!all[o.second].out&&!all[o.second].down)turn(all[o.second],dropped);}
        else for(size_t i=0,n=all.size();i<n;i++)if(!all[i].isHero&&!all[i].out){turn(all[i],dropped);if(!sideAlive(true))break;}}}
    T.fights++;T.rounds+=r;if(!sideAlive(false))T.wins++;if(dropped)T.dropFights++;double h=0,m=0;for(auto&c:all)if(c.isHero){h+=c.out?0:c.hp;m+=c.maxHp;}T.hpLeft+=h/m;}
  return T;}
static Creature hero(int level,int body,int skill,Weapon w,int armor,bool shield){Creature c{};c.isHero=true;c.maxHp=c.hp=15+body+5*(level-1)+5+(level>=4?10:0);c.defense=10+(shield?1:0);c.armor=armor;c.toHit=body+skill;c.attribute=body;c.w=w;c.apPerRound=5;c.potion=true;return c;}
static Creature foe(int hp,int def,int hit,int sides,int plus,int armor,int wap,int ap,int maxAim){Creature c{};c.maxHp=c.hp=hp;c.defense=def;c.toHit=hit;c.armor=armor;c.w={wap,sides,plus,maxAim,0,wap==2,false};c.apPerRound=ap;c.zone=1;return c;}
int main(int argc,char**argv){int N=40000;if(argc>1&&std::string(argv[1])=="noaim")foesAim=false;Weapon sword{3,6,1,2,0,false,false},axe{3,8,1,1,0,false,false};
  for(int L:{1,3,5}){int b=L==1?2:L==3?3:4,m=L==1?2:L==3?4:5;auto H=std::vector<Creature>(4,hero(L,b,2,sword,2,true)),G=std::vector<Creature>(4,hero(L,b,2,axe,2,false));
    auto run=[&](const char*n,std::vector<Creature> P,Creature f,int k){for(int i=0;i<k;i++)P.push_back(f);Tally t=play(P,N);printf("L%d %-26s win %5.1f drops %5.1f HP %4.1f rounds %5.2f\n",L,n,100.0*t.wins/t.fights,100.0*t.dropFights/t.fights,100*t.hpLeft/t.fights,(double)t.rounds/t.fights);};
    int k=L==1?4:L==3?5:8;Creature st=foe(10*m,11,4,6,0,0,3,5,2),lt=foe(10*m,11,4,6,0,0,2,5,3),el=foe(20*m,13,6,8,2,1,3,5,1);
    run("swords vs Standards (Med)",H,st,k);run("swords vs Standards (Light)",H,lt,k-1);run("axes vs Standards (Med)",G,st,k);run("swords vs Elites (Heavy)",H,el,L==1?2:3);}}
