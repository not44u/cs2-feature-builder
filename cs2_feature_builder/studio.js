// Guided review and reproducible, cutoff-bounded exports share the builder transport.
import {placeLabels,placeName} from './rounds.js';
import {describeField,formulaMeaning} from './formulas.js';
import {timingHeader,timingStatus,cutoffText,resultText} from './availability.js';

const $=id=>document.getElementById(id);
const tr=(en,zh)=>document.documentElement.lang==='zh-CN'?zh:en;
const node=(tag,cls='',text='')=>{
  const n=document.createElement(tag);
  n.className=cls;
  n.textContent=text;
  return n;
};
const row=(...children)=>{
  const n=node('div','row');
  n.append(...children);
  return n;
};
function button(id,label,click,cls=''){
  const n=node('button',cls,label);
  n.id=id;
  n.onclick=click;
  return n;
}
const loc=p=>placeName(p)?.replace(/ \([^()]*\)$/,'')||tr('Unknown','地点未知');
const num=v=>v==null?'—':String(+Number(v).toFixed(4));
const tableNames=()=>({
  features:tr('Round features','逐回合特征'),players:tr('Player rounds','逐队员汇总'),
  positions:tr('Position series','坐标时间序列'),events:tr('Events','事件明细'),
  transitions:tr('Place changes','地点变化'),grid:tr('3D cells','空间网格'),
  labels:tr('Outcome labels','胜负标签'),timing:tr('When & why','何时知道 / 为何留空'),
  dictionary:tr('Field dictionary','字段字典')
});
const groupNames=()=>({
  timeline:tr('Player timeline','行动时间线'),moves:tr('Rotations','移动路线'),
  utility:tr('Grenades','道具投掷'),combat:tr('Combat','交火记录'),bomb:tr('Bomb','雷包行动'),
  presence:tr('Positioning','区域站位'),gear:tr('Economy','装备对比'),
  trade:tr('Trades','首杀补枪'),link:tr('Event sequence','事件关联'),rule:tr('Combine conditions','组合条件')
});
const eventNames=()=>({
  all:tr('All events','全部事件'),grenades:tr('Throws','投掷道具'),contact:tr('First enemy damage','每局首次敌我伤害'),
  opener:tr('First enemy kill','每局首杀'),damage:tr('All damage','全部伤害'),kills:tr('All kills','全部击杀'),bomb:tr('Bomb actions','雷包行动')
});
const filters=()=>({side:'any',place:'',weapon:'',event:'all',from_s:0,to_s:300});
const base=(map,workspace)=>({version:1,map,workspace,cutoff:20,step:1,cell:128,normalize:false,
  include:['features'],fields:[],filters:filters()});
