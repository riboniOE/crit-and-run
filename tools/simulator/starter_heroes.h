// The ten heroes of the Compendium Handbook
static Wpn RAP3={"rapier",3,6,1,2,0,true,false,false,false,false,false};static Wpn GSP={"greatsword+",3,8,1,1,0,false,true,false,true,false,false};static Wpn HANDX={"hand xbow",2,6,0,3,1,true,true,true,false,false,true};
static vector<Hero> comp(){vector<Hero> v;Hero h;
h=mk("Brunna Oakhand",2,0,0,0,2,0,SWORD,2,true,3);h.med=0;h.insight=0;h.fbMind=true;h.dodgeSk=0;h.firstAider=true;h.potions=1;h.minor=1;
h.shieldWall=true;
v.push_back(h);
h=mk("Nix Larkspur",0,2,0,0,2,0,KNIVES,1,true,3);h.med=0;h.insight=0;h.fbMind=true;h.dodgeSk=0;h.firstAider=true;h.potions=0;h.minor=1;
h.backstab=true;
h.bombs=3;
v.push_back(h);
h=mk("Mira Cinder",0,0,2,0,2,0,FIREBOLT,1,true,3);h.med=0;h.insight=0;h.fbMind=true;h.dodgeSk=0;h.firstAider=true;h.potions=0;h.minor=1;

v.push_back(h);
h=mk("Tomas Vale",1,0,0,1,2,0,SWORD,2,true,3);h.med=0;h.insight=0;h.fbMind=true;h.dodgeSk=0;h.firstAider=true;h.potions=1;h.minor=0;
h.rally=true;
h.morale=3;
v.push_back(h);
h=mk("Gerda Cogwell",0,0,2,0,2,0,XBOW,2,true,0);h.med=2;h.insight=0;h.fbMind=true;h.dodgeSk=0;h.firstAider=true;h.potions=0;h.minor=1;

h.bombs=1;
v.push_back(h);
h=mk("Silvain Reed",0,3,0,0,2,0,RAP3,1,true,3);h.med=0;h.insight=0;h.fbMind=true;h.dodgeSk=2;h.firstAider=true;h.potions=1;h.minor=0;
h.backstab=true;h.counter=true;h.fastMove=true;
v.push_back(h);
h=mk("Marn Holloway",3,0,0,0,2,0,FLAIL,2,true,3);h.med=2;h.insight=0;h.fbMind=true;h.dodgeSk=0;h.firstAider=true;h.potions=2;h.minor=0;
h.shieldWall=true;h.healWave=true;h.quickFix=true;h.toughness=true;
v.push_back(h);
h=mk("Wren Ashdown",0,3,0,0,2,1,LONGBOW,1,false,0);h.med=0;h.insight=0;h.fbMind=true;h.dodgeSk=0;h.firstAider=true;h.potions=1;h.minor=1;
h.backstab=true;h.brutal=true;
v.push_back(h);
h=mk("Hild Ravenhall",4,0,0,0,2,0,GSP,2,false,8);h.med=0;h.insight=0;h.fbMind=true;h.dodgeSk=0;h.firstAider=true;h.potions=1;h.minor=1;
h.shieldWall=true;h.brutal=true;h.counter=true;h.charge=true;h.lastStand=true;h.toughness=true;
v.push_back(h);
h=mk("Alaric Quill",0,0,4,0,2,0,FIREBOLT,1,true,8);h.med=0;h.insight=0;h.fbMind=true;h.dodgeSk=0;h.firstAider=true;h.potions=1;h.minor=1;
h.healWave=true;h.arcane=true;h.storm=true;h.fastMove=true;
v.push_back(h);
return v;}