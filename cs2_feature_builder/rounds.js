// Round drafts are scoped to a map. Built-in presets are never edited in place.
export const roundLabels={
  guide:['How to add a field','新增字段指南'],
  scope:['Separate drafts per map · Save to keep them after closing','各地图分别保留草稿，关闭前请保存'],
  general:['General','通用'], detecting:['Identifying demo map…','正在识别录像地图…'],
  guideNames:['1 · Name the column','1 · 新增字段并取名'],
  nameRule:['Choose Add field for one value per round. Use 1–64 unique names, each 1–40 characters. Start with an English letter. Use letters, digits and underscores. Avoid system names and Python keywords.','点「＋ 新增字段」。每列每回合一个值，每份模板 1–64 列。列名最多 40 个字符，以英文字母开头，只用英文字母、数字和下划线。名称不能重复，避开系统列名和 Python 关键字。'],
  guideType:['2 · Pick the calculation','2 · 选择计算方式'],
  snapRule:['Snapshot · Choose 0–300 s after freeze end. Side, life, region and equipment must all match. Count players or aggregate one metric.','快照 · 选冻结结束后 0–300 秒的一个时刻。阵营、状态、区域和装备同时满足才计入。人数按人计，其他聚合要选数值字段。'],
  calcRule:['Formula · Reference earlier fields. Click to insert. Use == for equality. A condition returns 1 or 0. Rename references if you edit a column name.','公式 · 只引用前面的列，可点击插入。相等用 ==，条件成立为 1，否则为 0。改列名时要同步更新引用。'],
  tradeRule:['Trade · A teammate must kill the opening killer within 0.1–60 s. No opening kill leaves a blank.','补枪 · 首位受害者的队友在同回合指定窗口内击杀首杀者。窗口 0.1–60 秒，无首杀留空。'],
  guideRead:['3 · Run and check availability','3 · 预览并核对时间'],
  guideRun:['For the example, set Feature cutoff to 30 s, then choose Run preview. Find the new column on the right of Features.','试用 30 秒示例时，把「特征截止」改为 30 秒。点「运行预览」，在「特征」表最右侧找新列。'],
  tryAdd:['Add this snapshot','添加示例快照'], alreadyAdded:['Column name already in use','该列名已存在'],
  readRule:['The cutoff controls what is known by that time. Later observations go to Later. A zero count means no matches. For blank cells, check Availability for early endings or missing data.','特征截止决定哪些值当时可用。晚到的值在「截止后」。人数为 0 表示无人符合。横线可能是提前结束或缺失，请查「可用时点」。'],
  eventRule:['A snapshot captures one instant. To see throws over a time range, use Grenades. Round formulas cannot aggregate event tables.','快照只看一个时刻。查一段时间内谁扔了什么，请用「道具投掷」。当前公式不能直接汇总明细表。'],
  tryField:['Try adding','试着新增'], tryExpr:['Formula example','公式示例'],
  afterCutoff:['This time is after the cutoff. Open Later or raise the cutoff.','这个时刻晚于特征截止，请看「截止后」或调高截止秒数。'],
  nameError:['Start with a letter. Use 1–40 letters, digits and underscores. Avoid reserved names.','请以英文字母开头，限 1–40 位英文字母、数字和下划线，避开保留字。'],
  duplicate:['Choose a different name. This one is already used.','已有同名字段，请换一个列名。'],
  firstRef:['Add an earlier field before writing a formula.','公式至少要引用一个前面的字段，请先建立基础列。'],
  ruleSummary:['Current rule','当前规则'], noTag:['Type an exact game label','请输入游戏上报的精确标签'],
  gearNote:['Equipment value works on any map. A place label must match that map.','装备价值适用于所有地图，区域标签需与当前地图匹配。'],
  invalidMap:['Enter a map name such as de_inferno, or *.','请输入地图名，如 de_inferno，或输入 *。'],
  labelsMissing:['Enter the exact label. Run an all-region snapshot first for suggestions.','请填写精确标签。先运行全图快照，可以获得本图的标签建议。'],
};
const tags={
  de_nuke:['Ramp','Outside','BombsiteA','BombsiteB','Lobby','Garage','Secret','Silo','Heaven','Trophy','Vents'],
  de_inferno:['Banana','Middle','BombsiteB','BombsiteA','Apartments','SecondMid','TopofMid','TRamp','Arch','Pit','Quad','Ruins','Balcony']
};
export function placeLabels(map,dots) {
  const builtins=Object.hasOwn(tags,map)?tags[map]:[];
  return [...new Set([...builtins,...Object.values(dots).flat().map(p=>p[4]).filter(Boolean)])];
}
export function trySnapshot(map) {
  const common={kind:'snapshot',at:30,side:'T',life:'alive',agg:'count'};
  if(map==='de_inferno')return {...common,id:'t_mid_30s',place:'Middle'};
  if(map==='de_nuke')return {...common,id:'t_outside_30s',place:'Outside'};
  return {...common,id:'t_alive_30s'};
}
const placesZh={Banana:'香蕉道',Middle:'中路',BombsiteB:'B 包点',BombsiteA:'A 包点',Apartments:'公寓',Ramp:'铁板',Outside:'外场'};
function placeName(label) {
  return document.documentElement.lang==='zh-CN' && Object.hasOwn(placesZh,label)
    ?placesZh[label]+' ('+label+')':label;
}
export const mapNames=['*','de_nuke','de_inferno','de_mirage','de_dust2','de_ancient','de_anubis','de_train','de_overpass','de_vertigo'];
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
export function explain(doc,idx,t,reserved) {
  const f=doc.fields[idx];
  const bad=!/^[A-Za-z][A-Za-z0-9_]{0,39}$/.test(f.id)||reserved.includes(f.id);
  const duplicate=doc.fields.some((col,i)=>i!==idx && col.id===f.id);
  const issue=bad?t('nameError'):duplicate?t('duplicate'):'';
  $('name').setAttribute('aria-invalid',String(Boolean(issue)));
  $('ruleWarning').textContent=issue || (f.kind==='snapshot' && f.at>doc.cutoff?t('afterCutoff'):
    f.kind==='snapshot' && 'place' in f && !f.place?t('labelsMissing'):
    f.kind==='formula' && !idx?t('firstRef'):'');
  let summary;
  if(f.kind==='snapshot') {
    const measure=(f.agg||'count')==='count'?t('count'):t(f.agg)+' ('+t(f.metric||'current_equip_value')+')';
    summary=['+'+(f.at??'?')+' s',f.side==='any'||!f.side?'CT + T':f.side,t(f.life||'alive'),
      f.box?t('box'):'place' in f?placeName(f.place)||t('noTag'):t('all'),f.weapon,f.gear && f.gear!=='any'?t(f.gear):'',
      f.min_value?t('value')+' '+f.min_value:'',measure].filter(Boolean).join(' · ');
  } else if(f.kind==='trade')summary=t('trade')+' · '+(f.window??'?')+' s';
  else summary=f.expr||t('calcRule');
  $('ruleSummary').textContent=summary;
  const sample=trySnapshot(doc.map);
  const used=doc.fields.some(c=>c.id===sample.id);
  $('tryAdd').disabled=used || doc.fields.length>=64;
  $('tryAdd').textContent=t(used?'alreadyAdded':'tryAdd');
  $('guideSnapshot').textContent=[sample.id,'30 s','T',t('alive'),placeName(sample.place)||t('all'),t('count')].join(' · ');
  const formula=doc.fields.find(c=>c.kind==='formula' && c.expr?.includes(' and ')) || doc.fields.find(c=>c.kind==='formula' && c.expr);
  const base=doc.fields[0].id;
  $('guideFormula').textContent=formula?.expr || base+' >= 2';
}
