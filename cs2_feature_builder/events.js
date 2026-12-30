// The server supplies valid columns and default choices for each dataset.
import {choiceMenu} from './choices.js';
import {placeLabels} from './rounds.js';
import {locationMenu,resetScope} from './locations.js';
import {firstLabels,firstColumn,firstControls} from './firsts.js';
const $ = id => document.getElementById(id);
export const labels = {
  ...firstLabels,
  rounds:['Round features','逐回合特征'], grenades:['Grenades','道具投掷'], kills:['Kills','击杀'], damage:['Damage','伤害'],
  previewVersion:['v1.3 preview 5','v1.3 本地预览 5'],
  clearRange:['Clear seconds','清空秒数'],autoStart:['Round start','自动取开局'],autoEnd:['Round end','自动取结束'],
  emptyTimes:['Leave both seconds blank for the full selected round, or all rounds when none is selected.','起止秒数都留空时，按所选回合查整小局。回合选「不限」则查整场比赛。'],
  periodRoundNote:['Full round · change Round to choose another.','整小局 · 可在「回合」下拉框切换局号。'],
  periodMatchNote:['Full match · all rounds.','整场比赛 · 包括全部回合。'],
  pointNote:['A snapshot uses one instant. Choose Movement or Region visits for full periods.','装备快照只看某一刻。要查整小局或整场轨迹，请用「移动轨迹」或「区域进出」。'],
  timeRange:['Time range · seconds','时间范围（秒）'],allTime:['All times','全部时段'],
  rosterHint:['Names come from the demo. Select ID columns instead to export anonymous data.','昵称取自录像，缺失时显示匿名编号。匿名导出请取消昵称列，改选 ID。'],
  movement:['Movement','移动轨迹'], visits:['Region visits','区域进出'], bomb:['Bomb','雷包事件'], loadouts:['Loadouts','装备快照'], purchases:['Item records','购买明细'],
  movementHelp:['Living players sampled from freeze end. Speed is horizontal displacement per second between adjacent samples. Gaps stay blank.','从冻结结束开始采样存活选手。速度为相邻样本的水平位移除以时间，采样中断时留空。'],
  visitsHelp:['One observed stay per row. Filter by first observation. Samples are 0.25 s apart. A signal gap or death leaves the exit and duration blank.','每行一段连续停留，按首次观测时间筛选。每 0.25 秒采样，死亡或丢失观测时离开时间和时长留空。'],
  bombHelp:['Only recorded actions through round end. A/B is inferred from the player’s site label. Coordinates refer to the player.','仅显示截至回合结束已记录的事件。A/B 按选手所在包点标签推断，坐标取自选手。'],
  loadoutsHelp:['One row per observed player. Team value requires five players. Equipment difference is own team minus opponent.','每行一名观测到的选手。满五人时汇总本方装备价值，装备差为本方减对方。'],
  purchasesHelp:['Item records may include pickups. Verified cost requires one item, an exact cash decrease and no sale flag. This is not net spending.','物品记录可能包含拾取。仅当同一时刻只有一件物品、现金扣减与标价相符且未标记售出，才计入核实额。核实额不能代表净支出。'],
  step_s:['Sample every (s)','采样间隔（秒）'],action:['Bomb action','雷包动作'],item:['Item','物品名称'],payment_status:['Cash check','扣款核验'],
  pickup:['Pickup','捡包'],drop:['Drop','掉包'],plant_start:['Begin plant','开始下包'],plant_abort:['Abort plant','取消下包'],plant:['Plant','下包成功'],
  defuse_start:['Begin defuse','开始拆包'],defuse_abort:['Abort defuse','取消拆包'],defuse:['Defuse','拆包成功'],explode:['Explode','爆炸'],
  matched:['Price matched','扣款与标价一致'],no_debit:['No debit','未扣款'],shared_tick:['Multiple items','同刻多件'],other:['Amount differs','金额不符'],unknown:['Unknown','未知'],
  label_change:['Label changed','区域标签变化'],left_box:['Left box','离开三维框'],signal_lost:['Observation ended','观测中断'],round_end:['Round ended','回合结束'],
  negativeTime:['0 = freeze end. Full periods also include recorded buy time (negative seconds).','0 表示冻结结束。完整时段也包含已记录的冻结期（负秒数）。'],
  fromBox:['Use a box drawn in Round features','使用逐回合特征中画好的框'],
  visitTime:['Time filters apply to entry. Specify an exact game label or use XYZ bounds to separate floors.','按进入时间筛选。可输入精确的区域标签，或用三维框区分上下层。'],
  snapTime:['Seconds from freeze end, 0–300. Rounds already over are omitted.','冻结结束后 0–300 秒。跳过该时刻已结束的回合。'],
  grenadesHelp:['Time and position refer to the thrower at release. Demos without throw events use projectile spawns. Later effect positions stay blank when unknown.','时间和位置取自出手时的选手。缺少投掷事件时按道具首次飞出的时点还原。生效位置来自后续事件，无法确认时留空。'],
  killsHelp:['One row per death. Filters describe the attacker. Distance is between the players at the event, in world units.','每行一次死亡事件。按击杀者筛选，距离为事件发生时双方的三维距离，单位为游戏世界坐标。'],
  damageHelp:['One row per hurt event. Damage is the raw game value and may exceed remaining HP. Filters describe the attacker.','每行一次受伤事件。按攻击者筛选，游戏记录的原始伤害可能超过剩余血量。'],
  rowCount:['rows','条记录'], selected:['selected','已选'], filter:['Event filters','事件筛选'], output:['Export columns','导出字段'],
  allFields:['Select all','全选'], clear:['Clear','清空'], recommended:['Default','默认'], fire:['Fire only','只看燃烧类'],
  from_s:['From (s)','起始秒数'],to_s:['To (s)','截止秒数'],zero:['Seconds after freeze end · inclusive','冻结结束后秒数，含起止时刻'],
  eventTime:['Explore demo data','提取录像明细'],eventIntro:['Choose a table, set filters and select columns to export.','选择分析表，按时间、选手和地点筛选，勾选要导出的列。'],
  fresh:['new reads','份新解析'],emptyResult:['No matching records. Try wider filters.','无符合条件的记录，可放宽筛选条件。'],
  eventWeapon:['Weapon','武器'],eventType:['Grenade type','道具类型'],allFire:['Molotov + incendiary','燃烧瓶 + 燃烧弹'],
  molotov:['Molotov','燃烧瓶'],incgrenade:['Incendiary','燃烧弹'],hegrenade:['HE grenade','高爆手雷'],flashbang:['Flashbang','闪光弹'],smokegrenade:['Smoke','烟雾弹'],decoy:['Decoy','诱饵弹'],
  eventPlace:['Place label','位置标签'], playerName:['Player','队员昵称']
};
const columnNames = {
  player_name:['Player name','队员昵称'],victim_name:['Victim name','受害者昵称'],assister_name:['Assister name','助攻者昵称'],
  throw_source:['Throw source','投掷依据'],
  step_s:labels.step_s, delta_xy:['XY displacement','水平位移'],speed_xy:['XY speed','水平速度'],carries_bomb:['Carries C4','携带雷包'],health:['Health','生命值'],
  visit_no:['Visit number','第几次停留'],exit_s:['Exit (s)','离开秒数'],exit_reason:['End reason','结束原因'],action:labels.action,site_id:['Site ID','包点编号'],site:['Inferred site','推断包点'],has_kit:['Defuse kit','拆弹器'],
  alive:['Alive','存活'],balance:['Cash','现金'],equip_value:['Equipment value','装备价值'],team_equip:['Team equipment','本方装备总值'],equip_diff:['Equipment gap','双方装备差'],
  armor:['Armor','护甲值'],helmet:['Helmet','头盔'],inventory:['Inventory','持有物品'],smokes:['Smokes','烟雾弹数'],flashes:['Flashes','闪光弹数'],he:['HE grenades','高爆手雷数'],fire:['Fire grenades','燃烧类数量'],decoys:['Decoys','诱饵弹数'],
  item:labels.item,cost:['Listed price','标价'],was_sold:['Sold flag','标记售出'],cash_drop:['Cash before − after','扣款（前减后）'],payment_status:labels.payment_status,verified_cost:['Verified cost','核实额'],
  demo:['Demo ID','录像 ID'],map:['Map','地图'],round:['Round','回合'],event_id:['Event ID','事件 ID'],time_s:['Time (s)','相对秒数'],tick:['Tick','事件 tick'],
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
  columnNames['exit_'+axis] = ['Exit '+a,'离开 '+a];
  columnNames['effect_'+axis] = ['Effect '+a,'生效 '+a];
  columnNames['victim_'+axis] = ['Victim '+a,'受害者 '+a];
}
export function nameOf(key, kind, lang, event) {
  if(kind==='firsts'){
    const name=firstColumn(key,event,lang);
    if(name)return name;
  }
  if(['kills','damage'].includes(kind)&&['player_name','place','side'].includes(key)) {
    const captions={player_name:['Attacker','攻击者'],place:['Attacker location','攻击者位置'],side:['Attacker side','攻击者阵营']};
    return captions[key][lang==='en'?0:1];
  }
  const pair = kind === 'visits' && key==='time_s' ? ['Entry (s)','进入秒数'] :
    kind === 'grenades' && key==='weapon' ? labels.eventType :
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
export function eventsEditor(doc, spec, lang, t, dirty, choices, boxes, showFirst, mapButton, autoZones) {
  const kind=doc.dataset, f=doc.filters, root=$('eventEditor');
  const first=kind==='firsts';
  const title=key=>nameOf(key,kind,lang,f.event);
  root.classList.toggle('firstEvents',first);
  const panel=el('section','','panel'), columns=el('section','','panel');
  if(first) {
    const variant=spec.variants[f.event];
    const filter=el('details','','panel'), output=el('details','','panel');
    filter.open=Object.keys(f).some(key=>!['event','scope'].includes(key));
    filter.append(el('summary',t('firstFilters')),panel);
    output.append(el('summary',t('firstColumns')),columns);
    root.replaceChildren(firstControls(doc,spec.variants,t,showFirst),filter,output);
    spec=variant;
  } else root.replaceChildren(panel,columns);
  const head=el('div','','row heading'), inputs=el('div','','eventInputs');
  head.append(el('h2',t('filter')));
  if(!first)panel.append(head);
  panel.append(inputs);
  const quick={damage:['showHurt','hurt'],kills:['showKill','kill'],grenades:['showThrow','throw'],bomb:['showPlant','plant']}[kind];
  if(quick) {
    const button=action(t(quick[0]),()=>showFirst(kind==='grenades'&&f.weapon==='fire'?'fire_throw':quick[1],kind==='kills'?'round':'player',true));
    button.id='firstShortcut';
    head.append(button);
  }
  const frozen=['bomb','purchases'].includes(kind);
  const menu=keys=>[['',t('any')],...keys.map(k=>[k,t(k)])];
  function control(key,label,options) {
    const wrap=el('label'), input=el(options || !key.endsWith('_s')?'select':'input');
    input.id='filter-'+key;
    if(options) {
      for(const [value,caption] of options) input.add(new Option(caption,value));
    } else if(key.endsWith('_s')) {
      input.type='number'; input.min=frozen?'-3600':'0'; input.step='any';input.max=key==='at_s'?'300':'3600';
      input.placeholder=key==='from_s'?t('autoStart'):key==='to_s'?t('autoEnd'):'0';
    }
    input.value=f[key] ?? (key==='step_s'?1:key==='at_s'?0:'');
    if(options || input.type==='number') input.oninput=()=>{
      if(input.value==='') delete f[key];
      else f[key]=input.type==='number'||key==='step_s'?Number(input.value):input.value;
      dirty();
    };
    if(options && f[key] === 'any') input.value='';
    wrap.append(el('span',label),input); inputs.append(wrap);
    return input;
  }
  const types=['fire','molotov','incgrenade','smokegrenade','flashbang','hegrenade','decoy'];
  const grenades=kind==='grenades';
  if(kind==='movement') control('step_s',t('step_s'),[.25,.5,1,2,5].map(s=>[s,s+' s']));
  if(kind==='loadouts') control('at_s',t('at'));
  if(!first && spec.fields.includes('weapon')) {
    const weapon=control('weapon',t(grenades?'eventType':'eventWeapon'),grenades?
      [['',t('any')],...types.map(k=>[k,t(k==='fire'?'allFire':k)])]:null);
    if(grenades) {
      const updateShortcut=()=>head.querySelector('#firstShortcut').textContent=t(f.weapon==='fire'?'showFire':'showThrow');
      weapon.addEventListener('input',updateShortcut);
      head.append(action(t('fire'),()=>{weapon.value='fire';weapon.oninput();updateShortcut();}));
      updateShortcut();
    }
  }
  if(kind==='bomb') control('action',t('action'),menu(['pickup','drop','plant_start','plant_abort','plant','defuse_start','defuse_abort','defuse','explode']));
  if(kind==='purchases') {
    control('item',t('item'));
    control('payment_status',t('payment_status'),menu(['matched','no_debit','shared_tick','other','unknown']));
  }
  const combat=['damage','kills'].includes(kind);
  if(!first||!['plant','defuse'].includes(f.event)||f.side){
    control('side',combat||first?title('side'):t('side'),[['',t('any')],['CT','CT'],['T','T']]);
  }
  const round=control('round',title('round'));
  const player=control('player_id',combat||first?title('player_name'):t('playerName'),[['',t('any')]]);
  if(f.player_id){
    player.add(new Option(f.player_id,f.player_id));
    player.value=f.player_id;
  }
  const useBox=box=>{
    resetScope(f);
    autoZones.delete(f);
    delete f.place;
    delete f.box_name;
    if(box)f.box=box.slice();
    else delete f.box;
    dirty();eventsEditor(doc,spec,lang,t,dirty,choices,boxes,showFirst,mapButton,autoZones);
  };
  if(kind==='visits') {
    const mode=control('region',t('area'),[['label',t('tag')],['box',t('box')]]);
    mode.value=f.box?'box':'label';
    mode.oninput=()=>useBox(mode.value==='box'?[-1000,1000,-1000,1000,-500,-300]:null);
    if(boxes.length) {
      const choose=control('reuse',t('fromBox'),[['','—'],...boxes.map((field,i)=>[i,field.box_name?field.box_name+' · '+field.id:field.id])]);
      choose.oninput=()=>{if(choose.value!=='') useBox(boxes[Number(choose.value)].box);};
    }
  }
  if(!first){
    const launch=el('div','','spotLaunch');
    const target=grenades?'throwPlace':combat?'actor':kind==='visits'?'area':'eventPlace';
    launch.append(mapButton(f,'event-pickSpot',t(target)));
    if(f.box){
      const clear=action(t('spotClear'),()=>useBox(null));
      clear.id='event-clearSpot';launch.append(clear);
    }
    launch.append(el('p',t(grenades?'spotThrow':kind==='visits'?'spotVisit':'spotWithin')));
    inputs.append(launch);
  }
  if(f.box) {
    let fields=inputs;
    if(autoZones.has(f)){
      const details=el('details','','spotNumbers');
      fields=el('div');
      details.append(el('summary',t('spotAdvanced')),fields);
      inputs.append(details);
    }
    for(const [i,title] of ['X min','X max','Y min','Y max','Z min','Z max'].entries()){
      const label=el('label'), n=el('input');
      n.type='number'; n.step='any'; n.id='filter-axis'+i; n.value=f.box[i];
      n.oninput=()=>{
        f.box[i]=n.value===''?null:Number(n.value);
        if(i>=4){
          autoZones.delete(f);
          $('event-pickSpot').querySelector('.spotFloor')?.remove();
        }
        dirty();
      };
      label.append(el('span',title),n); fields.append(label);
    }
  } else if(!first) {
    control('group',t('district'));
    control('place',combat?title('place'):t('eventPlace'));
    const hint=el('p',t('scopeHint'),'placeScope');
    hint.id='eventScope';
    inputs.append(hint);
  }
  if(kind!=='loadouts') {
    const range=el('div','','timeRange');
    const presets=el('div','','row');
    const from=control('from_s',t('from_s')),to=control('to_s',t('to_s'));
    const scopes=el('div','','row');
    const note=el('span','','periodHint');
    note.id='range-note';
    for(const key of ['round','match']){
      const b=action(t(key==='round'?'fullRound':'fullMatch'),()=>{
        if(key==='match')delete f.round;
        else f.round=f.round||Math.min(...(choices.round?.length?choices.round:[1]));
        delete f.from_s;delete f.to_s;
        from.value=to.value='';
        updateSuggestions(choices,doc,t,dirty);
        dirty();
      });
      b.className='periodBtn';b.id='range-'+key;
      scopes.append(b);
    }
    scopes.append(note);
    range.append(el('b',t('timeRange')),scopes,from.parentNode,to.parentNode,presets,el('p',t('emptyTimes'),'wide'));
    for(const input of [from,to])input.addEventListener('input',()=>syncRange(f,t));
    inputs.append(range);
    for(const [a,b] of [[0,15],[0,30],[30,60],['','']]){
      const button=action(b===''?t('clearRange'):a+'–'+b+' s',()=>{
        from.value=a; to.value=b;
        from.oninput(); to.oninput();
        syncRange(f,t);
      });
      button.id='range-'+(b===''?'all':a+'-'+b);
      presets.append(button);
    }
  }
  panel.append(el('p',t(frozen?'negativeTime':kind==='loadouts'?'snapTime':kind==='visits'?'visitTime':'zero')));
  if(kind==='loadouts')panel.append(el('p',t('pointNote')));
  const toolbar=el('div','','row heading'),count=el('span','','push');
  toolbar.append(el('h2',t('output')),count);
  const checks=el('div','','checks');
  const picker=el('select');
  picker.id='toggleColumn';
  picker.setAttribute('aria-label',t('toggleColumn'));
  picker.onchange=()=>{
    if(picker.value)$('col-'+picker.value).click();
    picker.value='';
  };
  function sync() {
    picker.replaceChildren(new Option(t('toggleColumn'),''),...spec.fields.map(key=>
      new Option((doc.columns.includes(key)?'✓ ':'＋ ')+title(key)+' · '+key,key)));
    count.textContent=doc.columns.length+' / '+spec.fields.length;
    for(const c of checks.querySelectorAll('input')) c.checked=doc.columns.includes(c.value);
  }
  function replace(keys) {doc.columns=keys.slice(); sync(); dirty();}
  toolbar.append(picker,action(t('recommended'),()=>replace(spec.template.columns)),action(t('allFields'),()=>replace(spec.fields)),action(t('clear'),()=>replace([])));
  for(const key of spec.fields) {
    const label=el('label'), c=el('input'), line=el('span',title(key));
    c.type='checkbox';c.value=key;c.id='col-'+key;
    c.onchange=()=>replace(c.checked?[...doc.columns,key]:doc.columns.filter(k=>k!==key));
    line.append(el('code',key));label.append(c,line);checks.append(label);
  }
  columns.append(toolbar,checks,el('p',t('rosterHint')));
  sync(); updateSuggestions(choices,doc,t,dirty);
}
function syncRange(f,t){
  const note=$('range-note');
  if(!note)return;
  const full=f.from_s==null&&f.to_s==null;
  $('range-match').setAttribute('aria-pressed',full&&!f.round);
  $('range-round').setAttribute('aria-pressed',full&&!!f.round);
  note.textContent=full?(f.round?'R'+f.round+' · '+t('periodRoundNote'):t('periodMatchNote')):t('customSeconds');
}
export function updateSuggestions(choices,doc,t,dirty) {
  syncRange(doc.filters,t);
  const player=$('filter-player_id');
  if(player && choices.player_id){
    const selected=player.value, names=choices.names || {};
    const ids=[...new Set([...choices.player_id,...(selected?[selected]:[])])];
    const counts=new Map();
    for(const id of ids) counts.set(names[id],(counts.get(names[id])||0)+1);
    const label=id=>names[id] || id;
    const options=ids.sort((a,b)=>label(a).localeCompare(label(b))).map(id=>{
      const name=label(id);
      const option=new Option(name!==id && counts.get(name)>1?name+' · '+id:name,id);
      option.title=id;
      return option;
    });
    player.replaceChildren(player.options[0],...options);
    player.value=selected;
  }
  for(const key of ['round','weapon','item','place']) {
    const input=$('filter-'+key);
    if(!input || (key==='weapon' && doc.dataset==='grenades')) continue;
    if(key==='place'){
      const group=$('filter-group');
      const values=placeLabels(doc.map,{},choices.place||[]);
      const render=()=>{
        locationMenu({map:doc.map,obj:doc.filters,group,input,values,t,select:(tag,viewOnly)=>{
          if(!viewOnly) {
            if(tag)doc.filters.place=tag;
            else delete doc.filters.place;
            dirty();
          }
          render();
        }});
        $('eventScope').hidden=group.parentElement.hidden;
      };
      render();
      continue;
    }
    const values=choices[key]||[];
    const options=key==='round'?{numeric:true,hint:'roundHint'}:{};
    choiceMenu(input,key==='round'?[...values].sort((a,b)=>a-b):values,doc.filters[key],t,value=>{
      if(value==='') delete doc.filters[key];
      else doc.filters[key]=value;
      if(key==='round')syncRange(doc.filters,t);
      dirty();
    },options);
  }
}
