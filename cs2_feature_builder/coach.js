// Editors for event-based round fields. Choices serialize to the v1 JSON schema.
import {locationMenu} from './locations.js';
import {placeName} from './rounds.js';

export const coachKinds=['interval','trigger','link','distance','region'];
export const coachLabels={
  period:['Time range','统计时段'],customSeconds:['Custom seconds','自定义秒数'],
  fullRound:['Full round','整小局'],fullMatch:['Full match','整场比赛'],
  perRound:['Full round · one result per round','整小局 · 每小局单独统计'],
  perMatch:['Full match · one result per demo','整场比赛 · 每份录像汇总一次'],
  roundPeriodHint:['Freeze end to actual round end. Even short rounds count. See Period totals for all results.','每小局从冻结结束统计到实际结束，提前结束也按实统计。在「时段汇总」查看各小局结果。'],
  matchPeriodHint:['All live rounds in one demo. Players are deduplicated. First times are given within their round. Only in Period totals.','每份录像的全部正式小局合计，人数跨回合去重。首次事件给出所在回合和局内秒数。结果仅供复盘，见「时段汇总」。'],
  addRound:['＋ Full round','＋ 整小局'],addMatch:['＋ Full match','＋ 整场比赛'],
  periodQuick:['Add an event count, then choose the event and filters.','快速新增事件统计，可再选事件与筛选条件。'],
  periodValue:['Result','统计值'],periodStatus:['Status','状态'],periodTick:['Known at tick','可用 tick'],
  summary:['Period totals','时段汇总'],
  summaryHelp:['One row per field and round or match. First times use seconds from freeze end in the indicated round. Review only.','整小局按回合逐行列出，整场比赛每份录像每项一行。首次时间为所在小局冻结结束后的秒数。汇总表仅供复盘。'],
  fieldKey:['Field','字段'],ending:['Match end','比赛结束'],
  interval:['Time range','时间区间统计'],trigger:['Positions around an event','事件前后站位统计'],
  optionalPlace:['Limit event location (optional)','限定事件地点（可选）'],
  impact:['Attacker → victim','攻击者 → 受害者'],firstMatch:['First match','首次匹配'],
  allLocations:['All locations','全图'],clearZone:['Clear location','取消地点限制'],
  triggerPurpose:['Count or aggregate players around the first matching event in each round. For individual names, places and times use First events.',
    '本列统计每回合首次匹配事件前后的选手人数或其他数值。要查每名队员的时间和位置，点下方明细。'],
  link:['Event sequence','事件关联'],distance:['Spatial relationship','空间关系'],region:['Region behavior','区域行为'],
  shortcuts:['Event shortcut','事件关联快捷项'],coachTitle:['Coach examples','教练示例'],
  coachAdd:['Add five examples · cutoff ≥ 30 s','添加五个示例 · 截止至少 30 秒'],
  coachIntro:['Examples use the current map. Adjust the place or reuse an XYZ box drawn in Player snapshot.','示例跟随当前地图，可改标签，或复用在选手快照中画好的三维框。'],
  coachAddOne:['Add example','添加此例'],measure:['Result','统计结果'],eventCount:['Event count','事件次数'],
  on:['First matching event','首次匹配事件'],then:['Follow-up event','后续事件'],sourceEvent:['Event','统计事件'],
  players:['Distinct players','不同选手人数'],first_s:['First event (s)','首次发生秒数'],damage_sum:['Raw HP damage','原始生命伤害总和'],
  offset:['Offset from event (s)','相对事件偏移（秒）'],targetPlayers:['Snapshot filters','快照选手条件'],
  actorSide:['Acting side','行动方阵营'],attackerSide:['Attacking side','攻击方阵营'],location:['Whose position?','按谁的位置筛选'],
  actor:['Attacker','攻击者'],victim:['Victim','受害者'],throwPlace:['Throw location','出手地点'],
  eventZone:['Event location','事件地点'],windowS:['Window (s)','窗口（秒）'],match:['Link by','关联对象'],
  same_actor:['Same actor','同一行动者'],same_side:['Same acting side','同一行动阵营'],opposite_side:['Opposing side','对方阵营'],
  same_victim:['Same victim','同一受害者'],same_pair:['Same attacker and victim','攻击者与受害者均相同'],
  occurred:['Yes / no (1 / 0)','是否发生（1 / 0）'],delay_s:['Delay (s)','间隔秒数'],
  nearest_ally:['Victim to nearest living ally','受害者到最近存活队友'],duel:['Attacker to victim','攻击者到受害者'],
  entry_s:['First entry (s)','首次进入秒数'],exit_s:['First exit (s)','首次离开秒数'],first_seen_s:['First presence (s)','首次在场秒数'],
  returns:['Return count','离开后返回次数'],person_s:['Total player-seconds','累计停留（人秒）'],
  enemyHit:['Enemy damage','敌我伤害'],enemyKill:['Enemy kill','敌我击杀'],
  intervalQ:['How many fire grenades were thrown from {place} in the first 30 seconds?','前 30 秒从{place}投出了几颗火？'],
  triggerQ:['How many CTs were in {place} two seconds before the first enemy hit there?','{place}首次有人受到敌方伤害前 2 秒，该区域有几名 CT？'],
  linkQ:['Did the first player hurt by an enemy die to an enemy within five seconds?','首位受到敌方伤害的选手，5 秒内被敌方击杀了吗？'],
  distanceQ:['At the first enemy kill, how far was the victim from the nearest living teammate?','首杀发生时，首位阵亡者离最近的存活队友有多远？'],
  regionQ:['When did a CT first enter {place} during the first 30 seconds?','前 30 秒，CT 第一次进入{place}是什么时候？'],
  intervalHow:['Set 0–30 s, Grenades, Fire only, throw location and Event count. Both endpoints count. An incomplete count window is blank.','选 0–30 秒、道具投掷、只看燃烧类，再选出手地点和事件次数。含起止时刻，区间未完整结束则次数留空。'],
  triggerHow:['Choose enemy damage and Victim, then enter −2. Set CT, Alive and Count below. A negative offset becomes known at the trigger.','选敌我伤害、受害者位置，偏移填 −2。下方选 CT、存活、人数。向前回看也要等到触发时才可用。'],
  linkHow:['Select damage → kill, Same victim, 5 s. Starts at the next tick and ends at the window or round end. No trigger leaves a blank.','选敌我伤害 → 敌我击杀、同一受害者、5 秒。从下一 tick 起算，含窗口末端，不跨回合。未触发留空。'],
  distanceHow:['Select Enemy kill and Victim to nearest living ally. XYZ distance in game units cannot establish visibility or a trade opportunity.','选敌我击杀和受害者到最近存活队友。三维直线距离按游戏单位计算，无法判断视线、掩体或能否补枪。'],
  regionHow:['Choose CT, a place and 0–30 s. Entry requires a change from outside to inside. First presence includes players already there.','选 CT、区域和 0–30 秒。进入需要观察到从外到内的变化。起始时已在区域内，请选首次在场。'],
  intervalNote:['Counts and sums require the full range. Throw positions are measured at release. Damage is the raw game value, including overkill.','计数和合计需要完整区间。投掷地点取出手位置。伤害取游戏原始值，可能超过剩余血量。'],
  triggerNote:['Negative offsets look back. Wait until both event and snapshot have occurred. Damage includes utility hits.','偏移为负表示往回看。触发事件和快照都发生后，才能确定结果。敌我伤害包含道具伤害。'],
  linkNote:['Only later ticks in this round count. A match gives 1, an expired window gives 0. Delay stays blank without a match.','只看本回合后续 tick，匹配记 1，窗口结束未匹配记 0。若统计间隔，无匹配时留空。'],
  distanceNote:['Straight-line XYZ distance in game units. Nearest ally excludes the victim. A wall can block line of sight.','三维直线距离，单位为游戏坐标。最近队友不含受害者本人。隔墙也可能很近，不能据此判断能否补枪。'],
  regionNote:['Living players sampled every 0.25 s. The final step stops at round end. A return requires the same player to leave and re-enter in one round.','每 0.25 秒采样存活选手，末段人秒最多计到回合结束。返回要求同一选手在同一局离开再进入，死亡不算离开。'],
  roundDetail:['Field review · first demo','本列复盘 · 首份录像'],observed:['Known at','确定时间'],resultValue:['Value','结果'],why:['Status','状态'],
  ok:['Ready','可用'],no_event:['No event','未触发'],no_followup:['No match','无后续匹配'],ended:['Ended early','提前结束'],
  incomplete:['Incomplete','回合不全'],missing_tick:['Missing sample','缺少采样'],no_ally:['No living ally','无存活队友'],
  before_freeze:['Before start','早于开局'],empty:['No players','无人符合'],missing_input:['Missing input','输入缺失'],math_error:['Math error','计算错误'],no_opening:['No opener','无首杀'],
  reviewHint:['Run preview to see values, when they became known and why some are missing. Late values are for review only.','运行预览后查看结果、确定时间和留空原因。预测截止后才知道的值仅供复盘。'],
  chooseRegion:['Select a specific region first.','请先选择具体区域。'], examplePlace:['the chosen area','所选区域'],
};
const $=id=>document.getElementById(id);
const combat=e=>e==='damage'||e==='kills';
const text=(tag,str,cls='')=>{
  const el=document.createElement(tag);
  el.textContent=str;el.className=cls;return el;
};
const labelKey=key=>({count:'eventCount',damage:'enemyHit',kills:'enemyKill'}[key]||key);
const zoneLabel=(obj,t)=>obj.box?obj.box_name||t('box'):placeName(obj.place)||t('all');
const eventLabel=(obj,t)=>[t(labelKey(obj.event)),obj.weapon&&t(obj.weapon),obj.side!=='any'&&obj.side,
  (obj.box||obj.place)&&combat(obj.event)&&t(obj.location||'actor'),zoneLabel(obj,t)].filter(Boolean).join(' · ');
