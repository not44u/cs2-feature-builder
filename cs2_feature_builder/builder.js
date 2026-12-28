import {initialLanguage, preferenceKey} from './strings.js';
import {eventsEditor, labels, nameOf, updateSuggestions} from './events.js';

import {progressLabels, progressPanel, extractFile} from './progress.js';
import {roundLabels, mapNames, canonicalMap, mapTitle, placeLabels, detectMap, explain, trySnapshot} from './rounds.js';

const $ = id => document.getElementById(id);
const words = {
  ...labels, ...progressLabels, ...roundLabels,
  builder:['Build a round dataset','构建逐回合数据集'],
  intro:['Build one row per round from local CS2 demos.','从本地 CS2 录像提取特征，每回合一行。'],
  sample:['example','示例'], choose:['＋ Choose .dem files','＋ 选择录像（可多选）'],
  synthetic:['Synthetic','合成示例'], files:['demos','份录像'],
  map:['Map','地图'], cutoff:['Feature cutoff','特征截止'], templates:['My templates','我的模板'],
  save:['Save','保存'], import:['Import','导入'], share:['Export JSON','导出 JSON'],
  fields:['Fields','字段'], add:['＋ Add field','＋ 新增字段'], edit:['Field settings','字段设置'],
  copy:['Duplicate','复制'], del:['Remove','删除'], name:['Column name','列名（英文）'], type:['Field type','字段类型'],
  snapshot:['Player snapshot','选手快照'], formula:['Formula / rule','公式 / 条件组合'], trade:['Opening trade','首杀后补枪'],
  at:['After freeze (s)','冻结结束后 (秒)'], side:['Side','阵营'], life:['Life','状态'], agg:['Aggregate','聚合'],
  alive:['Alive','存活'], dead:['Dead','阵亡'], any:['Any','不限'], count:['Count','人数'], sum:['Sum','合计'],
  min:['Minimum','最小值'], max:['Maximum','最大值'], mean:['Mean','平均值'], area:['Region','区域'],
  tag:['Game label','游戏区域标签'], box:['XYZ box','三维坐标框'], place:['Exact place label','精确标签'], metric:['Measure','数值字段'],
  current_equip_value:['Equipment value','装备价值'], health:['Health','生命值'], armor_value:['Armor','护甲值'], balance:['Cash','现金'],
  tagHint:['Match last_place_name exactly. This label can persist after leaving a location.','精确匹配游戏上报的 last_place_name，离开区域后仍可能保留上一个标签。'],
  boxHint:['Inclusive bounds in world units. Set Z to separate floors.','世界坐标，包含边界。请用 Z 高度区分上下层。'],
  anyHint:['Includes the whole map. Use * in Map for all maps.','覆盖全图。地图输入 * 可处理不同地图。'],
  equipment:['Loadout filters','装备筛选'], weapon:['Inventory item (exact)','持有物品（全名）'], gear:['Required','必备装备'],
  helmet:['Helmet','头盔'], defuser:['Defuse kit','拆弹器'], armor:['Armor','护甲'], value:['Min. value','最低装备价值'],
  expr:['Expression','计算表达式'], syntax:['Use earlier columns, numbers, + - * /, comparisons, and / or / not. Click to insert.','可用前面的列、数字、+ - * /、比较运算、and / or / not。点击下方列名插入。'],
  window:['Window after first enemy kill (s)','首个敌我击杀后的窗口（秒）'],
  tradeHelp:['1 if a teammate of the first victim kills the opener within this window in the same round. 0 if untraded. No opening kill leaves a blank.','同回合内，首位受害者的队友在窗口内击杀首杀者记 1，否则记 0。没有首杀则留空。'],
  positions:['Position preview','位置预览'], plotHint:['Living players across rounds in the first demo. Drag to set an XY box.','首份录像各回合的存活选手。拖动框选 XY 范围。'],
  noPlot:['Run a snapshot to see positions.','请先预览此时间点的快照。'], selectSnap:['Select a snapshot field to draw a region.','选择快照字段后可以框选区域。'],
  run:['▶ Run preview','▶ 运行预览'], download:['↓ Export table','↓ 导出当前表'],
  features:['Features','特征'], later:['Later','截止后'], timing:['Availability','可用时点'], outcomes:['Outcomes','回合结果'],
  featuresHelp:['Only values known by the cutoff. A dash means missing or later. See Availability for the reason.','仅含截止时刻已知的值。横线表示缺失或尚不可用，原因见「可用时点」。'],
  laterHelp:['Values first available after the cutoff. Keep these out of model inputs.','截止时刻之后才可用的值。不要当作截止前的模型输入。'],
  timingHelp:['Seconds from freeze end. ended = round over, missing_tick = incomplete snapshot, missing_input = unavailable operand.','相对冻结结束的秒数。ended 表示已结束，missing_tick 表示快照不全，missing_input 表示公式缺少输入。'],
  outcomesHelp:['Round duration and winner. Join labels using demo, map and round.','回合时长和胜方。用 demo、map 和 round 关联标签。'],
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
const kinds = ['snapshot','formula','trade'];
const tables = ['features','later','timing','outcomes'];
const names = ['X min','X max','Y min','Y max','Z min','Z max'];
const defaults = [-1000,1000,-1000,1000,-1000,1000];
let template, index = 0, files = [], results = [], table = 'features';
let catalog = {}, suggestions = {}, presets, reserved;
const drafts = new Map();
const draftKey = (map,kind) => map+'|'+(kind || 'rounds');
function draftFor(map,kind,carry=null) {
  const savedDraft=drafts.get(draftKey(map,kind));
  if(savedDraft) return savedDraft;
  const rounds=!kind || kind==='rounds';
  const base=rounds ? (Object.hasOwn(presets,map)?presets[map]:presets['*']) : carry || catalog[kind].template;
  const doc=structuredClone(base);
  doc.map=map;
  if(!rounds && carry && carry.map!=='*') {
    // Keep event choices like Fire only, but never transfer a different map's geometry.
    delete doc.filters.box;
    delete doc.filters.place;
    delete doc.filters.player_id;
  }
  return doc;
}
let dots = {}, running = false, revision = 0, busyIndex = 0;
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
function choices(id, values) {
  $(id).replaceChildren(...Array.from(new Set(values), x => new Option(x, x)));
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
choices('maps',mapNames);
choices('weapons',['AWP','AK-47','M4A1-S','M4A4','Desert Eagle','Smoke Grenade','Flashbang','C4 Explosive']);
for (const [i, label] of names.entries()) {
  const wrapper = node('label',label);
  const input = document.createElement('input');
  input.type = 'number'; input.step = 'any'; input.id = 'axis'+i;
  wrapper.append(input); $('bounds').append(wrapper);
}
function list() {
  $('count').textContent = template.fields.length;
  $('add').disabled = $('clone').disabled = template.fields.length >= 64;
  $('remove').disabled = template.fields.length === 1;
  $('list').replaceChildren(...template.fields.map((f,i) => {
    const b = node('button','',f.kind);
    b.setAttribute('aria-pressed',i === index);
    const hint = f.kind === 'snapshot' ? '+'+f.at+'s' : f.kind === 'trade' ? f.window+'s' : '';
    b.append(node('b',f.kind === 'snapshot' ? (f.side === 'T' ? 'T' : f.side === 'CT' ? 'CT' : '•') : f.kind === 'formula' ? 'ƒx' : '⇄', f.side === 'T' ? 't' : ''),
             node('span',f.id), node('em',hint));
    b.title = f.expr || f.place || f.id;
    b.onclick = () => { index = i; editor(); preview(); };
    return b;
  }));
}
function render() {
  const dataset=template.dataset;
  $('datasets').replaceChildren(...['rounds',...Object.keys(catalog)].map(key=>{
    const b=node('button',t(key)); b.id='dataset-'+key;
    b.setAttribute('aria-pressed',key===(dataset || 'rounds'));
    b.onclick=async()=>{
      if(running || key===(dataset || 'rounds')) return;
      activate(draftFor(template.map,key));
      await run();
    };
    return b;
  }));
  $('roundEditor').hidden=Boolean(dataset);
  $('fieldGuide').hidden=Boolean(dataset);
  $('eventEditor').hidden=!dataset;
  $('cutoff').parentElement.hidden=Boolean(dataset);
  document.querySelector('h1').textContent=t(dataset?'eventTime':'builder');
  document.querySelector('.hero .muted').textContent=t(dataset?'eventIntro':'intro');
  const title=mapTitle(template.map,t);
  $('example').textContent=title+' '+t('sample');
  $('source').textContent = !files.length ? t('synthetic')+' · '+title : files.length === 1 ? files[0].name : files.length+' '+t('files');
  $('source').title = files.map(x=>x.name).join('\n');
  $('map').value = template.map;
  if(dataset) {
    const boxes=(drafts.get(draftKey(template.map,'rounds'))?.fields || []).filter(f=>f.box?.every(Number.isFinite));
    return eventsEditor(template,catalog[dataset],lang,t,dirty,suggestions,boxes);
  }
  $('cutoff').value = template.cutoff;
  choices('places',placeLabels(template.map,dots));
  editor();
}
function editor() {
  list();
  const f = field();
  $('name').value = f.id;
  opts('kind', kinds, f.kind);
  for (const key of kinds) $(key).hidden = key !== f.kind;
  if (f.kind === 'snapshot') {
    $('at').value = f.at;
    opts('side',['any','CT','T'],f.side);
    opts('life',['alive','dead','any'],f.life);
    opts('agg',['count','sum','mean','min','max'],f.agg);
    opts('metric',['current_equip_value','health','armor_value','balance','X','Y','Z'],f.metric);
    $('metricLabel').hidden = $('agg').value === 'count';
    const region = f.box ? 'box' : 'place' in f ? 'tag' : 'all';
    opts('area',['all','tag','box'],region);
    $('placeLabel').hidden = region !== 'tag';
    $('bounds').hidden = region !== 'box';
    $('place').value = f.place ?? '';
    $('areaHint').textContent = t(region === 'all' ? 'anyHint' : region+'Hint');
    names.forEach((_,i) => $('axis'+i).value = (f.box || defaults)[i]);
    $('weapon').value = f.weapon ?? '';
    $('min_value').value = f.min_value ?? 0;
    opts('gear',['any','helmet','armor','defuser'],f.gear);
    $('more').open = Boolean(f.weapon || f.min_value || (f.gear && f.gear !== 'any'));
  } else if (f.kind === 'formula') {
    $('expr').value = f.expr;
    $('refs').replaceChildren(...template.fields.slice(0,index).map(ref => {
      const b = node('button', ref.id);
      b.onclick = () => {
        const el = $('expr');
        el.setRangeText(ref.id, el.selectionStart, el.selectionEnd, 'end');
        el.focus(); el.dispatchEvent(new Event('input'));
      };
      return b;
    }));
  } else $('window').value = f.window;
  explain(template,index,t,reserved);
  draw();
}
function dirty() {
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
  $('name').select();
}
$('add').onclick = () => add({kind:'snapshot',at:template.cutoff,id:newId()});
$('clone').onclick = () => add({...structuredClone(field()),id:newId()});
$('tryAdd').onclick = () => add(trySnapshot(template.map));
$('remove').onclick = () => {
  template.fields.splice(index,1); index = Math.max(0,index-1); dirty(); editor();
};
$('kind').onchange = () => {
  const kind = $('kind').value;
  const config = kind === 'snapshot' ? {at:template.cutoff} : kind === 'formula' ? {expr:''} : {window:5};
  template.fields[index] = {id:field().id,kind,...config};
  dirty(); editor();
};
$('area').onchange = () => {
  const f = field();
  delete f.place; delete f.box;
  if ($('area').value === 'box') f.box = [...defaults];
  if ($('area').value === 'tag') f.place = placeLabels(template.map,dots)[0] || '';
  dirty(); editor();
};
for (const id of ['name','cutoff','at','life','side','agg','metric','place','gear','weapon','min_value','expr','window',...names.map((_,i)=>'axis'+i)]) {
  const el = $(id);
  el.oninput = () => {
    const v = el.type === 'number' ? (el.value === '' ? null : Number(el.value)) : el.value;
    if (id === 'cutoff') template[id] = v;
    else if (id.startsWith('axis')) field().box[Number(id.slice(-1))] = v;
    else field()[id === 'name' ? 'id' : id] = v;
    if (id === 'agg') $('metricLabel').hidden = v === 'count';
    dirty();
    if(!template.dataset) { list(); explain(template,index,t,reserved); draw(); }
  };
}

// World coordinates, Y up. The plot deliberately uses no map textures.
const canvas = $('canvas'), ctx = canvas.getContext('2d');
let transform, anchor;
function draw() {
  const f = field(), snap = f.kind === 'snapshot';
  const points = snap ? (dots[f.at] || []) : [];
  $('seconds').textContent = snap ? '+'+f.at+'s' : '';
  $('plotHint').textContent = t(snap ? 'plotHint' : 'selectSnap');
  ctx.clearRect(0,0,640,460);
  ctx.font = '21px Consolas, monospace';
  ctx.textAlign = 'center'; ctx.fillStyle = '#97abba';
  if (!snap) { ctx.fillText('ƒx   /   ⇄',320,230); transform = null; return; }
  const xs = points.map(p=>p[0]), ys = points.map(p=>p[1]);
  const cx = points.length ? (Math.min(...xs)+Math.max(...xs))/2 : 0;
  const cy = points.length ? (Math.min(...ys)+Math.max(...ys))/2 : 0;
  const scale = points.length ? Math.min(530/Math.max(500,Math.max(...xs)-Math.min(...xs)),
                                       350/Math.max(500,Math.max(...ys)-Math.min(...ys))) : .05;
  const X = n => 320+(n-cx)*scale, Y = n => 230-(n-cy)*scale;
  transform = (x,y) => [Math.round(cx+(x-320)/scale),Math.round(cy-(y-230)/scale)];
  const step = [100,250,500,1000,2000,4000,8000,16000].find(n=>n*scale>=100) ?? 32000;
  ctx.strokeStyle = '#263744'; ctx.lineWidth = 2; ctx.fillStyle = '#8296aa';
  for(let i = -65536 - (-65536 % step); i<=65536; i+=step) {
    if(X(i)>0 && X(i)<640) {
      ctx.beginPath(); ctx.moveTo(X(i),0); ctx.lineTo(X(i),460); ctx.stroke();
      if(X(i)>70 && X(i)<603) ctx.fillText(i,X(i),447);
    }
    if(Y(i)>0 && Y(i)<460) {
      ctx.beginPath(); ctx.moveTo(0,Y(i)); ctx.lineTo(640,Y(i)); ctx.stroke();
      if(Y(i)>24 && Y(i)<415) ctx.fillText(i,38,Y(i)-5);
    }
  }
  ctx.fillText('X',622,447); ctx.fillText('Y',22,26);
  if(f.box) {
    const [a,b,c,d] = f.box;
    ctx.fillStyle = '#73ebc026'; ctx.strokeStyle = '#73ebc0'; ctx.lineWidth = 3;
    ctx.fillRect(X(a),Y(d),X(b)-X(a),Y(c)-Y(d));
    ctx.strokeRect(X(a),Y(d),X(b)-X(a),Y(c)-Y(d));
  }
  for (const [x,y,z,side,place] of points) {
    const selected = (!f.place || f.place === place) && (!f.box || [x,y,z].every((n,i)=>n>=f.box[2*i] && n<=f.box[2*i+1]))
      && (!f.side || f.side === 'any' || (side === 3 ? 'CT' : 'T') === f.side);
    ctx.beginPath(); ctx.arc(X(x),Y(y),selected?9:6,0,Math.PI*2);
    ctx.fillStyle = side === 3 ? '#79bbff' : '#ffb777'; ctx.globalAlpha = selected ? 1 : .47;
    ctx.fill(); ctx.globalAlpha = 1;
    if(selected) { ctx.strokeStyle = '#cde9ff';ctx.lineWidth = 2;ctx.stroke(); }
  }
  if(!points.length) {ctx.fillStyle='#becdd9';ctx.fillText(t('noPlot'),320,230);}
}
function coords(e) {
  const rect = canvas.getBoundingClientRect();
  return transform((e.clientX-rect.left)*640/rect.width,(e.clientY-rect.top)*460/rect.height);
}
canvas.onpointerdown = e => {
  if (!transform || running) return;
  anchor = coords(e); canvas.setPointerCapture(e.pointerId);
};
canvas.onpointermove = e => {
  if(!transform) return;
  const [x,y] = coords(e); $('cursor').textContent = 'X '+x+'  Y '+y;
  if(!anchor) return;
  const [a,b] = anchor;
  if(x === a || y === b) return;
  const f = field();
  f.box = [Math.min(a,x),Math.max(a,x),Math.min(b,y),Math.max(b,y),...(f.box || [-65536,65536]).slice(-2)];
  delete f.place; dirty(); editor();
};
canvas.onlostpointercapture = () => anchor = null;
canvas.onpointerleave = () => $('cursor').textContent = '';

function preview() {
  const dataset=template?.dataset;
  $('tabs').replaceChildren(...(dataset?[dataset]:tables).map(key=>{
    const button = node('button',t(key));
    button.setAttribute('aria-pressed', key===table);
    button.onclick = () => { table = key; preview(); };
    return button;
  }));
  $('download').disabled = !results.length || running;
  $('help').textContent = t(table+'Help');
  $('preview').replaceChildren();
  $('status').textContent = running ? t('busy')+(files.length?' '+busyIndex+' / '+files.length:'') : t('dirty');
  $('note').textContent = t('note');
  if(!results.length) return;
  const count = results.reduce((n,r)=>n+(dataset?r.count:r.tables.features.length),0);
  const reads = results.reduce((n,r)=>n+(dataset?Number(r.reads.fresh):r.reads.ticks),0);
  $('status').textContent = count+' '+t(dataset?'rowCount':'ready')+'  ·  '+(dataset?template.columns:template.fields).length+' '+t('columns')+(files.length?'  ·  '+reads+' '+t(dataset?'fresh':'reads'):'');
  const rows = results.flatMap(r=>r.tables[table]);
  if(!rows.length) $('note').textContent=t('emptyResult');
  const cols = dataset ? template.columns : Object.keys(rows[0]);
  const active = dataset ? null : field().id;
  const grid = node('table',''), header = grid.createTHead().insertRow(), body = grid.createTBody();
  for(const key of cols) {
    const th=node('th',key,key===active?'active':'');
    if(dataset) th.title=nameOf(key,dataset,lang);
    header.append(th);
  }
  for (const row of rows.slice(0,200)) {
    const tr = body.insertRow();
    for (const key of cols) {
      const raw = row[key];
      const value = key === 'demo' ? raw.slice(0,8) : typeof raw === 'number' ? +raw.toFixed(4) : raw;
      const td = node('td',value ?? '—',raw === null?'null':key===active?'active':'');
      if(raw !== null) {
        const status = ['action','payment_status','exit_reason'].includes(key);
        td.title = status ? t(String(raw)) : String(raw);
        if(status && lang!=='en') {td.textContent=td.title; td.title=String(raw);}
      }
      tr.append(td);
    }
  }
  $('preview').append(grid);
}
async function post(url, payload, binary=false) {
  const response = await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify(payload)});
  if(!response.ok) {
    const err = new Error((await response.json()).error || t('bad'));
    err.status = response.status; throw err;
  }
  return binary ? response.blob() : response.json();
}
async function read(file) {
  if(!file || known.has(file)) {
    try { return await post('/preview',{template,id:file?known.get(file):'sample'}); }
    catch(e) { if(!file || e.status !== 409) throw e; }
  }
  const data = new TextEncoder().encode(JSON.stringify(template));
  const size = new DataView(new ArrayBuffer(4));
  size.setUint32(0,data.byteLength);
  const result = await extractFile(new Blob([size,data,file]),file.size,progress,t);
  known.set(file,result.id);
  return result;
}
function error(e) { $('errors').textContent = e.message || t('bad'); }
function lock(busy) {
  running=busy;
  $('run').disabled=busy;
  for(const id of ['datasets','sourceControls','eventEditor','roundEditor','fileControls','fieldGuide']) $(id).inert=busy;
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
  progress.start(files,template.dataset || "rounds");
  try {
    await post('/validate',{template});
    for(const [i,file] of pending.entries()) {
      progress.next(i);
      busyIndex=i+1;
      $('status').textContent = t('busy')+' '+busyIndex+' / '+pending.length;
      try {
        const output = await read(file);
        succeeded++;
        if(!results.some(x=>x.id===output.id)) results.push(output);
      } catch(e) { issues.push((file?file.name+' · ':'')+e.message); }
      if(revision !== version) { results = []; return; }
    }
    $('errors').textContent = issues.join('\n');
    if(template.dataset) {
      suggestions=Object.fromEntries(Object.keys(results[0]?.options || {}).map(k=>[
        k,[...new Set(results.flatMap(r=>r.options[k]))].sort()
      ]));
      suggestions.names=Object.assign({},...results.map(r=>r.names));
      updateSuggestions(suggestions);
      return;
    }
    dots = results[0]?.dots || {};
    choices('places',placeLabels(template.map,dots));
    draw();
  } catch(e) { error(e); issues.push(e.message || t('bad')); }
  finally {
    lock(false);
    preview();
    const rows=results.reduce((n,r)=>n+(template.dataset?r.count:r.tables.features.length),0);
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
$('download').onclick = async () => {
  const format = $('format').value, name = table+'.'+format;
  try { download(await post('/download',{template,format,table,ids:results.map(r=>r.id)},true),name); }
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
  activate(structuredClone(doc));
}
function activate(doc) {
  if(template?.map!==doc.map) dots={};
  template=doc; index=0; table=doc.dataset || 'features'; suggestions={};
  drafts.set(draftKey(doc.map,doc.dataset),doc);
  dirty(); render();
}
function changeMap() {
  if(running || !template) return;
  const map=canonicalMap($('map').value);
  if(!/^(\*|[a-z0-9_]{1,64})$/.test(map)) {
    $('map').value=template.map;
    return error(new Error(t('invalidMap')));
  }
  $('map').value=map;
  if(map===template.map) return;
  activate(draftFor(map,template.dataset,template));
  if(!files.length) run();
}
$('map').onfocus=()=> $('map').select();
$('map').oninput=()=>{ if(mapNames.includes($('map').value.trim().toLowerCase())) changeMap(); };
$('map').onchange=changeMap;
$('map').onkeydown=e=>{ if(e.key==='Enter') { e.preventDefault(); changeMap(); } };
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
    if(file.size>32768) throw new Error(t('bad')+' (32 KiB)');
    await useTemplate(JSON.parse(await file.text()));
  } catch(err) { error(err); }
};
$('pick').onkeydown = e => { if(['Enter',' '].includes(e.key)) { e.preventDefault(); $('files').click(); } };
$('files').onchange = async e => {
  const selected = [...e.target.files].filter(f=>/\.dem$/i.test(f.name));
  e.target.value='';
  if(!selected.length) return error(new Error(t('missing')));
  files=selected; dots={}; suggestions={}; dirty(); render();
  lock(true);
  try {
    const map=await detectMap(files,(i,n)=>{
      $('status').textContent=t('detecting')+' '+i+' / '+n;
    });
    const customAll=template.map==='*' && !template.dataset &&
      JSON.stringify(template)!==JSON.stringify(presets['*']);
    if(map && map!==template.map && !customAll) activate(draftFor(map,template.dataset,template));
  } finally { lock(false); }
  await run();
};
async function example() {
  if(template && !confirm(t('reset'))) return;
  files=[]; dots={};
  if(!presets) {
    lock(true);
    try {
      const get=async path=>(await fetch(path)).json();
      [catalog,{presets,reserved}]=await Promise.all([get('/datasets.json'),get('/presets.json')]);
    } finally { lock(false); }
  }
  const map=template?.map || 'de_nuke';
  drafts.delete(draftKey(map,'rounds'));
  activate(draftFor(map,'rounds'));
  await run();
}
$('example').onclick = () => example().catch(error);
languages();
example().catch(error);
