import {locationLabels,locationMenu,resetScope} from './locations.js';
import {nameLabels,nameMenu,renameColumn,renameProblem} from './fieldNames.js';
import {formulaLabels,formulaPanel,describeField,formulaMeaning,formulaTitle} from './formulas.js';
import {coachLabels,coachKinds,coachEditor,coachGuide,exampleField,review} from './coach.js';
import {initialLanguage, preferenceKey} from './strings.js';
import {choiceMenu, other} from './choices.js';
import {mapView, mapWords} from './tactical.js';
import {eventsEditor, labels, nameOf, updateSuggestions} from './events.js';
import {eventLabel} from './firsts.js';
import {createStudio} from './studio.js';
import {tabLabel,cutoffText,resultText,timingStatus,timingHeader,cellInfo} from './availability.js';
import {pickSpot,spotWords,floorLabel} from './spots.js';

import {progressLabels, progressPanel, extractFile} from './progress.js';
import {roundLabels, mapNames, loadPlaces, canonicalMap, mapTitle, placeLabels, placeName, detectMap, explain, trySnapshot, tryFormula, tryTrade, openingGear} from './rounds.js';

const $ = id => document.getElementById(id);
const words = {
  workspaceReview:['Tactical analysis','战术分析'], workspaceData:['Dataset builder','数据集构建'], workspaceEditor:['Classic Tag','经典 Tag'], workspaceMap:['2D map','2D 地图'],
  classicHint:['Classic field and event editor','原版标签、字段与公式编辑器'],
  scopeAll:['All period results','全部时段结果'],scopeRounds:['Round totals only','仅看各小局'],
  scopeMatch:['Match totals only','仅看整场比赛'],scopeLabel:['Preview and export scope','预览与导出范围'],
  scopeNote:['Export uses the selected period filter across demos.','导出仅包含当前所选范围，批量时按同一局号筛选各份录像。'],
  zoneAdded:['Region added to Classic Tag. Edit the snapshot or save the template.','已添加到经典 Tag。可修改采样时点、阵营或保存模板。'],
  ...mapWords,...spotWords,
  ...labels, ...progressLabels, ...roundLabels, ...coachLabels, ...formulaLabels, ...locationLabels, ...nameLabels,
  customValue:['Other…','其他…'], chooseOne:['Choose…','请选择…'],
  exactValue:['Enter the exact item or weapon name (1–64 characters).','请输入完整的物品或武器名称，限 1–64 个字符。'],
  roundHint:['Enter a positive round number.','请输入正整数回合号。'],
  builder:['Build a round dataset','构建逐回合数据集'],
  intro:['Build one row per round from local CS2 demos.','从本地 CS2 录像提取特征，每回合一行。'],
  sample:['example','示例'], choose:['＋ Choose .dem files','＋ 选择录像（可多选）'],
  synthetic:['Synthetic','合成示例'], files:['demos','份录像'],
  map:['Map','地图'], cutoff:['Prediction cutoff','预测截止时间'], templates:['My templates','我的模板'],
  explainCutoff:['See a 20 s example','用第 20 秒举例'],
  cutoffExample:['Suppose you predict at 20 s. A ramp count at 20 s is already known. If the round ends at 56 s, its complete fire count is known only at 56 s. A snapshot at 60 s is unavailable because the round ended. For a review of all full-period values, open Period totals.',
    '假设在第 20 秒预测。第 20 秒铁板有 2 人，这个数当时就知道。如果第 56 秒才结束，整局扔了几颗火要到第 56 秒才能确定。要看第 60 秒的站位，这一局已经结束，两张表都会留空。只想复盘整局统计时，直接看「时段汇总」。'],
  save:['Save','保存'], import:['Import','导入'], share:['Export JSON','导出 JSON'],
  fields:['Fields','字段'], add:['＋ Add field','＋ 新增字段'], edit:['Field settings','字段设置'],
  copy:['Duplicate','复制'], del:['Remove','删除'], type:['Field type','字段类型'],
  snapshot:['Player snapshot','选手快照'], formula:['Formula / rule','公式 / 条件组合'], trade:['Opening trade','首杀后补枪'],
  at:['After freeze (s)','冻结结束后 (秒)'], side:['Side','阵营'], life:['Life','状态'], agg:['Aggregate','聚合'],
  alive:['Alive','存活'], dead:['Dead','阵亡'], any:['Any','不限'], count:['Count','人数'], sum:['Sum','合计'],
  median:['Median','中位数'], std:['Population standard deviation','总体标准差'],
  min:['Minimum','最小值'], max:['Maximum','最大值'], mean:['Mean','平均值'], area:['Region','区域'],
  tag:['Game label','游戏区域标签'], box:['XYZ box','三维坐标框'], place:['Exact place label','精确标签'], metric:['Measure','数值字段'],
  current_equip_value:['Equipment value','装备价值'], health:['Health','生命值'], armor_value:['Armor','护甲值'], balance:['Cash','现金'],
  tagHint:['Match last_place_name exactly. This label can persist after leaving a location.','精确匹配游戏上报的 last_place_name，离开区域后仍可能保留上一个标签。'],
  anyHint:['Includes the whole map. Select * to combine maps.','覆盖全图。选择通用 * 可处理不同地图。'],
  equipment:['Loadout filters','装备筛选'], weapon:['Inventory item (exact)','持有物品（全名）'], gear:['Required','必备装备'],
  helmet:['Helmet','头盔'], defuser:['Defuse kit','拆弹器'], armor:['Armor','护甲'], value:['Min. value','最低装备价值'],
  expr:['Expression','计算表达式'], syntax:['Use earlier columns, numbers, + - * /, comparisons, and / or / not. Click to insert.','可用前面的列、数字、+ - * /、比较运算、and / or / not。点击下方列名插入。'],
  window:['Window after first enemy kill (s)','首个敌我击杀后的窗口（秒）'],
  tradeHelp:['1 if a teammate of the first victim kills the opener within this window in the same round. 0 if untraded. No opening kill leaves a blank.','同回合内，首位受害者的队友在窗口内击杀首杀者记 1，否则记 0。没有首杀则留空。'],
  positions:['Position preview','位置预览'], plotHint:['Living players across rounds in the first demo. Drag to set an XY box.','首份录像各回合的存活选手。拖动框选 XY 范围。'],
  noPlot:['Run a snapshot to see positions.','请先预览此时间点的快照。'], selectSnap:['Select a snapshot field to draw a region.','选择快照字段后可以框选区域。'],
  run:['▶ Run preview','▶ 运行预览'], download:['↓ Export table','↓ 导出当前表'],
  features:['Known by cutoff','截止时已知'], later:['Known later','截止后才知道'], timing:['When & why','何时知道 / 为何留空'], outcomes:['Duration & winner','时长与胜方'],
  privacy:['Local only · 5v5 · 64 ticks/s','仅本地处理 · 5v5 · 每秒 64 tick'],
  dirty:['Preview needed','请运行预览'], busy:['Reading locally…','正在本地读取…'], ready:['rounds','个回合'], columns:['fields','个字段'],
  reads:['new ticks','个新增时间点'], saved:['Template saved','模板已保存'], title:['Save as','另存为'],
  overwrite:['Replace this template?','覆盖同名模板？'], bad:['Check the template or connection.','请检查模板和本地连接。'],
  note:['Preview up to 200 rows. Export includes all successful demos.','最多预览 200 行。导出包含全部解析成功的录像。'],
  tip:['Unique, 1–40 letters, digits and underscores. Start with a letter.','列名不能重复，限 1–40 个英文字母、数字和下划线，须以字母开头。'],
  all:['All regions','全图'], missing:['No valid demo selected.','没有选中有效录像。'],
  offline:['Local storage unavailable. Export JSON instead.','本地存储不可用，请导出 JSON。'],
  reset:['Reset round fields on this map and clear the file selection?','重置本图的逐回合字段并清空录像选择？']
};
let lang = initialLanguage();
const t = key => words[key]?.[lang === 'en' ? 0 : 1] ?? key;
const progress=progressPanel(t);
const kinds = ['snapshot',...coachKinds,'formula'];
const tables = ['features','later','timing','outcomes'];
const names = ['X min','X max','Y min','Y max','Z min','Z max'];
const defaults = [-1000,1000,-1000,1000,-1000,1000];
let template, index = 0, files = [], results = [], table = 'features';
let mapping = false;
let previousEditor=null;
const autoZones=new WeakMap();
let observations=[];
const tactics = mapView(t,download,post,regionToTag);
function initialMode(){
  if(['#tactical','#classic'].includes(location.hash)||location.pathname==='/builder')return '';
  if(location.hash==='#dataset')return 'dataset';
  if(location.hash!=='#review'){
    try{
      const last=localStorage.getItem('cs2fb.home');
      if(last==='classic')return '';
      if(last==='dataset')return last;
    }catch{}
  }
  return 'review';
}
let workspace=initialMode();
const studio=createStudio({t,download,post,dirty,run,changeWorkspace,error,lock,showMap,
  getPreset:(map)=>trainingFields(draftFor(map,'rounds')),
  getCoach:map=>coaches[map]&&structuredClone(coaches[map]),
  editDoc:async doc=>{await useTemplate(doc);if(!doc.workspace)await changeWorkspace('');}});