export function coachSummary(f,t) {
  const range=f.period?t(f.period==='round'?'fullRound':'fullMatch'):f.from_s+'–'+f.to_s+' s';
  const on=f.on&&eventLabel(f.on,t);
  const result=t(labelKey(f.measure));
  if(f.kind==='trigger')return on+' → '+(f.offset>0?'+':'')+f.offset+' s';
  if(f.kind==='region')return [range,t(f.side||'any'),zoneLabel(f,t),result].join(' · ');
  if(f.kind==='interval')return [range,on,result].join(' · ');
  if(f.kind==='distance')return on+' → '+result;
  return [on+' → '+eventLabel(f.then,t),t(f.match||'any'),f.window+' s',result].join(' · ');
}

export function exampleField(kind,place) {
  const zone=place?{place}:{};
  const range={from_s:0,to_s:30};
  const config={
    interval:{id:'fire_30s',...range,on:{event:'grenades',weapon:'fire',...zone},measure:'count'},
    trigger:{id:'ct_before_hit',on:{event:'damage',location:'victim',...zone},offset:-2,side:'CT',...zone},
    link:{id:'hit_to_kill_5s',on:{event:'damage'},then:{event:'kills'},match:'same_victim',window:5,measure:'occurred'},
    distance:{id:'first_death_support',on:{event:'kills'},measure:'nearest_ally'},
    region:{id:'ct_first_entry',...range,side:'CT',place:place||'',measure:'entry_s'}
  };
  return {kind,...config[kind]};
}
export function coachGuide(doc,place,t,add) {
  const room=64-doc.fields.length;
  const grid=$('coachGuide');
  grid.replaceChildren();
  const examples=coachKinds.map(kind=>exampleField(kind,place));
  for(const f of examples) {
    const section=text('section',''),button=text('button',t('coachAddOne'));
    button.id='try-'+f.kind;button.disabled=!room;
    button.onclick=()=>add([f]);
    const question=t(f.kind+'Q').replace('{place}',placeName(place)||t(f.kind==='region'?'examplePlace':'all'));
    section.append(text('h2',t(f.kind)),text('p',question),text('p',t(f.kind+'How')),text('code',f.id),button);
    grid.append(section);
  }
  $('coachAdd').disabled=room<5||!place;
  $('coachAdd').title=!place?t('chooseRegion'):room<5?t('fullList'):'';
  $('coachAdd').onclick=()=>add(examples);
}

