// The subject is always the player described by the event, including the victim.
export const firstLabels={
  firsts:['First events','事件触发快照'],
  firstTitle:['First events by round','每回合的首次事件'],
  firstIntro:['Choose an event to see who, when and where. Times start at freeze end.','选择事件，直接查看队员、发生秒数和位置。秒数从冻结结束算起。'],
  firstEvent:['Event','查看事件'],firstScope:['Show the first event','统计范围'],
  perPlayer:['Per player each round','每回合每名队员首次'],perRound:['Once per round','每回合全场首次'],
  hurt:['First HP lost · any source','首次受到伤害（所有来源）'],
  enemy_hurt:['First HP lost to an enemy','首次受到敌方伤害'],
  dealt:['First HP damage dealt to an enemy','首次对敌人造成伤害'],
  death:['First death to an enemy','首次被敌人击杀'],kill:['First enemy kill','首次击杀敌人'],
  throw:['First grenade thrown','首次投掷道具'],fire_throw:['First fire grenade thrown','首次投掷燃烧类道具'],
  firstPlant:['First successful plant','首次成功下包'],firstDefuse:['First successful defuse','首次成功拆包'],
  lostHP:['Only positive HP damage counts. Includes friendly fire, self and world damage.','只计生命值伤害大于 0 的事件，包含队伤、自伤和环境伤害。'],
  combatHP:['Only positive HP damage between opponents counts.','只计敌我之间大于 0 的生命值伤害。'],
  combatKill:['Enemy kills only.','仅统计敌我击杀。'],
  releasePoint:['Location is the thrower’s position at release.','记录投掷者出手的位置。'],
  bombPoint:['One row per successful action, at the player’s position on completion.','每回合成功下包或拆包各最多一次，记录动作成功时队员的位置。'],
  noFirst:['No event means no row. A dash means missing data.','没有发生的事件会跳过，缺失数据用横线表示。'],
  firstsHelp:['First recorded event per group. Ties use demo order. Player and time filters apply afterwards. These details can include events after the feature cutoff.',
    '同一 tick 按录像记录顺序取第一条。先找首次，再按队员和时间筛选。明细可能包含特征截止后的事件。'],
  firstColumns:['Customize export columns','自定义导出列'],firstFilters:['Filter results','筛选结果'],
  firstPrivacy:['Exports can include names. Switch to IDs for anonymous sharing.','导出可能含队员昵称。匿名分享前请将昵称改为 ID。'],
  showFirst:['See first events · no fields needed','直接看首次事件明细，无需新增字段'],
  showHurt:['First damage taken','查看首次受伤'],showKill:['Opening kill','查看首杀'],
  showThrow:['First throw','查看首次投掷'],showPlant:['First plant','查看首次下包'],showFire:['First fire throw','查看首次投火'],
  firstAcrossMap:['View first events across the map','查看全图首次事件明细'],
  enemy:['Enemy','敌方'],ally:['Teammate','队友'],self:['Self','自己']
};

export const eventLabel = key=>key==='plant'?'firstPlant':key==='defuse'?'firstDefuse':key;
export function firstColumn(key,event,lang) {
  const hurt=['hurt','enemy_hurt'].includes(event),victim=hurt||event==='death';
  const tr=(en,zh)=>lang==='zh-CN'?zh:en;
  const person=hurt?tr('Hurt player','受伤队员'):event==='death'?tr('Victim','阵亡队员'):
    event==='kill'?tr('Killer','击杀者'):event==='dealt'?tr('Attacker','攻击者'):
    event==='plant'?tr('Planter','下包队员'):event==='defuse'?tr('Defuser','拆包队员'):tr('Thrower','投掷者');
  const other=victim?tr('Attacker','攻击者'):tr('Victim','受害者');
  const who=key.startsWith('other_')?other:person;
  const k=key.replace(/^(other|player)_/,'');
  if(k==='name')return who;
  if(k==='side')return who+tr(' side','阵营');
  if(k==='id')return who+' ID';
  if(k==='place')return key==='place'&&hurt?tr('Hit location','受伤位置'):who+tr(' location','位置');
  if(['x','y','z'].includes(k))return who+' '+k.toUpperCase();
  if(key==='event')return tr('Event','事件');
  if(key==='time_s')return tr('Time (s)','发生秒数');
  return null;
}

export function firstControls(doc,variants,t,change){
  const panel=document.createElement('section');
  panel.className='panel firstControls';
  function choose(id,title,values,current,select){
    const label=document.createElement('label'),input=document.createElement('select');
    input.id=id;
    label.append(t(title),input);
    for(const [key,caption] of values)input.add(new Option(t(caption),key));
    input.value=current;
    input.onchange=()=>select(input.value);
    panel.append(label);
  }
  const f=doc.filters,event=f.event;
  choose('firstEvent','firstEvent',Object.keys(variants).map(k=>[k,eventLabel(k)]),event,k=>change(k,f.scope||'player'));
  if(event!=='plant'&&event!=='defuse'){
    choose('firstScope','firstScope',[['player','perPlayer'],['round','perRound']],f.scope||'player',scope=>change(event,scope));
  } else panel.classList.add('bombFirst');
  const hint=document.createElement('p');
  const topic=event==='hurt'?'lostHP':['enemy_hurt','dealt'].includes(event)?'combatHP':
    ['death','kill'].includes(event)?'combatKill':['plant','defuse'].includes(event)?'bombPoint':'releasePoint';
  hint.textContent=t(topic)+' '+t('noFirst')+' '+t('firstPrivacy');
  panel.append(hint);
  return panel;
}