let catalog = {}, suggestions = {}, presets, coaches, reserved;
let preferred='basic';
const importedActive=new Set();
function modeFor(map) {
  if(importedActive.has(map))return 'imported';
  return Object.hasOwn(coaches,map)?preferred:'basic';
}
const drafts = new Map();
const eventDrafts=new Map();
let pendingField=null;
const rememberedTags=new Map();
let demoTags=new Set();
const draftKey = (map,kind) => map+'|'+(!kind || kind==='rounds'?'rounds:'+modeFor(map):kind);
function draftFor(map,kind,carry=null) {
  const savedDraft=drafts.get(draftKey(map,kind));
  if(savedDraft) return savedDraft;
  const rounds=!kind || kind==='rounds';
  const base=rounds ? (modeFor(map)==='coach'?coaches[map]:
    Object.hasOwn(presets,map)?presets[map]:presets['*']) : carry || catalog[kind].template;
  const doc=structuredClone(base);
  doc.map=map;
  if(!rounds && carry && carry.map!=='*') {
    // Keep event choices like Fire only, but never transfer a different map's geometry.
    delete doc.filters.box;
    delete doc.filters.box_name;
    delete doc.filters.place;
    delete doc.filters.player_id;
  }
  return doc;
}
function trainingFields(doc){
  const copy=structuredClone(doc);
  copy.fields=copy.fields.filter(f=>f.period!=='match');
  copy.excludedMatch=copy.fields.length!==doc.fields.length;
  return copy;
}
let dots = {}, items=[], running = false, revision = 0, busyIndex = 0;
const known = new WeakMap();
const storage = 'cs2fb.templates.v1';
let saved = new Map();
try { saved = new Map(JSON.parse(localStorage.getItem(storage) ?? localStorage.getItem('cs2kit.templates.v1') ?? '[]')); } catch {}
const field = () => template.fields[index];
const node = (tag, text, cls) => {
  const n = document.createElement(tag);
  n.textContent = text;
  if (cls) n.className = cls;
  return n;
};
function opts(id, keys, value) {
  $(id).replaceChildren(...keys.map(key => new Option(t(key), key)));
  $(id).value = value ?? keys[0];
}
function languages() {
  document.documentElement.lang = lang;
  document.querySelectorAll('[data-t]').forEach(el => el.textContent = t(el.dataset.t));
  $('en').setAttribute('aria-pressed',lang === 'en');
  $('zh').setAttribute('aria-pressed',lang !== 'en');
  $('name').title = t('tip');
  $('saved').replaceChildren(new Option(t('templates'),''), ...Array.from(saved.keys(), x => new Option(x, x)));
  if (template) { render(); preview(); progress.render(); }
}
for (const l of ['en','zh']) $(l).onclick = () => {
  lang = l === 'en' ? l : 'zh-CN';
  try { localStorage.setItem(preferenceKey, lang); } catch {}
  languages();
};
// Native selects always show the entire list. The extra option preserves custom IDs.
function mapOptions() {
  const maps=new Set([...mapNames,...Array.from(drafts.values(),doc=>doc.map)]);
  $('map').replaceChildren(...Array.from(maps,m=>new Option(
    m==='*'?t('general')+' (*)':m.startsWith('de_')?mapTitle(m,t)+' ('+m+')':m,m
  )),new Option(t('customMap'),other));
  $('map').value=template.map;
}
const inventory=['AWP','AK-47','M4A1-S','M4A4','Desert Eagle','Smoke Grenade','Flashbang','Molotov','Incendiary Grenade','High Explosive Grenade','C4 Explosive'];
function labelChoices() {
  const map=template.map;
  if(!rememberedTags.has(map))rememberedTags.set(map,new Set());
  const custom=rememberedTags.get(map);
  for(const col of template.fields) for(const value of [col.place,col.on?.place,col.then?.place])if(value)custom.add(value);
  return placeLabels(map,dots,demoTags,custom);
}
function renderPlaces(f) {
  const values=labelChoices();
  const select=(tag,viewOnly)=>{
    if(viewOnly){renderPlaces(f);return;}
    focus=null;
    f.place=tag;
    $('placeBrowser').open=false;
    dirty();editor();
  };
  const {choices,scoped,change}=locationMenu({
    map:template.map,obj:f,group:$('placeGroup'),input:$('place'),values,t,select,required:true
  });
  $('placeBrowser').hidden=!choices.length;
  $('placeCount').textContent=t(scoped?'inDistrict':'allTags').replace('{count}',choices.length);
  $('placeOrigin').hidden=!demoTags.size;
  const groups=$('placeGroups');
  groups.replaceChildren();
  for(const seen of [true,false]) {
    const labels=choices.filter(tag=>demoTags.has(tag)===seen);
    if(!labels.length)continue;
    const grid=node('div','','tagGrid');
    for(const tag of labels) {
      const b=node('button',placeName(tag));
      b.setAttribute('aria-pressed',String(tag===f.place));
      b.onclick=()=>{change(tag);$('place').focus();};
      grid.append(b);
    }
    groups.append(node('h3',t(seen?'fromDemo':'fromMap')+' · '+labels.length),grid);
  }
}
function snapshotOptions() {
  const f=field();
  if(!['snapshot','trigger'].includes(f.kind))return;
  $('placeBrowser').hidden=true;
  $('groupLabel').hidden=true;
  if('place' in f)renderPlaces(f);
  else $('place').replaceChildren();
  choiceMenu($('weapon'),[...items,...inventory],f.weapon,t,value=>{
    if(value) f.weapon=value;
    else delete f.weapon;
    dirty(); renderNames(); explain(template,index,t,reserved);
  });
}
function validBox(f) {
  return f.box?.every(Number.isFinite) && [0,2,4].every(i=>f.box[i]<f.box[i+1]);
}
function chooseSpot(obj,title){
  if(running||template.map==='*')return;
  const points=observations.length?observations:Object.values(dots).flat().map(([x,y,z,side,place])=>({x,y,z,place}));
  pickSpot({map:template.map,obj,title,points,synthetic:!files.length,t,post,
    apply:(box,name,level)=>{
      resetScope(obj);
      delete obj.place;
      obj.box=box;
      if(name)obj.box_name=name;else delete obj.box_name;
      autoZones.set(obj,level);
      focus=null;
      dirty();
      if(template.dataset)render();else editor();
    }
  }).catch(error);
}
function mapButton(obj,id,title){
  const level=autoZones.get(obj);
  const suffix=level&&level!=='both'&&obj.box?floorLabel(template.map,level,t):'';
  const detail=id==='pickSpot'?field().kind==='trigger'?t('targetPlayers'):null:obj.box_name||title;
  const btn=node('button',[t(obj.box?'spotEdit':'pickSpot'),detail].filter(Boolean).join(' · '),'spotButton wide');
  if(suffix)btn.append(node('span',' · '+suffix,'spotFloor'));
  btn.id=id;
  btn.disabled=template.map==='*';
  btn.title=t(btn.disabled?'noMixedZone':'spotIntro');
  if(btn.disabled)btn.textContent+=' · '+btn.title;
  btn.onclick=()=>chooseSpot(obj,title);
  return btn;
}
for (const [i, label] of names.entries()) {
  const wrapper = node('label',label);
  const input = document.createElement('input');
  input.type = 'number'; input.step = 'any'; input.id = 'axis'+i;
  wrapper.append(input); $('bounds').append(wrapper);
}
function list() {
  $('count').textContent = template.fields.length;
  $('add').disabled = $('clone').disabled = template.fields.length >= 64;
  $('add-match').disabled=$('add-round').disabled=$('add').disabled;
  $('remove').disabled = template.fields.length === 1;
  $('list').replaceChildren(...template.fields.map((f,i) => {
    const b = node('button','',f.kind);
    b.setAttribute('aria-pressed',i === index);
    const hint = f.period?t(f.period==='round'?'fullRound':'fullMatch'):f.kind === 'snapshot' ? '+'+f.at+'s' : f.window ? f.window+'s' : f.to_s ? f.to_s+'s' : f.kind==='trigger'?f.offset+'s':'';
    const icons={interval:'Σ',trigger:'±t',distance:'↔',link:'→',region:'◎',formula:'ƒx',trade:'⇄'};
    b.append(node('b',f.kind === 'snapshot' ? (f.side === 'T' ? 'T' : f.side === 'CT' ? 'CT' : '•') : icons[f.kind], f.side === 'T' ? 't' : ''),
             node('span',f.box_name?f.box_name+' · '+f.id:f.id), node('em',hint));
    b.title = f.kind==='formula'?formulaMeaning(template,i,t):describeField(f,t);
    if(f.kind==='formula') b.querySelector('span').append(node('small',formulaTitle(template,i,t)));
    b.onclick = () => { index = i; editor(); preview(); };
    return b;
  }));
}
function render() {
  const dataset=template.dataset;
  $('cutoffIntro').hidden=Boolean(workspace||dataset);
  for(const [id,key] of [['openReview','review'],['openData','dataset'],['openEditor','']]){
    $(id).setAttribute('aria-pressed',!mapping&&workspace===key);
    $(id).onclick=()=>changeWorkspace(key);
  }
  $('studio').hidden=$('studioOutput').hidden=!workspace;
  $('openEditor').title=t('classicHint');
  $('dataset-tactical').setAttribute('aria-pressed',mapping);
  $('dataset-tactical').onclick=()=>showMap();
  $('datasets').hidden=Boolean(workspace)||mapping;
  $('run').parentElement.hidden=mapping||Boolean(workspace);
  const title=mapTitle(template.map,t);
  $('example').textContent=title+' '+t('sample');
  $('source').textContent = !files.length ? t('synthetic')+' · '+title : files.length === 1 ? files[0].name : files.length+' '+t('files');
  $('source').title = files.map(x=>x.name).join('\n');
  mapOptions();
  if(workspace){
    for(const id of ['roundEditor','fieldGuide','eventEditor','tactical','presetLabel'])$(id).hidden=true;
    document.querySelector('.result').hidden=$('saved').parentElement.hidden=$('cutoff').parentElement.hidden=true;
    studio.render(workspace,template.map);
    return;
  }
  const active=dataset||'rounds';
  $('datasets').replaceChildren(...['rounds','firsts',...Object.keys(catalog).filter(k=>k!=='firsts')].map(key=>{
    const b=node('button',t(key)); b.id='dataset-'+key;
    b.setAttribute('aria-pressed',key===active);
    b.onclick=async()=>{
      if(running || key===active) return;
      if(key==='firsts')discardUnusedField();
      activate(draftFor(template.map,key));
      await run();
    };
    return b;
  }));
  $('roundEditor').hidden=Boolean(dataset);
  $('fieldGuide').hidden=Boolean(dataset);
  $('eventEditor').hidden=!dataset||mapping;
  $('tactical').hidden=!mapping;
  document.querySelector('.result').hidden=mapping;
  $('saved').parentElement.hidden=mapping;
  $('run').parentElement.hidden=mapping;
  $('cutoff').parentElement.hidden=Boolean(dataset);
  document.querySelector('h1').textContent=t(dataset==='firsts'?'firstTitle':dataset?'eventTime':'builder');
  document.querySelector('.hero .muted').textContent=t(dataset==='firsts'?'firstIntro':dataset?'eventIntro':'intro');
  const modes=['basic'];
  if(Object.hasOwn(coaches,template.map))modes.push('coach');
  if(drafts.has(template.map+'|rounds:imported'))modes.push('imported');
  $('presetLabel').hidden=Boolean(dataset)||modes.length<2;
  opts('preset',modes,modeFor(template.map));
  if(mapping){
    document.querySelector('h1').textContent=t('tactical');
    document.querySelector('.hero .muted').textContent=t('mapHint');
    return;
  }
  if(dataset) {
    const boxes=(drafts.get(draftKey(template.map,'rounds'))?.fields || []).filter(validBox);
    return eventsEditor(template,catalog[dataset],lang,t,dirty,suggestions,boxes,showFirst,mapButton,autoZones);
  }
  $('cutoff').value = template.cutoff;
  editor();
}
function discardUnusedField(){
  if(pendingField&&!template.dataset&&template.fields.at(-1)===pendingField&&field()===pendingField)template.fields.pop();
  pendingField=null;
}
async function showFirst(event='hurt',scope='player',fresh=false){
  if(running)return;
  discardUnusedField();
  const map=template.map;
  const current=drafts.get(draftKey(map,'firsts'));
  if(current)eventDrafts.set(map+'|'+current.filters.event,current);
  const previous=eventDrafts.get(map+'|'+event);
  const doc=previous||structuredClone(catalog.firsts.variants[event].template);
  if(!previous&&current&&!current.columns.some(key=>key.endsWith('_name'))) {
    doc.columns=doc.columns.map(key=>key.replace(/_name$/,'_id'));
  }
  doc.map=map;
  if(fresh)doc.filters={event,scope};
  else doc.filters.scope=scope;
  activate(doc);
  await run();
}
$('guideFirst').onclick=()=>showFirst('hurt','player',true);
function addExamples(examples) {
  if(template.fields.length+examples.length>64)return;
  const first=template.fields.length;
  for(const item of examples){
    const copy=structuredClone(item);
    let suffix=2;
    while(template.fields.some(col=>col.id===copy.id))copy.id=item.id+'_'+suffix++;
    template.fields.push(copy);
  }
  if(examples.length>1)template.cutoff=Math.max(30,template.cutoff);
  $('cutoff').value=template.cutoff;
  index=first;
  $('fieldGuide').open=false;
  dirty(); editor();
  $('list').children[index].scrollIntoView({block:'nearest'});
  $('name').focus();
}
function renderNames() {
  const map=template.map;
  const basic=Object.hasOwn(presets,map)?presets[map]:presets['*'];
  const coach=Object.hasOwn(coaches,map)?coaches[map]:null;
  nameMenu(template,index,basic,coach,t,reserved,applyName,labelChoices());
}
function applyName(id,replacement) {
  const issue=renameColumn(template,index,id,reserved,t,replacement);
  if(issue) {
    if($('renameBox').hidden)$('ruleWarning').textContent=issue;
    else $('nameIssue').textContent=issue;
    return;
  }
  focus=null;
  dirty(); editor(); $('name').focus();
}
$('customName').oninput=()=>{
  const issue=renameProblem(template,index,$('customName').value.trim(),reserved,t);
  $('nameIssue').textContent=issue;
  $('customName').setAttribute('aria-invalid',String(Boolean(issue)));
  $('applyName').disabled=Boolean(issue);
};
$('applyName').onclick=()=>applyName($('customName').value.trim());
$('cancelName').onclick=()=>{ $('renameBox').hidden=true;$('name').focus(); };
$('customName').onkeydown=e=>{
  if(e.isComposing)return;
  if(e.key==='Enter')$('applyName').click();
  if(e.key==='Escape')$('cancelName').click();
};
function editor() {
  list();
  const f = field();
  $('renameBox').hidden=true;
  renderNames();
  opts('kind', kinds, f.kind);
  const shortcuts=node('optgroup','');
  shortcuts.label=t('shortcuts');
  shortcuts.append(new Option(t('firsts'),'firsts'));
  shortcuts.append(new Option(t('trade'),'trade'));
  $('kind').append(shortcuts);
  $('kind').value=f.kind;
  const tags=labelChoices();
  coachGuide(template,tags[0],t,addExamples);
  coachEditor(f,template,tags,template.fields.filter(validBox),t,(refresh,viewOnly)=>{
    if(viewOnly){editor();return;}
    if(f.period)table='summary';
    dirty();
    if(refresh)editor();
    else { list();renderNames();explain(template,index,t,reserved); }
  },showFirst,mapButton,autoZones);
  const isSnap=['snapshot','trigger'].includes(f.kind);
  $('snapshot').hidden=!isSnap;
  $('at').parentElement.hidden=f.kind==='trigger';
  for (const key of ['formula','trade']) $(key).hidden = key !== f.kind;
  if (isSnap) {
    $('at').value = f.at;
    opts('side',['any','CT','T'],f.side);
    opts('life',['alive','dead','any'],f.life);
    opts('agg',['count','sum','mean','median','std','min','max'],f.agg);
    opts('metric',['current_equip_value','health','armor_value','balance','X','Y','Z'],f.metric);
    $('metricLabel').hidden = $('agg').value === 'count';
    const region = f.box ? 'box' : 'place' in f ? 'tag' : 'all';
    opts('area',['all','tag','box'],region);
    const savedZones=node('optgroup','');
    savedZones.label=t('reuseZone');
    template.fields.forEach((source,i)=>{
      if(i!==index && validBox(source)) savedZones.append(new Option(
        source.box_name?source.box_name+' · '+source.id:source.id,'copy-'+i));
    });
    if(savedZones.childElementCount)$('area').append(savedZones);
    $('placeLabel').hidden = region !== 'tag';
    $('pickSpot').replaceWith(mapButton(f,'pickSpot',f.id));
    $('positionNumbers').hidden = region !== 'box';
    $('positionNumbers').open=region==='box'&&!autoZones.has(f);
    $('zoneLabel').hidden=region!=='box';
    $('box_name').value=f.box_name || '';
    snapshotOptions();
    const scopeHint=$('groupLabel').hidden?'':t('scopeHint')+' ';
    $('areaHint').textContent = region==='tag'?scopeHint+t('tagHint'):t(region==='all'?'anyHint':'zoneHint');
    names.forEach((_,i) => $('axis'+i).value = (f.box || defaults)[i]);
    $('min_value').value = f.min_value ?? 0;
    opts('gear',['any','helmet','armor','defuser'],f.gear);
    $('more').open = Boolean(f.weapon || f.min_value || (f.gear && f.gear !== 'any'));
  } else if (f.kind === 'formula') {
    $('expr').value = f.expr;
    const insert=id=>{
      const el = $('expr');
      el.setRangeText(id, el.selectionStart, el.selectionEnd, 'end');
      el.focus(); el.dispatchEvent(new Event('input'));
    };
    const refs=template.fields.slice(0,index).filter(f=>f.period!=='match');
    const picker=$('insertField');
    picker.setAttribute('aria-label',t('insertField'));
    picker.replaceChildren(new Option(t('insertField'),''),...refs.map(ref=>
      new Option(ref.id+' · '+describeField(ref,t),ref.id)));
    picker.disabled=!refs.length;
    picker.onchange=()=>{if(picker.value)insert(picker.value);picker.value='';};
    $('refs').replaceChildren(...refs.map(ref => {
      const b = node('button', ref.id);
      b.title=describeField(ref,t);
      b.onclick = () => insert(ref.id);
      return b;
    }));
  } else if(f.kind==='trade')$('window').value = f.window;
  explain(template,index,t,reserved);
  draw();
}
function dirty() {
  pendingField=null;
  if(!running)progress.hide();
  revision++; results = []; $('errors').textContent = ''; preview();
}
function newId() {
  let n = 1;
  while (template.fields.some(f => f.id === 'field_'+n)) n++;
  return 'field_'+n;
}
function add(doc) {
  template.fields.push(doc);
  index = template.fields.length-1; dirty(); editor();
  $('list').scrollTop = $('list').scrollHeight;
  $('name').focus();
}
$('add').onclick = () => {
  add({kind:'snapshot',at:template.cutoff,id:newId()});
  pendingField=field();
};
for(const period of ['round','match'])$('add-'+period).onclick=()=>{
  table='summary';
  add({kind:'interval',id:newId(),period,on:{event:'grenades'},measure:'count'});
};
$('clone').onclick = () => add({...structuredClone(field()),id:newId()});
$('tryAdd').onclick = () => add(trySnapshot(template.map));
$('tryFormula').onclick = () => add(tryFormula(template));
$('tryTrade').onclick = () => add(tryTrade());
$('remove').onclick = () => {
  template.fields.splice(index,1); index = Math.max(0,index-1); dirty(); editor();
};
$('kind').onchange = () => {
  const kind = $('kind').value;
  if(kind==='firsts')return showFirst('hurt','player',true);
  const config = kind === 'snapshot' ? {at:template.cutoff} : kind === 'formula' ? {expr:''} :
    kind==='trade'?{window:5}:exampleField(kind,kind==='region'?labelChoices()[0]:null);
  if(kind==='trigger') {
    config.offset=0;
    delete config.side;
    delete config.on.location;
  }
  if(kind==='interval')delete config.on.weapon;
  template.fields[index] = {...config,id:field().id,kind};
  dirty(); editor();
};
$('area').onchange = () => {
  const f = field();
  const mode=$('area').value;
  resetScope(f);
  autoZones.delete(f);
  delete f.place; delete f.box; delete f.box_name;
  if (mode === 'box') f.box = [...defaults];
  if (mode === 'tag') f.place = labelChoices()[0] || '';
  if(mode.startsWith('copy-')) {
    const source=template.fields[Number(mode.slice(5))];
    f.box=source.box.slice();
    if(source.box_name) f.box_name=source.box_name;
  }
  focus=null;
  dirty(); editor();
};
for (const id of ['cutoff','at','life','side','agg','metric','box_name','gear','min_value','expr','window',...names.map((_,i)=>'axis'+i)]) {
  const el = $(id);
  el.oninput = () => {
    const v = el.type === 'number' ? (el.value === '' ? null : Number(el.value)) : el.value;
    if (id === 'cutoff') template[id] = v;
    else if(id==='box_name') {
      if(v.trim())field().box_name=v.trim();
      else delete field().box_name;
    }
    else if (id.startsWith('axis')) {
      const i=Number(id.slice(-1));
      field().box[i]=v;
      if(i>=4){
        autoZones.delete(field());
        $('pickSpot').querySelector('.spotFloor')?.remove();
      }
    }
    else field()[id] = v;
    if (id === 'agg') $('metricLabel').hidden = v === 'count';
    dirty();
    if(!template.dataset) { list(); renderNames(); explain(template,index,t,reserved); draw(); }
  };
}