export function coachEditor(f,doc,values,boxes,t,update,showFirst,mapButton,autoZones) {
  const root=$('coachSettings');
  root.replaceChildren();
  root.hidden=!coachKinds.includes(f.kind);
  if(root.hidden)return;
  let grid;
  function group(key) {
    if(key)root.append(text('h3',t(key)));
    grid=text('div','','grid');
    root.append(grid);
  }
  function control(title,id,tag='select',wide=false) {
    const wrap=text('label','',wide?'wide':'');
    const el=document.createElement(tag);
    el.id='coach-'+id;
    wrap.append(text('span',t(title)),el);
    grid.append(wrap);
    return el;
  }
  function menu(obj,key,values,title=key,id=key,after=null,wide=false) {
    const el=control(title,id,'select',wide);
    for(const v of values)el.add(new Option(t(labelKey(v||'any')),v));
    el.value=obj[key]??values[0];
    el.onchange=()=>{obj[key]=el.value;if(after)after(el.value);update(true);};
  }
  function num(obj,key,title=key,id=key,low=0,high=300,step='any') {
    const el=control(title,id,'input');
    el.type='number';el.step=step;el.min=low;el.max=high;el.value=obj[key]??'';
    el.oninput=()=>{obj[key]=el.value===''?null:Number(el.value);update(false);};
    return el;
  }
  function zone(obj,prefix,title,required=false) {
    const group=control('district',prefix+'-group');
    const input=control(title,prefix+'-place');
    locationMenu({map:doc.map,obj,group,input,values,t,required,box:true,boxes,doc,
      select:(value,viewOnly)=>{
      if(viewOnly)return update(true,true);
      autoZones.delete(obj);
      if(value.startsWith('#copy-')) {
        const source=doc.fields[Number(value.slice(6))];
        if(!source?.box)return update(true);
        delete obj.place;obj.box=source.box.slice();obj.box_name=source.box_name||source.id;
      } else if(value==='#box') {
        delete obj.box_name;
        delete obj.place;obj.box=[-1000,1000,-1000,1000,-1000,1000];
      } else {
        delete obj.box;delete obj.box_name;
        if(value||required)obj.place=value;
        else delete obj.place;
      }
      update(true);
    }});
    if(!group.parentElement.hidden)grid.append(text('p',t('scopeHint'),'placeScope'));
    if(required)grid.append(mapButton(obj,'coach-'+prefix+'-map',t(title)));
    if(obj.box) {
      const parent=grid;
      if(autoZones.has(obj)){
        const details=text('details','','spotNumbers');
        grid=text('div','');
        details.append(text('summary',t('spotAdvanced')),grid);
        parent.append(details);
      }
      for(const [i,key] of ['X min','X max','Y min','Y max','Z min','Z max'].entries()){
        const input=num(obj.box,i,key,prefix+'-axis'+i,-65536,65536);
        if(i>=4)input.addEventListener('input',()=>{
          autoZones.delete(obj);
          $('coach-'+prefix+'-map').querySelector('.spotFloor')?.remove();
        });
      }
      grid=parent;
    }
  }
  function event(key) {
    const obj=f[key],isCombat=combat(obj.event);
    group(f.kind==='interval'?null:key);
    const options=f.kind==='distance'?['kills','damage']:['damage','kills','grenades','plant','defuse'];
    menu(obj,'event',options,'sourceEvent',key+'-event',value=>{
      if(!combat(value))delete obj.location;
      if(value==='plant'||value==='defuse')delete obj.side;
      if(value!=='grenades')delete obj.weapon;
      if(f.measure==='damage_sum' && value!=='damage')f.measure='count';
      if(['same_pair','same_victim'].includes(f.match)&&!combat(value))f.match='any';
    });
    if(isCombat||obj.event==='grenades'||obj.side)menu(obj,'side',['any','CT','T'],isCombat?'attackerSide':'actorSide',key+'-side');
    if(obj.event==='grenades')menu(obj,'weapon',['','fire','molotov','incgrenade','smokegrenade','hegrenade','flashbang','decoy'],'eventType',key+'-weapon');
    const outer=grid;
    const location=text('details','','optionalZone'),active=Boolean(obj.place||obj.box);
    location.id='coach-'+key+'-zone';
    location.open=active;
    location.append(text('summary',t('optionalPlace')+' · '+(active?zoneLabel(obj,t):t('allLocations'))));
    grid=text('div','','grid');
    location.append(grid);
    const target=obj.event==='grenades'?'throwPlace':isCombat?obj.location||'actor':'eventZone';
    outer.append(mapButton(obj,'coach-'+key+'-map',t(target)),location);
    if(active&&isCombat)menu(obj,'location',['actor','victim'],'location',key+'-location',null,true);
    zone(obj,key,obj.event==='grenades'?'throwPlace':'eventZone');
    if(active){
      const clear=text('button',t('clearZone'),'wide');
      clear.onclick=()=>{
        autoZones.delete(obj);
        delete obj.box;delete obj.box_name;delete obj.place;delete obj.location;
        update(true);
      };
      grid.append(clear);
    }
    grid=outer;
  }
  if(f.kind==='region'||f.kind==='interval') {
    group();
    const period=control('period','period','select',true);
    for(const [key,name] of [['custom','customSeconds'],['round','perRound'],['match','perMatch']])
      period.add(new Option(t(name),key));
    period.value=f.period||'custom';
    period.onchange=()=>{
      if(period.value==='custom'){
        delete f.period;
        Object.assign(f,savedTimes.get(f)||{from_s:0,to_s:30});
      }else{
        if(!f.period)savedTimes.set(f,{from_s:f.from_s,to_s:f.to_s});
        delete f.from_s;delete f.to_s;
        f.period=period.value;
      }
      update(true);
    };
    if(f.period)grid.append(text('p',t(f.period+'PeriodHint'),'wide periodHint'));
    else {
      const step=f.kind==='region'?0.25:'any';
      num(f,'from_s','from_s','from_s',0,300,step);
      num(f,'to_s','to_s','to_s',0,300,step);
    }
  }
  if(f.kind==='trigger')root.append(text('p',t('triggerPurpose'),'triggerPurpose'));
  if(f.on){
    const source=f.on.event;
    const task=source==='damage'?'enemy_hurt':source==='kills'?'death':
      source==='grenades'?(f.on.weapon==='fire'?'fire_throw':'throw'):source;
    const button=text('button',t('firstAcrossMap'),'firstLink');
    button.id='viewFirst';
    button.onclick=()=>showFirst(task,'player',true);
    root.append(button);
    event('on');
  }
  switch(f.kind) {
    case 'interval':
      menu(f,'measure',['count','players','first_s',...(f.on.event==='damage'?['damage_sum']:[])]);
      break;
    case 'trigger':
      num(f,'offset','offset','offset',-300);
      root.append(text('h3',t('targetPlayers')));
      break;
    case 'link': {
      event('then');
      group();
      const matches=['any','same_actor','same_side','opposite_side'];
      if(combat(f.on.event)&&combat(f.then.event))matches.push('same_victim','same_pair');
      menu(f,'match',matches,'match','match',null,true);
      num(f,'window','windowS','window',0.1,60);
      menu(f,'measure',['occurred','delay_s']);
      break;
    }
    case 'distance':
      menu(f,'measure',['nearest_ally','duel'],'measure','measure',null,true);
      break;
    case 'region':
      menu(f,'side',['any','CT','T']);
      menu(f,'measure',['entry_s','first_seen_s','exit_s','person_s','returns','players']);
      zone(f,'region','area',true);
      break;
  }
}

