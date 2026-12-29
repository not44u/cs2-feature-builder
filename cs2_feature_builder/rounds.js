import {coachSummary,coachKinds} from './coach.js';
import {formulaMeaning} from './formulas.js';
// Round drafts are scoped to a map. Built-in presets are never edited in place.
export const roundLabels={
  guide:['How to add a field · Coach examples','新增字段指南 · 教练示例'],
  scope:['Separate drafts per map · Save to keep them after closing','各地图分别保留草稿，关闭前请保存'],
  preset:['Preset','本图模板'], basic:['Basic','基础'], coach:['Coach','教练'], imported:['Imported','已载入'],
  calcPlace:['At 20 s, are at least two CTs and no Ts in {place}?','第 20 秒，{place}是否至少有 2 名 CT 且没有 T？'],
  general:['General','通用'], detecting:['Identifying demo map…','正在识别录像地图…'],
  customMap:['Other map…','其他地图…'], customTag:['Other label…','其他标签…'],
  allTags:['Show all {count} place labels','展开全部 {count} 个标签'],
  fromDemo:['Observed across these demos','本批录像出现过'],
  fromMap:['Map and custom labels','地图与自定义标签'],
  tagOrigin:['Labels come from all ticks, including warmup. The count still uses the selected time in live rounds.','标签来自整份录像，可能包含热身。统计仍按正式回合的指定时刻计算。'],
  gearDifference:['At freeze end, subtract total T equipment value from total CT equipment value. A positive result favors CT, a negative one favors T and zero means equal gear. Cash is excluded.','冻结结束时，CT 全队装备总价值减去 T 全队装备总价值。正数表示 CT 装备更贵，负数表示 T 更贵，0 表示相等。不含身上剩余现金。'],
  gearInputs:['Same round · CT gear − T gear','同一回合 · CT 装备总值 − T 装备总值'],
  roundExample:['Round','回合'],
  zoneName:['Spot name (optional)','点位名称（选填）'],
  splitZone:['Define a spot','细分点位'], focusBox:['Zoom to spot','放大点位'], resetPlot:['Full view','返回全图'],
  splitHint:['Drag to add a new XYZ column. The original stays intact. Check the round and coordinates against the demo.','拖框新增一列，保留原字段。悬停看回合和坐标，请对照录像确认点位。'],
  tagPlotHint:['Use Define a spot to zoom in and add a column. Dragging here edits the current field.','点「细分点位」放大并新增一列。直接在全图拖框会修改当前字段。'],
  zoneHint:['XYZ only, including boundaries. Refine height with Z. Saving the template keeps the name and bounds.','按 XYZ 单独统计，含边界。用 Z 限定高度，保存模板会保留点位名和范围。'],
  reuseZone:['Copy a spot in this template','复用本模板的点位'],
  noPoints:['No live positions with this label at this time. Try another time.','此时没有该标签的存活选手坐标，可换个时刻。'],
  fullList:['The template already has 64 fields.','已达到 64 个字段的上限。'],
  noMixedZone:['Select a single map to define a spot.','请选一张地图后再细分点位。'],
  nameRule:['Choose Add field, then open Column name to load a preset or rename the current rule. Later formulas follow renames. For a custom name, start with a letter and use up to 40 English letters, digits or underscores. A template holds 1–64 unique columns.','点「＋ 新增字段」后展开「列名」，可选预设或只改名，后续公式会自动更新引用。自定义列名以英文字母开头，限 40 位英文字母、数字或下划线，不能重名。每份模板 1–64 列。'],
  guideSnapshotTitle:['1 · Player snapshot','1 · 选手快照'],
  snapQuestion:['At 30 s, how many living Ts are in {place}?','第 30 秒，{place}有几名存活的 T？'],
  snapInput:['Pick {id} under Column name or click Add this snapshot. For manual setup choose Player snapshot, 30 s after freeze (0–300 s), T, Alive and Count.','在「列名」下拉选 {id} 或点「添加示例快照」。手动设置时选「选手快照」，冻结结束后填 30（0–300 秒），选 T、存活、人数。'],
  snapRule:['Choose Game label, an area and one exact label, or use All regions. For a sum or mean, also select a measure.','选「游戏区域标签」，依次选所属大区、精确标签。统计全图就选「全图」。合计或平均还需选数值字段。'],
  snapResult:['Set Feature cutoff to 30 s. The count is zero when no player matches. A round already over leaves a blank.','把「特征截止」设为 30 秒。符合的人数是结果，无人符合为 0，已结束的回合留空。'],
  guideFormulaTitle:['2 · Formula / rule','2 · 公式 / 条件组合'],
  calcQuestion:['Do earlier columns meet a condition?','已有列的数值是否满足指定条件？'],
  calcAlive:['At 20 s, are at least four CTs and at most three Ts alive?','第 20 秒，是否至少 4 名 CT 存活且 T 最多剩 3 人？'],
  calcInput:['Choose Formula / rule. Insert earlier columns from the menu below Expression. For the example, choose rule_match or click Add this formula.','选「公式 / 条件组合」，用「计算表达式」下方的下拉框插入前面的列。试用示例时，列名选 rule_match 或点「添加示例公式」。'],
  calcRule:['Enter the expression below without a leading rule_match =. Use == for equality, and for both conditions, or for either.','照下方填写表达式，开头不要加 rule_match =。相等用 ==，同时满足用 and，满足其一用 or。'],
  calcResult:['True gives 1, false gives 0 and missing inputs leave a blank. Use + - * / for numeric results.','条件成立为 1，不成立为 0，缺少输入则留空。也可用 + - * / 算人数差、装备差等数值。'],
  guideTradeTitle:['3 · Opening trade','3 · 首杀后补枪'],
  tradeQuestion:['Was the opening kill traded within 3 seconds?','首杀后 3 秒内有没有队友补枪？'],
  tradeInput:['Pick trade_3s under Column name or click Add this trade. You can also set up Opening trade manually.','在「列名」下拉选 trade_3s 或点「添加示例补枪」。也可以手动选「首杀后补枪」。'],
  tradeRule:['In Window after first enemy kill, enter 3 without units. Choose 0.1–60 s. The clock starts at the first enemy kill.','在「首个敌我击杀后的窗口」填数字 3，不写单位。可填 0.1–60 秒，从首杀发生时开始计时。'],
  tradeExample:['trade_3s · Window = 3 s','trade_3s · 补枪窗口 = 3 秒'],
  tradeResult:['If a teammate of the first victim kills the opener in this round within the window, the result is 1. Otherwise 0. No opening kill leaves a blank.','首位受害者的队友在同回合窗口内击杀首杀者记 1，未补枪记 0。正好第 3 秒也计入，无首杀留空。'],
  tryAdd:['Add this snapshot','添加示例快照'], tryFormula:['Add this formula','添加示例公式'], tryTrade:['Add this trade','添加示例补枪'],
  alreadyAdded:['Column name already in use','该列名已存在'],
  readRule:['Run preview and look at the last column. Check Later for observations after the cutoff and Availability for missing values. To review throws over a time range, use Grenades.','点「运行预览」，在「特征」表最右侧找新增列。晚于特征截止的值看「截止后」，空白原因看「可用时点」。查一段时间内的投掷明细请用「道具投掷」。'],
  afterCutoff:['This time is after the cutoff. Open Later or raise the cutoff.','这个时刻晚于特征截止，请看「截止后」或调高截止秒数。'],
  nameError:['Start with a letter. Use 1–40 letters, digits and underscores. Avoid reserved names.','请以英文字母开头，限 1–40 位英文字母、数字和下划线，避开保留字。'],
  duplicate:['Choose a different name. This one is already used.','已有同名字段，请换一个列名。'],
  firstRef:['Add an earlier field before writing a formula.','公式至少要引用一个前面的字段，请先建立基础列。'],
  ruleSummary:['Current rule','当前规则'], noTag:['Type an exact game label','请输入游戏上报的精确标签'],
  invalidMap:['Enter a map name such as de_inferno, or *.','请输入地图名，如 de_inferno，或输入 *。'],
  labelsMissing:['Enter the exact label. Run an all-region snapshot first for suggestions.','请填写精确标签。先运行全图快照，可以获得本图的标签建议。'],
};
let tags={};
export const mapNames=[];
export function loadPlaces(places) {
  tags=places;
  mapNames.splice(0,mapNames.length,'*',...Object.keys(tags));
}
export function placeLabels(map,dots,seen=[],custom=[]) {
  const builtins=Object.hasOwn(tags,map)?tags[map]:[];
  return [...new Set([...builtins,...seen,...Object.values(dots).flat().map(p=>p[4]),...custom].filter(Boolean))];
}
export function trySnapshot(map) {
  const common={kind:'snapshot',at:30,side:'T',life:'alive',agg:'count'};
  if(map==='de_inferno')return {...common,id:'t_mid_30s',place:'Middle'};
  if(map==='de_nuke')return {...common,id:'t_outside_30s',place:'Outside'};
  const secondary=Object.hasOwn(tags,map)&&tags[map][1];
  if(secondary) return {...common,id:'t_'+secondary.replace(/([a-z])([A-Z])/g,'$1_$2').toLowerCase()+'_30s',place:secondary};
  return {...common,id:'t_alive_30s'};
}
function formulaExample(doc) {
  // Match the actual filters so editing a preset cannot leave stale instructions.
  const candidates=doc.fields.filter(f=>f.kind==='snapshot' && f.at===20 &&
    (f.agg||'count')==='count' && (f.life||'alive')==='alive' && !f.box && !f.weapon &&
    !f.min_value && (!f.gear || f.gear==='any'));
  for(const place of new Set(candidates.map(f=>f.place))) {
    const question=place?'calcPlace':'calcAlive';
    const [ct,t]=['CT','T'].map(side=>candidates.find(f=>f.place===place && f.side===side));
    if(ct && t)return {expr:place?ct.id+' >= 2 and '+t.id+' == 0':ct.id+' >= 4 and '+t.id+' <= 3',question,place};
  }
  return {expr:doc.fields[0].id+' >= 2',question:'calcQuestion'};
}
export function tryFormula(doc) {
  return {id:'rule_match',kind:'formula',expr:formulaExample(doc).expr};
}
export function tryTrade() {return {id:'trade_3s',kind:'trade',window:3};}
const placesZh={
  Connector:'连接',Jungle:'丛林',Ladder:'梯子房',PalaceAlley:'宫殿外巷',PalaceInterior:'宫殿内',Scaffolding:'脚手架',
  Shop:'超市',SideAlley:'侧巷',SnipersNest:'狙击位',Stairs:'楼梯',Truck:'卡车',House:'房屋',
  ARamp:'A 斜坡',BDoors:'B 门',ExtendedA:'A 平台延伸段',Hole:'洞口',LongA:'A 大',LongDoors:'A 大门',
  LowerTunnel:'下层隧道',MidDoors:'中门',OutsideLong:'大门外',OutsideTunnel:'隧道外',ShortStairs:'A 小楼梯',
  Side:'侧边',TunnelStairs:'隧道楼梯',UnderA:'A 点下方',UpperTunnel:'上层隧道',
  Alley:'小巷',MainHall:'主厅',SideEntrance:'侧门',SideHall:'侧厅',TSideLower:'T 方下层',TSideUpper:'T 方上层',
  Tunnel:'隧道',Water:'水下',BackofB:'B 点后方',Bricks:'砖堆',CTSideUpper:'CT 方上层',Canal:'水道',
  Fountain:'喷泉',Main:'主通道',Street:'街道',TStairs:'T 方楼梯',Walkway:'走道',
  Dumpster:'垃圾箱',ElectricalBox:'电箱',Entrance:'入口',Ivy:'绿通',LongDog:'长廊',TMain:'匪口',
  BackofA:'A 点后方',Construction:'工地',LowerPark:'公园下层',Pipe:'管道',Playground:'游乐场',
  Restroom:'厕所',StorageRoom:'储物间',UpperPark:'公园上层',
  Banana:'香蕉道',Middle:'中路',BombsiteB:'B 包点',BombsiteA:'A 包点',Apartments:'公寓',Ramp:'铁板',Outside:'外场',
  SecondMid:'侧道',TopofMid:'中路顶端',TRamp:'T 斜坡',Arch:'拱门',Pit:'大坑',Quad:'四方',Ruins:'遗迹',Balcony:'阳台',
  BackAlley:'后巷',Bridge:'桥',CTSpawn:'CT 出生点',Library:'书房',LowerMid:'中路下段',TSpawn:'T 出生点',
  Underpass:'地下通道',Upstairs:'楼上',Kitchen:'厨房',Lobby:'大厅',Garage:'车库',Secret:'外场下层通道',Silo:'油罐',
  Heaven:'天堂',Trophy:'奖杯室',Vents:'通风管',Admin:'办公室',Catwalk:'高架走道',Control:'控制室',Crane:'吊车',
  Decon:'消毒间',Hell:'天堂下',Hut:'黄房',HutRoof:'黄房顶',LockerRoom:'更衣室',Mini:'小门',Observation:'观察室',
  Rafters:'房梁',Roof:'屋顶',Squeaky:'黄门',Tunnels:'地下通道',Vending:'自动售货机'
};
const localNames={
  de_mirage:{Catwalk:'B 小',Connector:'拱门',SnipersNest:'中路窗口',PalaceInterior:'A 二楼',Apartments:'B 二楼',TRamp:'A 坡'},
  de_dust2:{Catwalk:'A 小',UpperTunnel:'B 洞上层',LowerTunnel:'B 洞下层',Hole:'B 窗',Pit:'A 大坑'},
  de_ancient:{Ramp:'斜坡',Outside:'外围',House:'小屋'},
  de_overpass:{Connector:'连接通道',Water:'水区',Canal:'水渠'},
  de_anubis:{Canal:'水道',Water:'水区',Main:'A 主道'}
};
export function placeName(label) {
  if(document.documentElement.lang!=='zh-CN'||!label)return label;
  const map=document.getElementById('map').value;
  const local=Object.hasOwn(localNames,map)?localNames[map]:{};
  const translated=Object.hasOwn(local,label)?local[label]:
    label==='Ramp'&&map!=='de_nuke'?'斜坡':Object.hasOwn(placesZh,label)?placesZh[label]:null;
  return translated?translated+' ('+label+')':label;
}
export function canonicalMap(input) {
  const raw=input.trim().toLowerCase();
  return mapNames.includes('de_'+raw)?'de_'+raw:raw;
}
export function mapTitle(map,t) {
  return map==='*'?t('general'):map.replace(/^de_/,'').replace(/^./,x=>x.toUpperCase());
}
export async function detectMap(files,progress) {
  // Read only the header prefix on loopback. The full parser still verifies the map.
  let found='';
  for(const [index,file] of files.entries()) {
    progress(index+1,files.length);
    if(file.size<=16)continue;
    try {
      const response=await fetch('/demo-map',{method:'POST',headers:{'Content-Type':'application/octet-stream'},body:file.slice(0,65536)});
      if(!response.ok)continue;
      const {map}=await response.json();
      if(!/^[a-z0-9_]{1,64}$/.test(map))continue;
      if(found && found!==map)return '*';
      found=map;
    } catch { /* A failed probe must not prevent normal validation of a demo. */ }
  }
  return found;
}