// World coordinates, Y up. The plot deliberately uses no map textures.
const canvas = $('canvas'), ctx = canvas.getContext('2d');
let transform, anchor, focus;
function extent(points) {
  const xs=points.map(p=>p[0]), ys=points.map(p=>p[1]);
  return [Math.min(...xs),Math.max(...xs),Math.min(...ys),Math.max(...ys)];
}
$('focusZone').onclick=()=>{
  const f=field();
  if(focus) focus=null;
  else {
    const bounds=f.box || extent(dots[f.at].filter(p=>p[4]===f.place));
    focus={field:f,at:f.at,bounds:bounds.slice(0,4)};
  }
  draw();
};
function draw() {
  const f = field(), snap = f.kind === 'snapshot';
  const points = snap ? (dots[f.at] || []) : [];
  if(focus && (focus.field!==f || focus.at!==f.at)) focus=null;
  const button=$('focusZone');
  button.hidden=!snap || (!f.place && !f.box);
  const blocked=template.map==='*'?'noMixedZone':f.place && template.fields.length>=64?'fullList':
    f.place && !points.some(p=>p[4]===f.place)?(points.length?'noPoints':'noPlot'):
    f.box && !validBox(f)?'zoneHint':'';
  button.textContent=t(focus?'resetPlot':f.box?'focusBox':'splitZone');
  button.disabled=Boolean(blocked && !focus);
  button.title=button.disabled?t(blocked):'';
  button.setAttribute('aria-pressed',String(Boolean(focus)));
  $('seconds').textContent = snap ? '+'+f.at+'s' : '';
  $('plotHint').textContent = t(!snap?'selectSnap':f.place?(focus?'splitHint':blocked||'tagPlotHint'):'plotHint');
  ctx.clearRect(0,0,640,460);
  ctx.font = '21px Consolas, monospace';
  ctx.textAlign = 'center'; ctx.fillStyle = '#97abba';
  if (!snap) { ctx.fillText('ƒx   /   ⇄',320,230); transform = null; return; }
  const [x0,x1,y0,y1]=focus?.bounds || (points.length?extent(points):[-5300,5300,-3500,3500]);
  const cx=(x0+x1)/2, cy=(y0+y1)/2;
  const span=focus?100:500;
  const scale=Math.min(530/Math.max(span,x1-x0),350/Math.max(span,y1-y0));
  const X = n => 320+(n-cx)*scale, Y = n => 230-(n-cy)*scale;
  const limit=n=>Math.max(-65536,Math.min(65536,Math.round(n)));
  transform = (x,y) => [limit(cx+(x-320)/scale),limit(cy-(y-230)/scale)];
  const step = [25,50,100,250,500,1000,2000,4000,8000,16000].find(n=>n*scale>=100) ?? 32000;
  ctx.strokeStyle = '#263744'; ctx.lineWidth = 2; ctx.fillStyle = '#8296aa';
  for(let i = Math.floor((cx-320/scale)/step)*step; i<=cx+320/scale; i+=step) {
    if(X(i)>0 && X(i)<640) {
      ctx.beginPath(); ctx.moveTo(X(i),0); ctx.lineTo(X(i),460); ctx.stroke();
      if(X(i)>70 && X(i)<603) ctx.fillText(i,X(i),447);
    }
  }
  for(let i=Math.floor((cy-230/scale)/step)*step; i<=cy+230/scale; i+=step) {
    if(Y(i)>0 && Y(i)<460) {
      ctx.beginPath(); ctx.moveTo(0,Y(i)); ctx.lineTo(640,Y(i)); ctx.stroke();
      if(Y(i)>24 && Y(i)<415) ctx.fillText(i,38,Y(i)-5);
    }
  }
  ctx.fillText('X',622,447); ctx.fillText('Y',22,26);
  const box=anchor?.pending || f.box;
  if(box) {
    const [a,b,c,d] = box;
    ctx.fillStyle = '#73ebc026'; ctx.strokeStyle = '#73ebc0'; ctx.lineWidth = 3;
    ctx.fillRect(X(a),Y(d),X(b)-X(a),Y(c)-Y(d));
    ctx.strokeRect(X(a),Y(d),X(b)-X(a),Y(c)-Y(d));
  }
  const visible=[];
  for (const [x,y,z,side,place,round] of points) {
    if(X(x)<0 || X(x)>640 || Y(y)<0 || Y(y)>460)continue;
    visible.push([X(x),Y(y),round,x,y,z]);
    const selected = (box ? [x,y,z].every((n,i)=>n>=box[2*i] && n<=box[2*i+1]) : !f.place || f.place === place)
      && (!f.side || f.side === 'any' || (side === 3 ? 'CT' : 'T') === f.side);
    ctx.beginPath(); ctx.arc(X(x),Y(y),selected?9:6,0,Math.PI*2);
    ctx.fillStyle = side === 3 ? '#79bbff' : '#ffb777'; ctx.globalAlpha = selected ? 1 : .47;
    ctx.fill(); ctx.globalAlpha = 1;
    if(selected) { ctx.strokeStyle = '#cde9ff';ctx.lineWidth = 2;ctx.stroke(); }
  }
  transform.points=visible;
  if(!points.length) {ctx.fillStyle='#becdd9';ctx.fillText(t('noPlot'),320,230);}
}
function coords(e) {
  const rect = canvas.getBoundingClientRect();
  const u=(e.clientX-rect.left)*640/rect.width,v=(e.clientY-rect.top)*460/rect.height;
  const [x,y]=transform(u,v);
  let closest=null,dist=14;
  for(const point of transform.points) {
    const d=Math.hypot(u-point[0],v-point[1]);
    if(d<dist){dist=d;closest=point;}
  }
  $('cursor').textContent=closest?'R'+closest[2]+' · '+['X','Y','Z'].map((k,i)=>k+' '+Math.round(closest[3+i])).join('  '):'X '+x+'  Y '+y;
  return [x,y];
}
canvas.onpointerdown = e => {
  if (!transform || running || !e.isPrimary || e.button!==0) return;
  anchor = {start:coords(e),field:field(),pointer:e.pointerId};
  canvas.setPointerCapture(e.pointerId);
};
canvas.onpointermove = e => {
  if(!transform || !e.isPrimary) return;
  const [x,y]=coords(e);
  if(!anchor || e.pointerId!==anchor.pointer) return;
  const [a,b] = anchor.start;
  anchor.pending=x===a||y===b?null:[Math.min(a,x),Math.max(a,x),Math.min(b,y),Math.max(b,y),...(field().box || [-65536,65536]).slice(-2)];
  draw();
};
canvas.onpointerup = e => {
  if(!anchor || e.pointerId!==anchor.pointer) return;
  const {pending,field:source}=anchor;
  anchor=null;
  const f = field();
  if(!pending || source!==f || running) return;
  if(focus && f.place) {
    if(template.fields.length>=64)return;
    const copy=structuredClone(f);
    delete copy.place;
    copy.box=pending;
    let n=1;
    do { copy.id=f.id.slice(0,32)+'_spot_'+n++; } while(template.fields.some(c=>c.id===copy.id));
    focus.field=copy;
    add(copy);
    $('box_name').focus();
    return;
  }
  autoZones.delete(f);
  f.box=pending;
  delete f.place; dirty(); editor();
};
canvas.onlostpointercapture = e => {
  if(anchor?.pointer===e.pointerId) {anchor=null;draw();}
};
canvas.onpointerleave = () => $('cursor').textContent = '';