const savedTimes=new WeakMap();
export function review(f,output,t) {
  const panel=$('review');
  const active=Boolean(f&&coachKinds.includes(f.kind));
  panel.hidden=!active;
  $('plot').hidden=active;
  if(!active)return;
  $('reviewTitle').textContent=f.id;
  $('reviewNote').textContent=t(f.kind+'Note');
  const grid=$('reviewGrid');
  grid.replaceChildren();
  if(!output)return;
  if(f.period==='match'){
    const row=output.tables.summary?.find(row=>row.field===f.id);
    if(!row)return;
    const value=row.value==null?'—':String(+row.value.toFixed(4));
    grid.append(...['period','resultValue','observed','why'].map(k=>text('b',t(k))));
    grid.append(text('span',t('fullMatch')),text('strong',value,'known'),
      text('span',row.available_tick==null?'—':t('ending')),text('span',t(row.status)));
    if(row.round!=null)grid.append(text('span',t('roundExample')+' '+row.round+' · '+value+' s','eventContext'));
    return;
  }
  grid.append(...['roundExample','resultValue','observed','why'].map(k=>text('b',t(k))));
  const rows=output.tables;
  const timing=new Map(rows.timing.filter(row=>row.field===f.id).map(row=>[row.round,row]));
  for(const [i,row] of rows.features.entries()){
    const time=timing.get(row.round);
    if(!time)continue;
    const value=row[f.id]??rows.later[i][f.id];
    const fmt=n=>n==null?'—':String(+n.toFixed(3));
    grid.append(text('span',row.round),text('span',fmt(value)),text('span',fmt(time.available_s)+(time.available_s===null?'':' s')),
      text('span',t(time.status),time.status==='later'?'future':time.status==='ok'?'known':''));
    const events=output.review_events?.[f.id]?.[row.round]||[];
    for(const [j,hit] of events.entries()){
      const event=(j?f.then:f.on).event;
      const where=combat(event)?t('impact')+' · '+(placeName(hit.place)||'—')+' → '+(placeName(hit.victim_place)||'—'):placeName(hit.place)||'—';
      grid.append(text('span',t(j?'then':'firstMatch')+' · '+fmt(hit.time_s)+' s · '+where,'eventContext'));
    }
  }
}