const $=id=>document.getElementById(id);
// Describe the actual source columns, even if the user renames them.
export function openingGear(doc,idx) {
  const f=doc.fields[idx];
  if(f.kind!=='formula')return null;
  const pair=f.expr.trim().match(/^([A-Za-z]\w*)\s*-\s*([A-Za-z]\w*)$/);
  if(!pair)return null;
  const names=pair.slice(1);
  const valid=names.every((id,i)=>{
    const col=doc.fields.slice(0,idx).find(c=>c.id===id);
    return col?.kind==='snapshot' && col.side===['CT','T'][i] && col.at===0 &&
      col.agg==='sum' && (col.metric || 'current_equip_value')==='current_equip_value' &&
      (col.life||'alive')==='alive' && !col.place && !col.box && !col.weapon &&
      !col.min_value && (!col.gear || col.gear==='any');
  });
  return valid?names:null;
}
export function explain(doc,idx,t,reserved) {
  const f=doc.fields[idx];
  const bad=!/^[A-Za-z][A-Za-z0-9_]{0,39}$/.test(f.id)||reserved.includes(f.id);
  const duplicate=doc.fields.some((col,i)=>i!==idx && col.id===f.id);
  const issue=bad?t('nameError'):duplicate?t('duplicate'):'';
  $('name').setAttribute('aria-invalid',String(Boolean(issue)));
  const timed=['interval','region'].includes(f.kind);
  $('ruleWarning').textContent=issue || (f.kind==='region' && !f.place && !f.box?t('chooseRegion'):
    (f.kind==='snapshot' && f.at>doc.cutoff)||(timed && f.to_s>doc.cutoff)?t('afterCutoff'):
    ['trigger','snapshot'].includes(f.kind) && 'place' in f && !f.place?t('labelsMissing'):
    f.kind==='formula' && !idx?t('firstRef'):'');
  let summary;
  if(['snapshot','trigger'].includes(f.kind)) {
    const measure=(f.agg||'count')==='count'?t('count'):t(f.agg)+' ('+t(f.metric||'current_equip_value')+')';
    summary=[f.kind==='trigger'?coachSummary(f,t):'+'+(f.at??'?')+' s',f.side==='any'||!f.side?'CT + T':f.side,t(f.life||'alive'),
      f.box?f.box_name||t('box'):'place' in f?placeName(f.place)||t('noTag'):t('all'),f.weapon,f.gear && f.gear!=='any'?t(f.gear):'',
      f.min_value?t('value')+' '+f.min_value:'',measure].filter(Boolean).join(' · ');
  } else if(f.kind==='trade')summary=t('trade')+' · '+(f.window??'?')+' s';
  else if(coachKinds.includes(f.kind))summary=coachSummary(f,t);
  else summary=f.expr?formulaMeaning(doc,idx,t):t('calcRule');
  $('ruleSummary').textContent=summary;
  const sample=trySnapshot(doc.map);
  const formula=tryFormula(doc);
  for(const [button,example] of [['tryAdd',sample],['tryFormula',formula],['tryTrade',tryTrade()]]) {
    const used=doc.fields.some(c=>c.id===example.id);
    $(button).disabled=used || doc.fields.length>=64;
    $(button).textContent=t(used?'alreadyAdded':button);
  }
  $('snapInput').textContent=t('snapInput').replace('{id}',sample.id);
  $('snapQuestion').textContent=t('snapQuestion').replace('{place}',placeName(sample.place)||t('all'));
  $('guideSnapshot').textContent=['30 s','T',t('alive'),placeName(sample.place)||t('all'),t('count')].join(' · ');
  const rule=formulaExample(doc);
  $('calcQuestion').textContent=t(rule.question).replace('{place}',placeName(rule.place)||t('all'));
  $('guideFormula').textContent=formula.expr;
}