function preview() {
  if(workspace){studio.output(results,running,files);return;}
  if(mapping){
    tactics.show(results,files,known,running);
    return;
  }
  const dataset=template?.dataset;
  $('cellInfo').hidden=true;
  if(!dataset)$('cutoffHint').textContent=cutoffText(template?.cutoff);
  review(template && !dataset ? field() : null,results[0],t);
  formulaPanel(template && !dataset?template:null,index,results[0],t);
  const inputs=template && !dataset && openingGear(template,index);
  const example=inputs && results[0]?.tables.features.find(row=>
    [...inputs,field().id].every(key=>Number.isFinite(row[key])));
  $('gearExample').hidden=!example;
  if(example) {
    const [ct,tt]=inputs.map(id=>example[id]);
    $('gearExample').textContent=t('roundExample')+' '+example.round+' · '+t('gearInputs')+
      ' · '+ct+' − '+tt+' = '+example[field().id];
  }
  const choices=dataset?[dataset]:template?.fields.every(f=>f.period==='match')?['summary']:
    template?.fields.some(f=>f.period)?['summary',...tables]:tables;
  if(!choices.includes(table))table=choices[0];
  $('tabs').replaceChildren(...choices.map(key=>{
    const button = node('button',dataset?t(key):tabLabel(key,template?.cutoff,t));
    button.dataset.table=key;
    if(!dataset)button.title=resultText(key,template?.cutoff)||t(key+'Help');
    button.setAttribute('aria-pressed', key===table);
    button.onclick = () => { table = key; preview(); };
    return button;
  }));
  $('download').disabled = !results.length || running;
  const scope=$('summary-scope');
  scope.hidden=table!=='summary'||!results.length;
  if(!results.length)scope.replaceChildren();
  $('help').textContent = resultText(table,template?.cutoff)||t(table+'Help');
  $('preview').replaceChildren();
  $('status').textContent = running ? t('busy')+(files.length?' '+busyIndex+' / '+files.length:'') : t('dirty');
  $('note').textContent = t('note');
  if(!results.length) return;
  const count = results.reduce((n,r)=>n+(dataset?r.count:r.tables.features.length),0);
  const reads = results.reduce((n,r)=>n+(dataset?Number(r.reads.fresh):r.reads.ticks),0);
  $('status').textContent = count+' '+t(dataset?'rowCount':'ready')+'  ·  '+(dataset?template.columns:template.fields).length+' '+t('columns')+(files.length?'  ·  '+reads+' '+t(dataset?'fresh':'reads'):'');
  let rows = results.flatMap(r=>r.tables[table]);
  const summary=table==='summary';
  if(summary){
    const selected=scope.value;
    const rounds=[...new Set(rows.filter(r=>r.period==='round').map(r=>r.round))].sort((a,b)=>a-b);
    const opts=[new Option(t('scopeAll'),'')];
    if(rows.some(r=>r.period==='match'))opts.push(new Option(t('scopeMatch'),'match'));
    if(rounds.length)opts.push(new Option(t('scopeRounds'),'round'));
    for(const n of rounds)opts.push(new Option(t('mapRound')+' '+n,String(n)));
    scope.replaceChildren(...opts);
    scope.setAttribute('aria-label',t('scopeLabel'));
    scope.value=opts.some(o=>o.value===selected)?selected:'';
    scope.onchange=preview;
    if(scope.value){
      rows=rows.filter(r=>r.period===scope.value||(r.period==='round'&&String(r.round)===scope.value));
      $('note').textContent=t('scopeNote');
    }
    $('status').textContent=rows.length+' '+t('rowCount')+' · '+t('summary');
  }
  if(!rows.length) $('note').textContent=t('emptyResult');
  const cols = dataset ? template.columns : summary?['demo','map','field','period','round','value','available_tick','status']:Object.keys(rows[0]);
  const active = dataset ? null : field().id;
  const grid = node('table',''), header = grid.createTHead().insertRow(), body = grid.createTBody();
  const first=dataset==='firsts';
  const audit=table==='timing'||table==='outcomes';
  const explainCells=!dataset&&['features','later'].includes(table);
  const timings=new Map();
  if(explainCells){
    const visible=new Set(rows.slice(0,200).map(row=>row.demo+'|'+row.round));
    for(const r of results){
      if(!r.tables.features.some(row=>visible.has(row.demo+'|'+row.round)))break;
      for(const time of r.tables.timing){
        if(!visible.has(time.demo+'|'+time.round))break;
        timings.set(time.demo+'|'+time.round+'|'+time.field,time);
      }
    }
  }
  if(first)grid.className='firstTable';
  for(const key of cols) {
    const title=dataset?nameOf(key,dataset,lang,template.filters.event):key;
    const heading={field:'fieldKey',period:'period',round:'mapRound',value:'periodValue',available_tick:'periodTick',status:'periodStatus'};
    const th=node('th',summary?t(heading[key]||key):audit?timingHeader(key):first?title:key,key===active?'active':'');
    if(audit)th.title=key;
    if(dataset) th.title=first?key:title;
    else if(['features','later'].includes(table)) {
      const idx=template.fields.findIndex(f=>f.id===key);
      if(idx>=0){
        const col=template.fields[idx];
        th.title=col.kind==='formula'?formulaMeaning(template,idx,t):describeField(col,t);
        th.tabIndex=0;
        const show=()=>{
          if(running)return;
          index=idx;
          editor();
          preview();
          $('roundEditor').scrollIntoView({block:'start'});
          $('list').children[index].scrollIntoView({block:'nearest'});
        };
        th.onclick=show;
        th.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();show();}};
      }
    }
    header.append(th);
  }
  for (const row of rows.slice(0,200)) {
    const tr = body.insertRow();
    for (const key of cols) {
      const raw = row[key];
      const value = key === 'demo' ? raw.slice(0,8) : typeof raw === 'number' ? +raw.toFixed(4) : raw;
      const td = node('td',value ?? '—',raw === null?'null':key===active?'active':'');
      if(summary&&key==='period')td.textContent=t(raw==='round'?'fullRound':'fullMatch');
      if(summary&&key==='status')td.textContent=t(raw);
      if(summary&&key==='field'&&value===active)td.classList.add('active');
      const time=explainCells&&timings.get(row.demo+'|'+row.round+'|'+key);
      if(time){
        const info=cellInfo(time,template.cutoff,table,t);
        td.title=info;
        td.tabIndex=0;
        td.setAttribute('aria-label',(value??'—')+' · '+info);
        td.onclick=()=>{
          $('cellInfo').textContent=info;
          $('cellInfo').hidden=false;
          grid.querySelector('.inspected')?.classList.remove('inspected');
          td.classList.add('inspected');
        };
        td.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();td.click();}};
      }
      if(raw !== null) {
        const status = ['action','payment_status','exit_reason'].includes(key);
        if(!time)td.title = status ? t(String(raw)) : String(raw);
        if(table==='timing'&&key==='status')td.textContent=timingStatus(raw,t);
        if(status && lang!=='en') {td.textContent=td.title; td.title=String(raw);}
        if(first){
          if(key==='place'||key==='other_place')td.textContent=placeName(raw);
          if(key==='event')td.textContent=t(eventLabel(raw));
          if(key==='relation')td.textContent=t(raw);
        }
      }
      tr.append(td);
    }
  }
  $('preview').append(grid);
}
async function post(url, payload, binary=false) {
  const headers={'Content-Type':'application/json'};
  if(mapping && url==='/preview')headers['X-CS2-View']='map';
  const response = await fetch(url,{method:'POST',headers,
    body:JSON.stringify(payload)});
  if(!response.ok) {
    const err = new Error((await response.json()).error || t('bad'));
    err.status = response.status; throw err;
  }
  return binary ? response.blob() : response.json();
}
async function read(file,template) {
  if(!file || known.has(file)) {
    try { return await post('/preview',{template,id:file?known.get(file):'sample'}); }
    catch(e) { if(!file || e.status !== 409) throw e; }
  }
  const data = new TextEncoder().encode(JSON.stringify(template));
  const size = new DataView(new ArrayBuffer(4));
  size.setUint32(0,data.byteLength);
  const result = await extractFile(new Blob([size,data,file]),file.size,progress,t,mapping);
  known.set(file,result.id);
  return result;
}
function error(e) { $('errors').textContent = e.message || t('bad'); }
function lock(busy) {
  running=busy;
  $('run').disabled=busy;
  for(const id of ['modes','studio','studioOutput','datasets','sourceControls','eventEditor','roundEditor','fileControls','fieldGuide']) $(id).inert=busy;
}
async function changeWorkspace(key) {
  if(running||!template)return;
  if(workspace===key&&!mapping)return;
  if(!workspace&&key==='dataset'&&!template.dataset)studio.useFields(trainingFields(template));
  try{localStorage.setItem('cs2fb.home',key||'classic');}catch{}
  workspace=key;
  if(mapping){
    const saved=previousEditor?.doc.map===template.map?previousEditor:null;
    activate(saved?.doc||draftFor(template.map,'rounds'),false,saved?.index);
  }
  else {dirty();render();}
  await run();
}
async function run() {
  if(running) return;
  lock(true);
  const version = ++revision;
  results = []; $('errors').textContent = '';
  busyIndex=1;
  preview();
  const pending = files.length ? files : [null];
  const issues = [];
  let succeeded=0;
  progress.start(files,workspace|| (mapping?'tactical':template.dataset || "rounds"));
  try {
    const query=workspace?studio.query():template;
    await post('/validate',{template:query});
    for(const [i,file] of pending.entries()) {
      progress.next(i);
      busyIndex=i+1;
      $('status').textContent = t('busy')+' '+busyIndex+' / '+pending.length;
      try {
        const output = await read(file,query);
        succeeded++;
        if(!results.some(x=>x.id===output.id)) results.push(output);
      } catch(e) { issues.push((file?file.name+' · ':'')+e.message); }
      if(revision !== version) { results = []; return; }
    }
    $('errors').textContent = issues.join('\n');
    if(mapping||workspace)return;
    observations=(results[0]?.spot_points||[]).map(([x,y,z,place])=>({x,y,z,place}));
    if(template.dataset) {
      // Keep the editor's dropdowns and time shortcuts on the same live options.
      Object.assign(suggestions,Object.fromEntries(Object.keys(results[0]?.options || {}).map(k=>[
        k,[...new Set(results.flatMap(r=>r.options[k]))].sort()
      ])));
      suggestions.names=Object.assign({},...results.map(r=>r.names));
      updateSuggestions(suggestions,template,t,dirty);
      return;
    }
    dots = results[0]?.dots || {};
    demoTags=new Set(results.flatMap(r=>r.place_names || []));
    items=[...new Set(results.flatMap(r=>r.inventory||[]))].sort();
    editor();
  } catch(e) { error(e); issues.push(e.message || t('bad')); }
  finally {
    lock(false);
    preview();
    const rows=results.reduce((n,r)=>n+(workspace?Object.values(r.counts).reduce((a,b)=>a+b,0):mapping?r.tactical.positions.length:template.dataset?r.count:r.tables.features.length),0);
    progress.finish(succeeded,issues,rows);
  }
}
function download(blob,name) {
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href=url; a.download=name; a.click();
  setTimeout(()=>URL.revokeObjectURL(url),10000);
}
$('run').onclick = run;
$('reviewRun').onclick = run;
$('download').onclick = async () => {
  const scope=table==='summary'?$('summary-scope').value:'';
  const format = $('format').value, name = table+(scope?'-'+scope:'')+'.'+format;
  try { download(await post('/download',{template,format,table,ids:results.map(r=>r.id),...(scope?{scope}:{})},true),name); }
  catch(e) { error(e); }
};
$('share').onclick = async () => {
  try {
    const content = JSON.stringify(template,null,2);
    await post('/validate',{template});
    download(new Blob([content],{type:'application/json'}),'cs2-features.json');
  } catch(e) { error(e); }
};
$('save').onclick = async () => {
  try {
    const copy = structuredClone(template);
    await post('/validate',{template:copy});
    const title = prompt(t('title'),template.map+' · '+t(template.dataset || 'rounds'))?.trim();
    if(!title || (saved.has(title) && !confirm(t('overwrite')))) return;
    const next = new Map(saved).set(title,copy);
    try { localStorage.setItem(storage,JSON.stringify([...next])); }
    catch { throw new Error(t('offline')); }
    saved=next; languages(); $('note').textContent=t('saved');
  } catch(e) { error(e); }
};
async function useTemplate(doc) {
  await post('/validate',{template:doc});
  if(doc.workspace) {
    if(doc.workspace!=='dataset')throw new Error(t('bad'));
    studio.importData(doc);
    workspace='dataset';
    activate(draftFor(doc.map,'rounds'));
    await run();
    return;
  }
  if(!doc.dataset)importedActive.add(doc.map);
  activate(structuredClone(doc));
}
async function showMap(request){
  if(running||!template||mapping)return;
  workspace='';
  tactics.request(request||{layer:files.length?'heat':'atlas'});
  openMap(template.map);
  await run();
}
async function regionToTag({map,at,box,name,side,period,measure,weapon}){
  if(running||!mapping)return;
  const doc=draftFor(map,'rounds');
  if(doc.fields.length>=64)return error(new Error(t('fullList')));
  let n=1;
  while(doc.fields.some(f=>f.id==='zone_'+n))n++;
  const zone={box,side:side||'any'};
  if(name)zone.box_name=name;
  const f=!period?{kind:'snapshot',life:'alive',agg:'count',at,...zone}:
    measure==='eventCount'?{kind:'interval',period,measure:'count',on:{event:'grenades',weapon,...zone}}:
    {kind:'region',period,measure,...zone};
  f.id='zone_'+n;
  doc.fields.push(f);
  workspace='';
  try{localStorage.setItem('cs2fb.home','classic');}catch{}
  activate(doc,false,doc.fields.length-1);
  await run();
  if(!$('errors').textContent)$('note').textContent=t(period?period+'PeriodHint':'zoneAdded');
  $('list').lastElementChild?.scrollIntoView({block:'nearest'});
}
function openMap(map){
  if(!mapping&&template)previousEditor={doc:template,index};
  activate({...structuredClone(catalog.movement.template),map},true);
}
function activate(doc,isMap=false,selection=0) {
  if(mapping)tactics.clear();
  mapping=isMap;
  focus=null;
  if(template?.map!==doc.map) {dots={};items=[];demoTags.clear();observations=[];}
  template=doc; index=selection; table=doc.dataset || (doc.fields.some(f=>f.period)?'summary':'features'); suggestions={};
  if(!mapping)drafts.set(draftKey(doc.map,doc.dataset),doc);
  dirty(); render();
}
function changeMap() {
  if(running || !template) return;
  let map=$('map').value;
  if(map===other) {
    $('map').value=template.map;
    const custom=prompt(t('invalidMap'));
    if(custom===null)return;
    map=canonicalMap(custom);
  }
  if(!/^(\*|[a-z0-9_]{1,64})$/.test(map)) {
    $('map').value=template.map;
    return error(new Error(t('invalidMap')));
  }
  if(map===template.map) return;
  if(mapping){openMap(map);run();return;}
  activate(draftFor(map,template.dataset,template));
  if(!files.length||workspace) run();
}
$('map').onchange=changeMap;
$('preset').onchange=async()=>{
  if(running || template.dataset)return;
  const map=template.map, mode=$('preset').value;
  if(mode==='imported')importedActive.add(map);
  else {
    importedActive.delete(map);
    preferred=mode;
  }
  activate(draftFor(map,'rounds'));
  await run();
};
$('saved').onchange = async () => {
  try { if($('saved').value) await useTemplate(saved.get($('saved').value)); }
  catch(e) { error(e); }
  $('saved').value='';
};
$('import').onclick = () => $('json').click();
$('json').onchange = async e => {
  const file = e.target.files[0]; e.target.value='';
  if(!file) return;
  try {
    if(file.size>131072) throw new Error(t('bad')+' (128 KiB)');
    await useTemplate(JSON.parse(await file.text()));
  } catch(err) { error(err); }
};
$('pick').onkeydown = e => { if(['Enter',' '].includes(e.key)) { e.preventDefault(); $('files').click(); } };
$('files').onchange = async e => {
  const selected = [...e.target.files].filter(f=>/\.dem$/i.test(f.name));
  e.target.value='';
  if(!selected.length) return error(new Error(t('missing')));
  studio.resetView();
  files=selected; focus=null; dots={}; items=[]; observations=[];demoTags.clear(); suggestions={}; dirty(); render();
  lock(true);
  try {
    const map=await detectMap(files,(i,n)=>{
      $('status').textContent=t('detecting')+' '+i+' / '+n;
    });
    const customAll=!workspace && template.map==='*' && !template.dataset &&
      JSON.stringify(template)!==JSON.stringify(presets['*']);
    if(map && map!==template.map && !customAll) {
      if(mapping)openMap(map);
      else activate(draftFor(map,template.dataset,template));
    }
  } finally { lock(false); }
  await run();
};
async function example() {
  if(template && !confirm(t(mapping?'mapResetFile':'reset'))) return;
  files=[]; dots={}; items=[];observations=[];demoTags.clear();
  studio.resetView();
  if(!presets) {
    lock(true);
    try {
      const get=async path=>(await fetch(path)).json();
      let places;
      [catalog,{presets,coaches,places,reserved}]=await Promise.all([get('/datasets.json'),get('/presets.json')]);
      loadPlaces(places);
    } finally { lock(false); }
  }
  const map=template?.map || (workspace||location.hash==='#tactical'?'de_inferno':'de_nuke');
  if(workspace) {activate(draftFor(map,'rounds'));await run();return;}
  if(mapping||(!template&&location.hash==='#tactical')){openMap(map);await run();return;}
  importedActive.delete(map);
  drafts.delete(draftKey(map,'rounds'));
  activate(draftFor(map,'rounds'));
  await run();
}
$('example').onclick = () => example().catch(error);
languages();
example().catch(error);
