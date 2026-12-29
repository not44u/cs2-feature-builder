// Area menus narrow the list of labels. Only the exact label is serialized.
import {choiceMenu} from './choices.js';
import {placeName} from './rounds.js';

const groups={
  de_nuke:[
    ['Outside','外场','Outside Garage Silo'],
    ['Ramp','铁板一带','Ramp Trophy Vending'],
    ['BombsiteA','A 区','BombsiteA Hut HutRoof Rafters Heaven Crane Catwalk Squeaky'],
    ['BombsiteB','B 区与下层','BombsiteB Control Decon Observation Vents Tunnels Secret'],
    ['Lobby','大厅与室内通道','Lobby Admin LockerRoom Mini Hell'],
    ['Spawn','出生点与屋顶','CTSpawn TSpawn Roof']
  ],
  de_inferno:[
    ['Banana','香蕉道','Banana'],
    ['Middle','中路','Middle SecondMid TopofMid LowerMid Underpass'],
    ['BombsiteB','B 区','BombsiteB Ruins'],
    ['BombsiteA','A 区','BombsiteA Arch Pit Quad Library'],
    ['Apartments','公寓一带','Apartments Balcony BackAlley Upstairs Kitchen'],
    ['Spawn','出生点与通道','CTSpawn TSpawn TRamp Bridge']
  ],
  de_mirage:[
    ['Middle','中路','Middle TopofMid Catwalk Connector SnipersNest Underpass Ladder'],
    ['BombsiteA','A 区与宫殿','BombsiteA PalaceInterior PalaceAlley Stairs Jungle Scaffolding TRamp'],
    ['BombsiteB','B 区与公寓','BombsiteB Apartments BackAlley Shop Truck'],
    ['Spawn','出生点与侧巷','TSpawn CTSpawn SideAlley House']
  ],
  de_dust2:[
    ['LongA','A 大','LongA LongDoors OutsideLong Pit'],
    ['Short','A 小','Catwalk ShortStairs'],
    ['BombsiteA','A 包点一带','BombsiteA ARamp ExtendedA UnderA'],
    ['Middle','中路','Middle MidDoors TopofMid'],
    ['Tunnels','B 洞一带','UpperTunnel LowerTunnel TunnelStairs OutsideTunnel'],
    ['BombsiteB','B 包点一带','BombsiteB BDoors Hole'],
    ['Spawn','出生点与侧路','CTSpawn TSpawn TRamp Side']
  ],
  de_ancient:[
    ['Middle','中路','Middle TopofMid House Alley'],
    ['BombsiteA','A 区与主厅','BombsiteA MainHall SideHall'],
    ['BombsiteB','B 区与斜坡','BombsiteB Ramp SideEntrance'],
    ['Ruins','遗迹与外围','Ruins Outside Tunnel Water'],
    ['Spawn','出生点一带','CTSpawn TSpawn TSideLower TSideUpper']
  ],
  de_anubis:[
    ['Canal','水道一带','Canal Water Walkway'],
    ['Middle','中路与桥','Middle MidDoors Bridge Connector SnipersNest'],
    ['BombsiteA','A 区与主道','BombsiteA Main Heaven Fountain'],
    ['BombsiteB','B 区与遗迹','BombsiteB BackofB Ruins PalaceInterior OutsideLong'],
    ['Tunnel','隧道与街巷','Tunnel TunnelStairs LowerTunnel Alley Street Bricks'],
    ['Spawn','出生点一带','CTSpawn TSpawn CTSideUpper TSideUpper TStairs']
  ],
  de_train:[
    ['Ivy','绿通一带','Ivy Alley'],
    ['BombsiteA','A 区与匪口','BombsiteA TMain ElectricalBox LongDog Dumpster'],
    ['BombsiteB','B 区与隧道','BombsiteB BackofB Tunnels Entrance'],
    ['Connector','连接通道','Connector'],
    ['Spawn','出生点一带','CTSpawn TSpawn TSideUpper TStairs']
  ],
  de_overpass:[
    ['Connector','连接通道','Connector Stairs'],
    ['Park','公园与喷泉','LowerPark UpperPark Fountain Playground'],
    ['BombsiteA','A 区与厕所','BombsiteA BackofA Restroom UnderA Alley'],
    ['BombsiteB','B 区与工地','BombsiteB Construction Bridge SnipersNest'],
    ['Water','水区与管道','Water Canal Pipe Walkway'],
    ['Spawn','出生点与通道','TSpawn TStairs Tunnels Lobby SideAlley StorageRoom']
  ],
  de_vertigo:[
    ['BombsiteA','A 区','BombsiteA'],
    ['Middle','中路','Middle'],
    ['BombsiteB','B 区','BombsiteB'],
    ['Spawn','出生点','CTSpawn TSpawn']
  ]
};
const english={
  BombsiteA:'A site',BombsiteB:'B site',Spawn:'Spawns & routes',Short:'A short',LongA:'A long',
  Ramp:'Ramp area',Apartments:'Apartments',Ivy:'Ivy area',Canal:'Canal area'
};
const browseAll=new WeakSet();
export const locationLabels={
  district:['Area','所属大区'],anyDistrict:['All labels','全部标签'],
  inDistrict:['Show {count} labels in this area','展开本区 {count} 个标签'],
  scopeHint:['Changing area selects its first label. Only the selected label counts. Choose All labels for other or custom labels.',
    '切换大区会默认选中第一项，只统计选中的精确标签。选「全部标签」可跨区或自定义。']
};

export function locationMenu({map,obj,group,input,values,t,select,required=false,box=false,boxes=[],doc=null}) {
  const available=Object.hasOwn(groups,map)?groups[map]:[];
  const regions=available.map(([id,cn,names])=>({
    id,label:document.documentElement.lang==='zh-CN'?cn:(english[id]||id),
    values:names.split(' ').filter(name=>values.includes(name))
  })).filter(g=>g.values.length);
  const current=box&&obj.box?'#box':obj.place;
  const active=browseAll.has(obj)?null:regions.find(g=>g.values.includes(current));
  group.parentElement.hidden=!regions.length;
  group.replaceChildren(new Option(t('anyDistrict'),'*'),...regions.map(g=>new Option(g.label,g.id)));
  group.value=active?.id||'*';
  const choices=active?active.values:values;
  function change(value) {
    browseAll.delete(obj);
    select(value);
  }
  group.onchange=()=>{
    if(group.value==='*') {
      browseAll.add(obj);
      select(current||'',true);
      return;
    }
    const region=regions.find(g=>g.id===group.value);
    change(region.values.includes(current)?current:region.values[0]);
  };
  if(active) {
    input.replaceChildren(...choices.map(tag=>new Option(placeName(tag),tag)));
    if(!required)input.prepend(new Option(t('any'),''));
    input.value=current;
    input.onchange=()=>change(input.value);
  } else {
    choiceMenu(input,choices,current,t,change,{
      format:v=>box&&v==='#box'?obj.box_name||t('box'):placeName(v),
      required,hint:'noTag',custom:'customTag'
    });
    if(box) {
      if(!obj.box)input.add(new Option(t('box'),'#box'));
      const zones=document.createElement('optgroup');
      zones.label=t('reuseZone');
      for(const b of boxes)if(b!==obj)zones.append(new Option(b.box_name||b.id,'#copy-'+doc.fields.indexOf(b)));
      if(zones.childElementCount)input.append(zones);
    }
  }
  return {choices,scoped:Boolean(active),change};
}
export function resetScope(obj){browseAll.delete(obj);}