const scope=place=>place?{place}:{};
const snapshot=(id,at,side,place,opts={})=>({id,kind:'snapshot',at,side,...scope(place),...opts});
const checkText=(b)=>b?tr('Yes','是'):tr('No','否');
const downloadCSV=(headers,lines)=>{
  const quote=x=>{
    let v=String(x??'');
    if(typeof x==='string' && /^[=+@\-＝＋－＠]/.test(v.trimStart()))v="'"+v;
    return '"'+v.replaceAll('"','""')+'"';
  };
  return new Blob(['\ufeff',[headers,...lines].map(r=>r.map(quote).join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'});
};

export function createStudio({t,download,post,dirty,run,changeWorkspace,error,lock,getPreset,getCoach,editDoc,showMap}){
  const root=$('studio'), out=$('studioOutput');
  let map,mode,q,model,last,view={},tab='features',fmt='parquet',page=0;
  const drafts=new Map(), questions=new Map(),seen=new Map();
  const tags=()=>placeLabels(map,{},seen.get(map)||[]);
  const sideList=()=>({any:tr('Both sides','双方'),CT:'CT',T:'T'});
  const places=()=>Object.fromEntries([['',tr('Anywhere','全部区域')],...tags().map(k=>[k,placeName(k)])]);
  const weapons=()=>Object.fromEntries(['','fire','incgrenade','molotov','smokegrenade','flashbang','hegrenade','decoy'].map(k=>[k,k==='fire'?t('allFire'):k?t(k):tr('Any utility','所有道具')]));
  function defaults(key){
    const [a='',b='']=tags();
    const condition=(place,i)=>({side:'CT',place,op:i?'==':'>=',value:i?1:2});
    return {key,at:key==='gear'?0:20,side:'any',place:key==='presence'?a:'',
      event:key==='combat'?'contact':key==='utility'?'grenades':key==='bomb'?'bomb':'all',
      weapon:key==='utility'?'fire':'',from_s:key==='utility'?5:0,to_s:key==='utility'?20:['combat','bomb'].includes(key)?300:30,
      period:'custom',round:'1',window:5,on:'damage',then:'kills',match:'same_actor',join:'and',rules:[condition(a,0),condition(b,1)]};
  }
  function buildQuestion(){
    const d=base(map,'review');
    d.cutoff=300;
    const at=q.at, key=q.key;
    if(['utility','combat','bomb','timeline','moves'].includes(key)){
      d.include=key==='timeline'?['events','transitions']:key==='moves'?['transitions']:['events'];
      for(const k of Object.keys(d.filters))d.filters[k]=q[k];
      if(q.period!=='custom'){
        d.filters.from_s=0;d.filters.to_s=null;
      }else if(q.from_s==null||q.to_s==null){
        throw new Error(tr('Enter both seconds or select a full period.','请填写起止秒数，或直接选择整小局、整场比赛。'));
      }
    }else if(key==='presence'||key==='gear'){
      const metric=key==='gear'?{agg:'sum',metric:'current_equip_value'}:{};
      const sides=q.side==='any'?['CT','T']:[q.side];
      const noun=key==='gear'?'gear':'alive';
      d.fields=sides.map(s=>snapshot(s.toLowerCase()+'_'+noun,at,s,q.place,metric));
      if(sides.length===2)d.fields.push({kind:'formula',id:noun+'_diff',expr:'ct_'+noun+' - t_'+noun});
    }else if(key==='trade'){
      d.fields=[{id:'traded',kind:'trade',window:q.window}];
    }else if(key==='link'){
      d.fields=['occurred','delay_s'].map(measure=>({id:measure,kind:'link',on:{event:q.on,side:q.side,...scope(q.place)},
        then:{event:q.then},match:q.match,window:q.window,measure}));
    }else{
      d.fields=q.rules.map((r,i)=>snapshot('players_'+(i+1),at,r.side,r.place));
      d.fields.push({id:'matches',kind:'formula',expr:q.rules.map((r,i)=>
        'players_'+(i+1)+' '+r.op+' '+r.value).join(' '+q.join+' ')});
    }
    return d;
  }
  function query(){
    if(mode==='review'&&q.key==='rule'&&q.rules.some(rule=>!Number.isInteger(rule.value)||rule.value<0||rule.value>10)){
      throw new Error(tr('Use an integer from 0 to 10 for the player count.','人数请填 0 至 10 的整数。'));
    }
    last=mode==='review'?buildQuestion():structuredClone(model);
    if(mode==='dataset'&&last.include.includes('features')&&!last.fields.length){
      throw new Error(tr('No round fields. Add a quick feature or deselect Round features.','当前没有逐回合字段。请添加快捷特征，或取消勾选「逐回合特征」。'));
    }
    if(!last.include.includes('features'))last.fields=[];
    if(mode==='dataset' && last.include.some(k=>['transitions','events'].includes(k)) && last.filters.from_s>last.cutoff){
      throw new Error(tr('Detail interval starts after the cutoff.','明细开始时间晚于预测截止时间，请调整。'));
    }
    return last;
  }
  function resetView(){view={anon:view.anon};page=0;tab='features';}
  function changed(rebuild=false){
    resetView();
    dirty();
    if(rebuild)render(mode,map);
  }
  function menu(id,label,opts,current,change){
    const s=node('select');
    s.id=id;
    s.setAttribute('aria-label',label);
    if(current!=null&&!Object.hasOwn(opts,current))opts={...opts,[current]:current};
    for(const [value,title] of Object.entries(opts))s.append(new Option(title,value));
    s.value=current;
    s.onchange=()=>change(s.value);
    return s;
  }
  function select(obj,k,opts,id='ask-'+k,refresh=false){
    return menu(id,t(k),opts,obj[k],v=>{obj[k]=v;changed(refresh);});
  }
  function input(obj,k,id='ask-'+k,max=300,step='any'){
    const n=node('input');
    n.type='number';n.min=0;n.max=max;n.step=step;n.value=obj[k]??'';n.id=id;
    n.setAttribute('aria-label',t(k));
    n.oninput=()=>{obj[k]=n.value===''?null:Number(n.value);changed();};
    return n;
  }
  function caption(name,ctrl){
    const l=node('label','stCaption');
    l.append(node('span','',name),ctrl);
    return l;
  }
  function checkbox(id,on,title,subtitle,change){
    const l=node('label','stCheck');
    const c=node('input');c.type='checkbox';c.checked=on;c.id=id;
    c.onchange=()=>change(c.checked);
    const text=node('div');text.append(node('strong','',title),node('p','',subtitle));
    l.append(c,text);
    return l;
  }
  function interval(f){
    const parts=[];
    if(f===q){
      parts.push(menu('ask-period',t('period'),{custom:t('customSeconds'),round:t('fullRound'),match:t('fullMatch')},q.period,v=>{
        q.period=v;changed(true);
      }));
      if(q.period==='round'){
        const choices=Object.fromEntries((q.rounds||['1']).map(n=>[n,tr('Round '+n,'第 '+n+' 局')]));
        parts.push(menu('ask-round',t('mapRound'),choices,q.round,n=>{q.round=n;changed();}));
      }
      if(q.period!=='custom')return parts;
    }
    return [...parts,tr('From','第'),input(f,'from_s'),tr('s to','秒至'),input(f,'to_s'),tr('s','秒')];
  }
  function linked(){
    const ev={kills:tr('Enemy kill','击杀敌人'),damage:tr('Enemy damage','对敌造成伤害'),grenades:tr('Throw','投掷道具'),plant:tr('Plant','下包'),defuse:tr('Defuse','拆包')};
    const relations={any:tr('anyone','任意队员'),same_actor:tr('the same player','同一队员'),same_side:tr('the same side','同一阵营'),opposite_side:tr('the other side','对方阵营')};
    if([q.on,q.then].every(k=>['damage','kills'].includes(k))){
      relations.same_victim=tr('same target','相同受害者');relations.same_pair=tr('same pair','同一攻防组合');
    }
    if(!Object.hasOwn(relations,q.match))q.match='same_actor';
    return [select(q,'side',sideList()),tr('first','首次'),select(q,'on',ev,'ask-on',true),tr('at','位于'),select(q,'place',places()),
      tr('then within','之后'),input(q,'window','ask-window',60),'s',tr('did','内是否发生'),select(q,'match',relations),select(q,'then',ev,'ask-then',true),'?'];
  }
  function convert(){
    const cfg=buildQuestion();
    cfg.workspace='dataset';
    if(cfg.filters.to_s===null)cfg.filters.to_s=300;
    cfg.cutoff=['trade','link'].includes(q.key)?20:cfg.fields.length?q.at:
      q.to_s===300?Math.max(20,q.from_s):q.to_s;
    if(!cfg.fields.length)cfg.fields=getPreset(map).fields;
    resetView();
    drafts.set(map,cfg);
    changeWorkspace('dataset');
  }
  function coachPanel(){
    const panel=node('section','panel stAsk');
    const nav=node('div','row stNav');
    for(const [key,name] of Object.entries(groupNames())){
      const b=button('ask-'+key,name,()=>{q=defaults(key);questions.set(map+'|'+key,q);changed(true);run();});
      b.setAttribute('aria-pressed',key===q.key);nav.append(b);
    }
    const line=node('div','row stPhrase');
    let note=tr('Times start at freeze end. Location is the actor’s last reported game area.','以冻结结束为 0 秒，地点取行动者的游戏区域标签。');
    if(['timeline','moves','utility','combat','bomb'].includes(q.key)){
      line.append(...interval(q),tr('show','查看'),select(q,'side',sideList()));
      if(q.key==='combat')line.append(select(q,'event',Object.fromEntries(Object.entries(eventNames()).filter(([k])=>['contact','opener','damage','kills'].includes(k)))));
      if(q.key==='utility')line.append(tr('throwing','投出的'),select(q,'weapon',weapons()));
      if(q.key==='bomb')line.append(tr('bomb actions','雷包行动'));
      if(q.key==='moves'||q.key==='timeline'){
        line.append(q.key==='moves'?tr('arrivals in','移动到'):tr('actions and arrivals in','行动与到达记录，地点'));
        note=tr('Place changes require adjacent 0.25 s samples. A game label can lag. Gaps are never joined.','只连接相隔 0.25 秒的连续采样。区域标签可能滞后，缺帧或阵亡后不会拼接路线。');
      }else line.append(q.key==='utility'?tr('released from','出手位置'):tr('at','行动者位置'));
      line.append(select(q,'place',places()));
      if(q.key==='combat')note+=tr(' First contact and opening kill are selected per round before filtering.',' 首次伤害和首杀先按整局确定，再做筛选。');
      note+=' '+tr('Full round uses the chosen round. Full match covers all live rounds, from freeze end to each actual end.','整小局只看选中的一局，整场比赛覆盖所有正式小局。按每局冻结结束到实际结束统计。');
    }else if(q.key==='presence'||q.key==='gear'){
      line.append(tr('At','冻结结束后'),input(q,'at'),'s',select(q,'side',sideList()),tr('in','在'),select(q,'place',places()),
        q.key==='gear'?tr('total equipment of living players','存活队员的装备总值是多少？'):tr('how many are alive?','有多少人存活？'));
      note=tr('A blank is unknown. A zero is observed. Any difference is CT minus T.','未观测到的数据留空，确认无人时记 0。差值按 CT 减 T 计算。');
    }else if(q.key==='trade'){
      line.append(tr('Was the opening kill traded within','首杀后'),input(q,'window','ask-window',60),'s',tr('?','内，首位阵亡队员的队友是否击杀了首杀者？'));
      note=tr('Only rounds with a known opener and a resolved result enter the rate.','补枪率只统计有首杀且能判定补枪结果的回合。');
    }else if(q.key==='link'){
      line.append(...linked());
      note=tr('Anchor on the first matching event and look from the next tick through the end of the window.','先找当局第一次符合条件的事件，从下一 Tick 起查找关联事件，含窗口终点。');
    }else{
      line.append(tr('At','冻结结束后'),input(q,'at'),'s',select(q,'join',{and:tr('Match all','满足全部条件'),or:tr('Match any','满足任一条件')}));
      const rules=node('div','stRules');
      q.rules.forEach((r,i)=>{
        const prefix='condition-'+i+'-';
        rules.append(row(select(r,'side',sideList(),prefix+'side'),tr('in','在'),select(r,'place',places(),prefix+'place'),
          tr('alive','存活人数'),select(r,'op',{'>=':'≥','==':'=','<=':'≤','!=':'≠','>':'>','<':'<'},prefix+'op'),input(r,'value',prefix+'value',10,1),
          ...(q.rules.length>1?[button(prefix+'delete',t('del'),()=>{q.rules.splice(i,1);changed(true);})]:[])));
      });
      if(q.rules.length<6)rules.append(button('condition-add',tr('+ Add condition','＋ 添加条件'),()=>{q.rules.push({side:'T',place:'',op:'>=',value:1});changed(true);}));
      line.append(rules);
      note=tr('One to six conditions. Missing inputs leave the rule unknown.','可组合 1 至 6 个条件。任一输入缺失时，整条规则留空。');
    }
    const foot=row(node('p','',note),button('ask-run',tr('Run analysis','开始分析'),run,'primary push'));
    panel.append(nav,line,foot);
    root.append(panel);
  }
  function quickFeatures(){
    const at=model.cutoff;
    const point=(id,side,agg,metric)=>snapshot(id,at,side,'',{agg,metric});
    const both=(name,agg,metric)=>['CT','T'].map(s=>point(s.toLowerCase()+'_'+name,s,agg,metric));
    const interval=(id,event,measure,side)=>({id,kind:'interval',on:{event,side},from_s:0,to_s:at,measure});
    const presets={
      economy:[tr('Gear difference','装备差'),[...both('gear','sum','current_equip_value'),{id:'gear_diff',kind:'formula',expr:'ct_gear - t_gear'}]],
      health:[tr('HP median and spread','血量中位数与标准差'),[...both('hp_median','median','health'),...both('hp_std','std','health')]],
      spread:[tr('Position centers and spread','站位中心与分散度'),['X','Y','Z'].flatMap(axis=>['mean','std'].flatMap(agg=>both(axis.toLowerCase()+'_'+agg,agg,axis)))],
      damage:[tr('Damage and CT share','对敌伤害与 CT 占比'),[interval('ct_damage','damage','damage_sum','CT'),interval('t_damage','damage','damage_sum','T'),
        {kind:'formula',id:'ct_damage_share',expr:'ct_damage / (ct_damage + t_damage)'}]],
      utility:[tr('Throws per second','每秒投掷次数'),[interval('releases','grenades','count','any'),{id:'throws_per_s',kind:'formula',expr:'releases / '+at}]]
    };
    const group=node('div','row stQuick');
    group.append(node('span','',tr('Add at current cutoff','按当前截止时间添加')));
    for(const [key,[name,fields]] of Object.entries(presets)){
      const add=button('ml-add-'+key,'＋ '+name,()=>{
        const ids=new Set(model.fields.map(f=>f.id));
        const renamed=new Map();
        for(const f of fields){
          const orig=f.id;
          for(let i=2;ids.has(f.id);i++)f.id=orig+'_'+i;
          if(f.expr)f.expr=f.expr.replace(/[A-Za-z][A-Za-z_0-9]*/g,x=>renamed.get(x)||x);
          ids.add(f.id);renamed.set(orig,f.id);
        }
        model.fields.push(...fields);changed(true);
        root.querySelector('.stDetails').open=true;
      });
      add.disabled=at===null||at<0||at>300||model.fields.length+fields.length>64||(['damage','utility'].includes(key)&&at<.015625);
      group.append(add);
    }
    return group;
  }
  function dataPanel(){
    const panel=node('section','panel stData');
    const tableText={
      features:tr('One row per eligible round','每个有效回合一行'),
      players:tr('Damage, kills, throws and movement','伤害、击杀、投掷与移动距离'),
      positions:tr('Living players · XYZ, HP and speed','存活队员的 XYZ、血量、速度'),
      events:tr('Throws, damage, kills and bomb','道具、伤害、击杀和雷包'),
      transitions:tr('Before and after a place change','连续采样的起止区域与坐标'),
      grid:tr('Occupied XYZ cells per sample','每个采样时刻有人的三维格子')
    };
    const groups=node('div','stGroups');
    for(const [key,desc] of Object.entries(tableText)){
      groups.append(checkbox('include-'+key,model.include.includes(key),tableNames()[key],desc,on=>{
        if(on)model.include.push(key);else model.include=model.include.filter(x=>x!==key);
        changed(true);
      }));
    }
    const controls=row(caption(tr('Prediction cutoff · s','预测截止时间 · 秒'),input(model,'cutoff','ml-cutoff')));
    const has=k=>model.include.includes(k);
    if(has('positions')||has('grid')){
      controls.append(caption(tr('Sampling interval','坐标采样间隔'),menu('ml-step','Sampling',Object.fromEntries([.25,.5,1,2,5].map(x=>[x,x+' s'])),model.step,v=>{model.step=+v;changed();})));
    }
    if(has('grid')){
      controls.append(caption(tr('Cell width · units','空间格边长 · 游戏单位'),menu('ml-cell','Cell',Object.fromEntries([64,128,256,512].map(x=>[x,x])),model.cell,v=>{model.cell=+v;changed();})));
    }
    if(model.include.some(k=>!['features','grid'].includes(k))){
      controls.append(checkbox('ml-normalize',model.normalize,tr('Add numeric columns','附加数值编码'),tr('Side flag and XYZ ÷ 1024 where available','CT 标记及适用的坐标 ÷ 1024，保留原列'),b=>{model.normalize=b;changed();}));
    }
    const importFile=node('input');importFile.type='file';importFile.accept='.json';importFile.hidden=true;importFile.id='ml-file';
    importFile.onchange=async()=>{
      try{
        const file=importFile.files[0];if(!file)return;
        if(file.size>131072)throw new Error(t('bad'));
        const doc=JSON.parse(await file.text());
        if(doc?.workspace!=='dataset')throw new Error(tr('Choose a dataset template.json. Use Classic Tag for single-table templates.','请选择数据集的 template.json，单表模板请用经典 Tag 导入。'));
        await editDoc(doc);
      }catch(e){error(e);}
    };
    const share=async()=>{
      try{
        const doc=query();
        await post('/validate',{template:doc});
        download(new Blob([JSON.stringify(doc,null,2)],{type:'application/json'}),'template.json');
      }catch(e){error(e);}
    };
    const tools=row(node('h2','',tr('Choose output tables','选择数据表')),button('ml-import',tr('Import template','导入模板'),()=>importFile.click(),'push'),
      importFile,button('ml-save',tr('Save template','保存模板'),share));
    const how=node('p','',cutoffText(model.cutoff,true));
    controls.querySelector('#ml-cutoff').addEventListener('input',()=>{how.textContent=cutoffText(model.cutoff,true);});
    panel.append(tools,groups,controls,how);
    if(getPreset(map).excludedMatch){
      panel.append(node('p','stWarning',tr('Match totals stay in Classic Tag → Period totals. They are excluded from training.','整场比赛的统计保留在「经典 Tag → 时段汇总」，不会加入训练表。')));
    }
    if(has('features')){
      const details=node('details','stDetails');
      const actions=row(button('ml-current',tr('Use Classic Tag fields','使用经典 Tag 当前字段'),()=>{model.fields=getPreset(map).fields;changed(true);}));
      if(getCoach(map))actions.append(button('ml-coach',tr('Use coach preset','使用教练模板'),()=>{model.fields=getCoach(map).fields;changed(true);}));
      actions.append(button('ml-edit',tr('Edit fields & formulas','编辑字段和公式'),async()=>{
        try{await editDoc({map,version:1,cutoff:model.cutoff,fields:structuredClone(model.fields)});}
        catch(e){error(e);}
      }));
      details.append(node('summary','',tr('Round rules and quick features','逐回合规则与快捷特征')+' · '+model.fields.length),actions,quickFeatures(),
        node('p','',tr('Rule times stay fixed when the cutoff changes. Values observed too late stay empty.','调整截止时间不会移动已有规则的采样时点。超时值留空。')));
      for(const [i,f] of model.fields.entries()){
        details.append(row(node('code','',f.id),node('span','',f.kind==='formula'?formulaMeaning(model,i,t):describeField(f,t))));
      }
      panel.append(details);
      controls.querySelector('#ml-cutoff').addEventListener('input',()=>details.querySelector('.stQuick').replaceWith(quickFeatures()));
    }
    if(has('events')||has('transitions')){
      const f=model.filters;
      const detail=row(node('strong','',tr('Detail filters','明细筛选')));
      if(has('events')){
        detail.append(menu('ml-event',t('eventType'),eventNames(),f.event,v=>{f.event=v;f.weapon='';changed(true);}));
        if(f.event==='grenades')detail.append(select(f,'weapon',weapons(),'ml-weapon'));
      }
      detail.append(...interval(f),select(f,'side',sideList(),'ml-side'),select(f,'place',places(),'ml-place'));
      panel.append(detail,node('p','',tr('These filters apply to events and arrivals only. All tables stop at the cutoff.','上面的条件仅筛选事件和地点变化，所有数据表均受预测截止时间限制。')));
    }
    panel.append(row(node('p','',tr('Pseudonymous IDs · outcome labels separate · only rounds still live at the cutoff. Timing is for audit only.','匿名队员编号 · 胜负单独存表 · 只保留截止时仍在进行的回合。时点审核表仅供核查。')),
      button('ml-preview',tr('Preview dataset','预览数据集'),run,'primary push')));
    root.append(panel);
  }
  function render(next,target){
    if(mode!==next||map!==target)resetView();
    mode=next;map=target;
    root.replaceChildren();
    const coach=mode==='review';
    document.querySelector('h1').textContent=coach?tr('What happened in each round?','这一局发生了什么？'):tr('Build a training dataset','构建机器学习数据集');
    document.querySelector('.hero .muted').textContent=coach?tr('Choose a question and adjust the highlighted options.','选择一个问题，点选条件即可查看记录。'):tr('Select the unit of observation, then set the latest usable time.','选择数据粒度，设定模型最晚能使用的信息时点。');
    if(coach){
      const kind=q?.key||'timeline',id=map+'|'+kind;
      if(!questions.has(id)){
        const fresh=defaults(kind);
        if(q)for(const name of ['at','window','side','weapon','event','from_s','to_s','on','then','match'])fresh[name]=q[name];
        questions.set(id,fresh);
      }
      q=questions.get(id);
      coachPanel();
    }else{
      if(!drafts.has(map)){
        const preset=getPreset(map);
        const next=model?structuredClone(model):{...base(map,mode),cutoff:preset.cutoff};
        next.map=map;
        next.fields=preset.fields;
        next.filters.place='';
        drafts.set(map,next);
      }
      model=drafts.get(map);
      if(!model.fields.length)model.fields=getPreset(map).fields;
      dataPanel();
    }
  }

  function grid(head,lines,human=false,notes=[]){
    const wrap=node('div','stScroll');
    const table=node('table',human?'stHuman':'stMachine');
    const tr=table.createTHead().insertRow(),body=table.createTBody();
    for(const [i,h] of head.entries()){
      const th=node('th','',h);
      th.title=notes[i]||h;tr.append(th);
    }
    for(const line of lines){
      const lineNode=body.insertRow();
      for(const v of line){
        const cell=lineNode.insertCell();
        cell.textContent=v==null?'—':typeof v==='number'?num(v):v;
        if(v==null)cell.className='null';
        if(v==='CT'||v==='T')cell.className=v.toLowerCase();
      }
    }
    wrap.append(table);
    return wrap;
  }
  function summary(pairs){
    const strip=node('div','stStats');
    for(const [name,val] of pairs){
      const item=node('div');
      item.append(node('span','muted',name),node('b','',val));
      strip.append(item);
    }
    return strip;
  }
  function datasetOutput(results){
    const counts={};
    for(const k of Object.keys(results[0].counts))counts[k]=results.reduce((n,r)=>n+r.counts[k],0);
    const sum=fn=>results.reduce((n,r)=>n+fn(r),0);
    out.append(summary([[tr('Demos','录像数'),results.length],[tr('Eligible rounds','有效回合'),sum(r=>r.eligible)],
      [tr('Ended by cutoff','截止前已结束'),sum(r=>r.excluded.ended)],[tr('Unconfirmed end','结局未确认'),sum(r=>r.excluded.incomplete)],
      [tr('Later values withheld','超时留空的特征值'),sum(r=>r.blocked)]]));
    const panel=node('div','panel'),tabs=node('div','row heading stTabs');
    const names=tableNames();
    const keys=[...Object.keys(counts),'dictionary'];
    if(!keys.includes(tab))tab=keys[0];
    for(const key of keys){
      const b=button('table-'+key,names[key]+(key==='dictionary'?'':' · '+counts[key]),()=>{tab=key;output(results,false);});
      b.setAttribute('aria-pressed',key===tab);tabs.append(b);
    }
    panel.append(tabs);
    const schema=results[0].schema;
    if(tab==='dictionary'){
      panel.append(grid([tr('Table','表'),tr('Column','字段'),tr('Meaning','含义'),tr('Type','类型'),tr('Unit','单位'),tr('Role','角色'),tr('Known at','何时知道')],
        schema.map(k=>[names[k.table],k.column,tr(k.en,k.zh),k.type,k.unit,k.role,k.availability]),true));
    }else{
      const columns=schema.filter(s=>s.table===tab);
      const rows=results.flatMap((r,i)=>r.tables[tab].map(p=>({...p,demo:'D'+String(i+1).padStart(3,'0')}))).slice(0,100);
      if(['timing','labels'].includes(tab))panel.append(node('p','stWarning',tr('Do not train on these columns.','这些列不得作为模型输入。')));
      if(tab==='timing'){
        panel.append(node('p','stWarning',resultText('timing',last.cutoff)));
        panel.append(grid(columns.map(k=>timingHeader(k.column)),rows.map(p=>columns.map(k=>k.column==='status'?timingStatus(p.status,t):p[k.column])),true,columns.map(k=>k.column)));
      }else panel.append(grid(columns.map(k=>k.column),rows.map(p=>columns.map(k=>p[k.column])),false,columns.map(k=>tr(k.en,k.zh)+' · '+k.unit)));
      if(!rows.length)panel.append(node('p','stWarning',t('emptyResult')));
    }
    const format=menu('ml-format','Format',{parquet:'Parquet',csv:'CSV',xlsx:'Excel'},fmt,v=>{fmt=v;});
    const save=button('ml-export',tr('Export dataset ZIP','导出数据集 ZIP'),async()=>{
      const doc=structuredClone(last);
      const format=fmt;
      lock(true);
      save.textContent=tr('Packaging…','正在打包…');
      try{
        const blob=await post('/package',{template:doc,format,ids:results.map(r=>r.id)},true);
        download(blob,'CS2-dataset-'+format+'.zip');
      }catch(e){error(e);}
      finally{lock(false);save.textContent=tr('Export dataset ZIP','导出数据集 ZIP');}
    },'primary');
    const bottom=row(node('p','',tr('First 100 rows shown. ZIP includes all matching rows, dictionary, schema, metadata, template and Python example.','预览最多 100 行。ZIP 含全部匹配记录、字段字典、结构、元数据、模板及 Python 读取示例。')),format,save);
    bottom.classList.add('stBottom');
    panel.append(bottom);out.append(panel);
  }
  function reviewOutput(results,files){
    const key=q.key;
    const rounds=Boolean(results[0].tables.features);
    if(!rounds){
      q.rounds=[...new Set(results.flatMap((r,i)=>!view.demo||+view.demo===i+1?Object.keys(r.winners):[]))].sort((a,b)=>a-b);
      if(q.period==='round'){
        if(!q.rounds.includes(q.round))q.round=q.rounds[0]||'1';
        view.round=q.round;
        const pick=$('ask-round');
        pick.replaceChildren(...q.rounds.map(n=>new Option(tr('Round '+n,'第 '+n+' 局'),n)));
        pick.value=q.round;
      }
    }
    const labels=groupNames(),csv=[],head=[];
    const winner=p=>p.win==null?'—':p.win?'CT':'T';
    const actor=(p,id='player_id')=>p[id]?(view.anon?p[id]:results[p.i].names?.[p[id]]||p[id]):tr('Unknown','未知');
    const rows=results.flatMap((r,i)=>Object.values(r.tables).flat().map(p=>({...p,i,win:r.winners[p.round]})))
        .sort((a,b)=>a.i-b.i||a.round-b.round||a.time_s-b.time_s);
    const selected=p=>(!view.demo||p.i===Number(view.demo)-1)&&(!view.round||p.round===Number(view.round))&&
      (!view.winner||winner(p)===view.winner)&&(!view.player||view.player===p.i+'/'+p.player_id);
    const change=(k,v)=>{view[k]=v;page=0;output(results,false,files);};
    const actions=node('div','row heading');
    actions.append(node('h2','',labels[key]));
    if(results.length>1){
      const options={'':tr('All demos','全部录像')};
      for(const [i,r] of results.entries())options[i+1]='D'+(i+1)+' · '+(r.tables[Object.keys(r.tables)[0]][0]?.map||'');
      actions.append(menu('review-demo',tr('Demo','录像'),options,view.demo||'',v=>{view.player='';view.round='';change('demo',v);}));
    }
    const roundOpts={'':tr('All rounds','全部回合')},players={'':tr('All players','全部队员')};
    results.forEach((r,i)=>{
      if(!view.demo||+view.demo===i+1)for(const n of Object.keys(r.winners))roundOpts[n]=tr('Round ','第 ')+n+tr('',' 局');
    });
    actions.append(menu('review-round',tr('Round','回合'),roundOpts,view.round||'',v=>{
      if(!rounds&&q.period!=='custom'){
        q.period=v?'round':'match';
        if(v)q.round=v;
        render(mode,map);
      }
      change('round',v);
    }));
    if(!rounds){
      for(const p of rows)if(p.player_id&&(!view.demo||+view.demo===p.i+1))players[p.i+'/'+p.player_id]=(results.length>1?'D'+(p.i+1)+' · ':'')+actor(p);
      const seenNames=new Set();
      for(const [id,name] of Object.entries(players)){
        if(seenNames.has(name))players[id]+=' · '+id.slice(-4);
        seenNames.add(name);
      }
      actions.append(menu('review-player',tr('Actor','行动者'),players,view.player||'',v=>change('player',v)));
    }
    actions.append(menu('review-winner',tr('Winner','胜方'),{'':tr('Both outcomes','全部赛果'),CT:tr('CT wins','CT 获胜'),T:tr('T wins','T 获胜')},view.winner||'',v=>change('winner',v)));
    if(key==='rule')actions.append(menu('review-matches',tr('Matches','条件'),{'':tr('All results','全部结果'),yes:tr('Matches','仅符合条件')},view.match||'',v=>change('match',v)));
    const matched=rows.filter(selected).filter(p=>!view.match||p.matches===1);
    if(results.length>1)head.push(tr('Demo','录像'));
    head.push(tr('Round','回合'));
    let descriptors=[];
    if(rounds){
      const money=key==='gear';
      descriptors=last.fields.map((f,i)=>{
        if(f.id==='matches')return tr('Matches','符合条件');
        if(f.id==='traded')return tr('Traded','成功补枪');
        if(f.id==='occurred')return tr('Follow-up','发生后续事件');
        if(f.id==='delay_s')return tr('Delay (s)','间隔（秒）');
        if(f.kind==='formula')return money?tr('Gear gap · CT − T ($)','装备差 · CT − T（美元）'):tr('Players · CT − T','人数差 · CT − T');
        return (key==='rule'?String(i+1)+' · ':'')+(f.side==='any'?tr('Both','双方'):f.side)+(f.place?' · '+loc(f.place):'')+(money?tr(' · gear ($)',' · 装备（美元）'):tr(' · alive',' · 存活人数'));
      });
      head.push(...descriptors,tr('Winner','胜方'));
    }else head.push(tr('Time','时间'),tr('Side','阵营'),tr('Player','队员'),tr('Observed action','行动记录'),tr('Winner','胜方'));
    function narrative(p){
      if(!p.event)return tr('Moved from '+loc(p.from_place)+' to '+loc(p.place),'从 '+loc(p.from_place)+' 移动到 '+loc(p.place));
      const where=loc(p.place),weapon=p.weapon==='fire'?t('allFire'):p.weapon?t(p.weapon):'—';
      if(p.event==='grenades')return tr('Threw '+weapon+' from '+where,'从 '+where+' 投出'+weapon);
      if(p.event==='bomb')return where+' · '+t(p.action);
      const target=actor(p,'victim_id')+' ('+loc(p.victim_place)+')';
      if(p.event==='kills')return tr('From '+where+' killed '+target,'在 '+where+' 击杀 '+target)+' · '+weapon;
      return tr('From '+where+' hit '+target,'在 '+where+' 命中 '+target)+' · '+num(p.dmg_health)+' HP · '+weapon;
    }
    for(const p of matched){
      const cells=results.length>1?['D'+(p.i+1),p.round]:[p.round];
      if(rounds){
        for(const f of last.fields){
          const v=p[f.id],status=p[f.id+'_status'];
          const missing=({ended:tr('Round ended','已提前结束'),no_opening:tr('No opener','无首杀'),no_event:tr('No trigger','未触发'),no_followup:tr('No follow-up','无后续事件')})[status]||'—';
          cells.push(v==null?missing:['traded','matches','occurred'].includes(f.id)?checkText(v):v);
        }
      }else cells.push(num(p.time_s)+' s',p.side,actor(p),narrative(p));
      cells.push(winner(p));
      csv.push(cells);
    }
    const metric=key==='trade'?'traded':key==='rule'?'matches':key==='link'?'occurred':null;
    const eligible=metric?matched.filter(p=>p[metric]!=null):rounds?matched.filter(p=>p[last.fields.at(-1).id]!=null):matched;
    const positives=metric?eligible.filter(p=>p[metric]===1):eligible;
    const byRound=new Map(positives.map(p=>[p.i+'/'+p.round,p.win]));
    const wins=[...byRound.values()].filter(x=>x!=null);
    const pct=(n,d)=>d?num(Math.round(1000*n/d)/10)+'%  ·  '+n+'/'+d:'—';
    const groups=rounds?[[tr('Rounds shown','展示回合'),matched.length],[tr('Resolved','有效回合'),eligible.length]]:
      [[tr('Actions','行动记录'),matched.length],[tr('Players','行动队员'),new Set(matched.filter(p=>p.player_id).map(p=>p.i+'/'+p.player_id)).size]];
    if(metric)groups.push([key==='trade'?tr('Trade rate','补枪率'):tr('Match rate','符合比例'),pct(positives.length,eligible.length)]);
    else if(!rounds)groups.push([tr('Rounds with actions','涉及回合'),byRound.size]);
    else {
      const k=last.fields.at(-1).id;
      const xs=eligible.map(p=>p[k]).filter(v=>v!=null);
      groups.push([tr('Mean · ','平均 · ')+descriptors.at(-1),xs.length?num(Math.round(100*xs.reduce((n,x)=>n+x,0)/xs.length)/100):'—']);
    }
    groups.push([metric?tr('CT wins when true','条件成立时 CT 胜率'):tr('CT wins in these rounds','所涉回合 CT 胜率'),pct(wins.filter(Boolean).length,wins.length)]);
    out.append(summary(groups));
    const panel=node('div','panel');
    const compare=node('div','stCompare');
    if(!view.winner&&!view.match){
      for(const [name,outcome] of [['CT',1],['T',0]]){
        const n=eligible.filter(p=>p.win===outcome).length;
        const amount=positives.filter(p=>p.win===outcome).length;
        const total=metric?n:eligible.filter(p=>p.win!=null).length;
        let label=pct(amount,total),width=total?amount*100/total:0;
        if(!metric&&rounds){
          const column=last.fields.at(-1).id;
          const values=eligible.filter(p=>p.win===outcome).map(p=>p[column]).filter(v=>v!=null);
          const mean=values.reduce((n,v)=>n+v,0)/values.length;
          const max=eligible.reduce((n,p)=>Math.max(n,Math.abs(p[column]||0)),1);
          label=values.length?num(+mean.toFixed(2))+'  (n='+values.length+')':'—';
          width=values.length?Math.abs(mean)*100/max:0;
        }
        const bar=node('div','stBar'),fill=node('div',name==='CT'?'ctFill':'tFill');
        fill.style.width=width+'%';bar.append(fill);
        compare.append(row(node('span','',name+tr(' wins',' 胜')),bar,node('b','',label)));
      }
      compare.prepend(node('p','',metric?tr('Condition rate by winning side','按胜方比较条件成立比例'):rounds?tr('Mean · ','平均 · ')+descriptors.at(-1):tr('Share of records by round winner','按胜方比较记录占比')));
    }
    const spatial={utility:'grenades',moves:'routes',presence:'heat',timeline:'playback',
      combat:q.event==='opener'?'opening':q.event==='contact'?'contact':null,trade:q.window===5?'opening':null}[key];
    if(spatial)actions.append(button('review-map',tr('View on 2D map','查看 2D 地图'),()=>{
      const chosen=view.player?.split('/');
      const demo=results[chosen?Number(chosen[0]):Number(view.demo||1)-1];
      showMap({layer:spatial,id:demo.id,anon:view.anon,filters:{
        round:view.round||'',side:q.side==='any'?'':q.side,player:chosen?.[1]||'',place:q.place,weapon:q.weapon,
        from:key==='presence'?q.at:!rounds&&q.period!=='custom'?'':q.from_s,
        to:key==='presence'?q.at:key==='trade'||(!rounds&&q.period!=='custom')?'':q.to_s
      }});
    },'stConvert'));
    actions.append(button('review-convert',tr('Use in dataset →','转换为机器学习数据 →'),convert,'push stConvert'));
    panel.append(actions,compare);
    const limit=50;
    panel.append(grid(head,csv.slice(page*limit,(page+1)*limit),true));
    if(!matched.length)panel.append(node('p','stWarning',tr('No matching records. Widen the time range or choose both sides.','没有匹配的记录。可扩大时间范围，或将阵营改为双方。')));
    const bottom=node('div','row stBottom');
    if(!rounds)bottom.append(checkbox('review-anon',view.anon,tr('Use anonymous IDs','使用匿名编号'),tr('Applies to table and CSV','同步应用到表格与 CSV'),v=>change('anon',v)));
    if(csv.length>limit){
      const jump=by=>{page+=by;output(results,false,files);};
      const back=button('review-prev','‹',()=>jump(-1)),next=button('review-next','›',()=>jump(1));
      back.disabled=page===0;next.disabled=(page+1)*limit>=csv.length;
      bottom.append(back,(page+1)+' / '+Math.ceil(csv.length/limit),next);
    }
    const save=button('review-csv',tr('Export review CSV','导出复盘 CSV'),()=>download(downloadCSV(head,csv),'CS2-review.csv'),'push');
    save.disabled=!csv.length;
    bottom.append(save,button('review-print',tr('Print / PDF','打印 / PDF'),()=>window.print()));
    panel.append(bottom,node('p','stFoot',tr('Conversion copies the question only. Player, outcome and round display filters stay in review. Check the cutoff before exporting. Print uses the current page.','转换只复制问句，队员、回合与胜负等结果筛选保留在复盘页。导出前请核对预测截止时间。打印仅含当前页。')));
    out.append(panel);
  }
  function output(results,running,files){
    out.replaceChildren();
    if(!results.length||running){
      out.append(node('p','stMessage',running?tr('Preparing local data…','正在整理本地数据…'):tr('Settings changed. Run again to refresh the results.','条件已修改，请重新运行以刷新结果。')));
      return;
    }
    if(mode==='review'){
      if(!seen.has(map))seen.set(map,new Set());
      const cache=seen.get(map);
      for(const r of results)for(const table of Object.values(r.tables))for(const p of table){
        if(p.place)cache.add(p.place);if(p.from_place)cache.add(p.from_place);
      }
      if($('ask-place')&&$('ask-place').options.length!==tags().length+1)render(mode,map);
      reviewOutput(results,files);
    }else datasetOutput(results);
  }
  function importData(doc){
    drafts.set(doc.map,structuredClone(doc));
    resetView();
  }
  function useFields(doc){
    const next=drafts.get(doc.map)||base(doc.map,'dataset');
    next.fields=structuredClone(doc.fields);next.cutoff=doc.cutoff;
    if(!next.include.includes('features'))next.include.unshift('features');
    drafts.set(doc.map,next);
    resetView();
  }
  return {query,render,output,importData,useFields,resetView};
}
