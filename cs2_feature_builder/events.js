// The server supplies valid columns and default choices for each dataset.
const $ = id => document.getElementById(id);
export const labels = {
  rounds:['Round features','逐回合特征'], grenades:['Grenades','道具投掷'], kills:['Kills','击杀'], damage:['Damage','伤害'],
  grenadesHelp:['One row per throw. Time and place refer to release. Effect columns use later events. Missing or ambiguous matches stay blank.','每行一次投掷。时间和位置取投掷时点，生效列来自后续事件，缺失或有歧义时留空。'],
  killsHelp:['One row per death. Filters describe the attacker. Distance is between the players at the event, in world units.','每行一次死亡事件。按击杀者筛选，距离为事件发生时双方的三维距离，单位为游戏世界坐标。'],
  damageHelp:['One row per hurt event. Damage is the raw game value and may exceed remaining HP. Filters describe the attacker.','每行一次受伤事件。按攻击者筛选，游戏记录的原始伤害可能超过剩余血量。'],
  rowCount:['rows','条记录'], selected:['selected','已选'], filter:['Event filters','事件筛选'], output:['Export columns','导出字段'],
  allFields:['Select all','全选'], clear:['Clear','清空'], recommended:['Default','默认'], fire:['Fire only','只看燃烧类'],
  from_s:['From (s)','起始秒数'],to_s:['To (s)','截止秒数'],zero:['Seconds after freeze end · inclusive','冻结结束后秒数，含起止时刻'],
  eventTime:['Review events','查看事件明细'],eventIntro:['Choose filters and columns to extract one row per event.','按时间、选手和地点筛选，勾选要导出的列。'],
  fresh:['new reads','份新解析'],emptyResult:['No matching records. Try wider filters.','无符合条件的记录，可放宽筛选条件。'],
  eventWeapon:['Weapon','武器'],eventType:['Grenade type','道具类型'],allFire:['Molotov + incendiary','燃烧瓶 + 燃烧弹'],
  molotov:['Molotov','燃烧瓶'],incgrenade:['Incendiary','燃烧弹'],hegrenade:['HE grenade','高爆手雷'],flashbang:['Flashbang','闪光弹'],smokegrenade:['Smoke','烟雾弹'],decoy:['Decoy','诱饵弹'],
  eventPlace:['Place label','位置标签'], playerId:['Player ID','选手 ID']
};
const columnNames = {
  demo:['Demo ID','录像 ID'],map:['Map','地图'],round:['Round','回合'],event_id:['Event ID','事件 ID'],time_s:['Time (s)','事件秒数'],tick:['Tick','事件 tick'],
  player_id:['Player ID','选手 ID'],side:['Side','阵营'],weapon:['Weapon','武器'],place:['Place','位置标签'],
  victim_id:['Victim ID','受害者 ID'],victim_side:['Victim side','受害者阵营'],victim_place:['Victim place','受害者位置'],
  relation:['Relation','双方关系'],hitgroup:['Hit group','命中部位'],distance_units:['Distance','双方距离'],
  effect_s:['Effect time (s)','生效秒数'],end_s:['End time (s)','结束秒数'],duration_s:['Duration (s)','持续秒数'],effect_status:['Match status','关联状态'],
  headshot:['Headshot','爆头'],through_smoke:['Through smoke','穿烟'],penetrations:['Penetrations','穿透次数'],noscope:['No scope','未开镜'],assister_id:['Assister ID','助攻者 ID'],
  dmg_health:['HP damage','生命伤害'],dmg_armor:['Armor damage','护甲伤害'],hp_after:['HP left','剩余血量'],armor_after:['Armor left','剩余护甲']
};
for (const axis of 'xyz') {
  const a = axis.toUpperCase();
  columnNames[axis] = [a,a];
  columnNames['effect_'+axis] = ['Effect '+a,'生效 '+a];
  columnNames['victim_'+axis] = ['Victim '+a,'受害者 '+a];
}
export function nameOf(key, kind, lang) {
  const pair = kind === 'grenades' && key==='weapon' ? labels.eventType :
    kind === 'grenades' && key==='place' ? ['Throw location','投掷区域'] :
    kind === 'grenades' && key==='time_s' ? ['Throw time (s)','投掷秒数'] : columnNames[key];
  return pair?.[lang==='en'?0:1] ?? key;
}
function el(tag, text='', cls='') {
  const n=document.createElement(tag); n.textContent=text; n.className=cls; return n;
}
function action(label,fn) {
  const button=el('button',label);
  button.onclick=fn;
  return button;
}
export function eventsEditor(doc, spec, lang, t, dirty, choices) {
  const kind=doc.dataset, f=doc.filters, root=$('eventEditor');
  const panel=el('section','','panel'), columns=el('section','','panel');
  root.replaceChildren(panel,columns);
  const head=el('div','','row heading'), inputs=el('div','','eventInputs');
  head.append(el('h2',t('filter')));
  panel.append(head,inputs);
  function control(key,label,options) {
    const wrap=el('label'), input=el(options?'select':'input');
    input.id='filter-'+key;
    if(options) {
      for(const [value,caption] of options) input.add(new Option(caption,value));
    } else if(key.endsWith('_s')) {
      input.type='number'; input.min='0'; input.step='any';input.max='3600';
      input.placeholder=key==='from_s'?'0':t('any');
    } else {
      input.placeholder=t('any');
      input.setAttribute('list','options-'+key);
      const list=el('datalist'); list.id='options-'+key;
      inputs.append(list);
    }
    input.value=f[key] ?? '';
    input.oninput=()=>{
      if(input.value==='') delete f[key];
      else f[key]=input.type==='number'?Number(input.value):input.value;
      dirty();
    };
    if(options && f[key] === 'any') input.value='';
    wrap.append(el('span',label),input); inputs.append(wrap);
    return input;
  }
  const types=['fire','molotov','incgrenade','smokegrenade','flashbang','hegrenade','decoy'];
  const grenades=kind==='grenades';
  const item=control('weapon',t(grenades?'eventType':'eventWeapon'),grenades?
    [['',t('any')],...types.map(k=>[k,t(k==='fire'?'allFire':k)])]:null);
  if(grenades) head.append(action(t('fire'),()=>{item.value='fire';item.oninput();}));
  control('side',t('side'),[['',t('any')],['CT','CT'],['T','T']]);
  control('player_id',t('playerId')); control('place',t('eventPlace'));
  control('from_s',t('from_s'));control('to_s',t('to_s'));
  panel.append(el('p',t('zero')));
  const toolbar=el('div','','row heading'),count=el('span','','push');
  toolbar.append(el('h2',t('output')),count);
  const checks=el('div','','checks');
  function sync() {
    count.textContent=doc.columns.length+' / '+spec.fields.length;
    for(const c of checks.querySelectorAll('input')) c.checked=doc.columns.includes(c.value);
  }
  function replace(keys) {doc.columns=keys.slice(); sync(); dirty();}
  toolbar.append(action(t('recommended'),()=>replace(spec.template.columns)),action(t('allFields'),()=>replace(spec.fields)),action(t('clear'),()=>replace([])));
  for(const key of spec.fields) {
    const label=el('label'), c=el('input'), line=el('span',nameOf(key,kind,lang));
    c.type='checkbox';c.value=key;c.id='col-'+key;
    c.onchange=()=>replace(c.checked?[...doc.columns,key]:doc.columns.filter(k=>k!==key));
    line.append(el('code',key));label.append(c,line);checks.append(label);
  }
  columns.append(toolbar,checks);
  sync(); updateSuggestions(choices);
}
export function updateSuggestions(choices) {
  for(const [key,values] of Object.entries(choices)) {
    const list=$('options-'+key);
    if(list) list.replaceChildren(...values.map(x=>new Option(x,x)));
  }
}
