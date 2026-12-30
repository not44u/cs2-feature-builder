// A name suggestion renames only. Selecting a field preset also loads its filters.
import {describeField,formulaTitle,formulaToken} from './formulas.js';
import {placeName,trySnapshot,tryFormula,tryTrade} from './rounds.js';

const $=id=>document.getElementById(id);
export const nameLabels={
  name:['Column name','列名'],
  nameOnly:['Rename only · current settings','推荐名 · 只改列名'],
  guideFields:['Guide examples','指南示例'],
  customName:['Custom name…','自定义列名…'],applyName:['Apply','确定'],cancelName:['Cancel','取消'],
  quickFields:['Load a field and its settings','选用字段并同步设置'],
  quickPlaces:['Load snapshot · living players','载入选手快照 · 存活人数'],
  nameHelp:['Suggested and custom names keep your settings. Loading a preset replaces this rule. Later formulas follow renames.',
    '推荐名和自定义列名只改名称，选用预设会替换本列规则。后续公式自动跟随改名。'],
  tooLongRename:['Rename would exceed the 256-character limit in a later formula.','改名后有公式会超过 256 个字符，请用更短的列名。'],
  insertField:['Insert an earlier column…','下拉插入已有列…'],
  toggleColumn:['Choose a column to toggle…','下拉勾选或取消列…']
};

function snake(value) {
  return String(value??'').replace(/([a-z])([A-Z])/g,'$1_$2').toLowerCase().replace(/[^a-z0-9]+/g,'_').replace(/^_+|_+$/g,'');
}
function unique(raw,used) {
  raw=raw.replace(/[^A-Za-z0-9_]/g,'_');
  const stem=(/^[a-z]/i.test(raw)?raw:'col_'+raw).slice(0,40);
  let value=stem;
  for(let i=2;used.has(value);i++){
    const suffix='_'+i;
    value=stem.slice(0,40-suffix.length)+suffix;
  }
  return value;
}
const secs=s=>String(s??0).replace('.','p')+'s';
const join=(...parts)=>parts.filter(Boolean).join('_');
function where(obj){
  return obj.place?snake(obj.place)||'place':obj.box?snake(obj.box_name)||'box':'';
}
function event(obj) {
  return join(obj.side&&obj.side!=='any'&&obj.side.toLowerCase(),where(obj),obj.weapon||obj.event);
}
function suggested(f) {
  const side=(f.side||'any').toLowerCase();
  const area=where(f);
  const life=f.life||'alive';
  const range=f.period||((f.from_s?secs(f.from_s)+'_':'')+secs(f.to_s));
  if(f.kind==='snapshot'||f.kind==='trigger') {
    const metric=f.metric||'current_equip_value';
    const what=!f.agg||f.agg==='count'?'':join(f.agg,metric==='current_equip_value'?'gear':snake(metric));
    const time=f.kind==='trigger'?join(f.offset<0?'before':f.offset>0?'after':'at',event(f.on),secs(Math.abs(f.offset))):secs(f.at);
    return join(side,area,life==='alive'&&area?'':life,what,time);
  }
  if(f.kind==='interval')return join(event(f.on),f.measure,range);
  if(f.kind==='region')return join(side,area,f.measure,range);
  if(f.kind==='trade')return 'trade_'+secs(f.window);
  if(f.kind==='distance')return join(event(f.on),f.measure,'units');
  if(f.kind==='link')return join(event(f.on),'to',event(f.then),f.measure,secs(f.window));
  return /[<>=!]|\b(and|or|not)\b/.test(f.expr)?'rule_match':'calculated_value';
}

export function renameProblem(doc,index,id,reserved,t) {
  if(!/^[A-Za-z][A-Za-z0-9_]{0,39}$/.test(id)||reserved.includes(id))return t('nameError');
  if(doc.fields.some((f,i)=>i!==index&&f.id===id))return t('duplicate');
  return '';
}
export function renameColumn(doc,index,id,reserved,t,replacement) {
  const problem=renameProblem(doc,index,id,reserved,t);
  if(problem)return problem;
  const col=doc.fields[index];
  const updates=[];
  for(const next of doc.fields.slice(index+1)){
    if(next.kind!=='formula')continue;
    const expr=next.expr.replace(formulaToken,token=>token===col.id?id:token);
    if(expr===next.expr)continue;
    if(expr.length>256)return t('tooLongRename');
    updates.push([next,expr]);
  }
  for(const [next,expr] of updates)next.expr=expr;
  if(replacement)doc.fields[index]={...structuredClone(replacement),id};
  else col.id=id;
  return '';
}

export function nameMenu(doc,index,basic,coach,t,reserved,change,places) {
  const menu=$('name'),f=doc.fields[index];
  const taken=new Set([...reserved,...doc.fields.filter(col=>col!==f).map(col=>col.id)]);
  const options=new Map();
  const earlier=new Set(doc.fields.slice(0,index).map(col=>col.id));
  const makeGroup=label=>{
    const g=document.createElement('optgroup');
    g.label=label;
    return g;
  };
  menu.replaceChildren(new Option(f.id,f.id));
  const suggestion=makeGroup(t('nameOnly'));
  const auto=suggested(f);
  for(const raw of [auto,join(doc.map!=='*'&&snake(doc.map.replace(/^de_/,'')),auto),'feature_'+(index+1)]){
    const id=unique(raw,taken);
    if(id===f.id||options.has(id))continue;
    options.set(id,null);
    suggestion.append(new Option(id,id));
  }
  if(suggestion.childElementCount)menu.append(suggestion);
  menu.add(new Option(t('customName'),':other:'));
  const examples={fields:[trySnapshot(doc.map),tryFormula(doc),tryTrade()]};
  for(const [title,preset] of [[t('basic'),basic],[t('coach'),coach],[t('guideFields'),examples]]) {
    if(!preset)continue;
    const group=makeGroup(t('quickFields')+' · '+title);
    for(const [i,source] of preset.fields.entries()) {
      if(source.kind==='formula'&&source.expr.match(formulaToken)?.some(id=>/^[A-Za-z]/.test(id)&&!['and','or','not'].includes(id)&&!earlier.has(id)))continue;
      if(source.id===f.id)continue;
      const id=unique(source.id,taken);
      if(options.has(id))continue;
      const label=source.kind==='formula'&&preset!==examples?formulaTitle(preset,i,t):describeField(source,t);
      const option=new Option(id+' · '+label,id);
      options.set(id,source);
      group.append(option);
    }
    if(group.childElementCount)menu.append(group);
  }
  const at=f.kind==='snapshot'&&Number.isFinite(f.at)?f.at:doc.cutoff??20;
  const group=makeGroup(t('quickPlaces')+' · '+at+' s');
  for(const tag of places){
    for(const side of ['CT','T']){
      const col={kind:'snapshot',side,place:tag,at};
      const id=unique(suggested(col),taken);
      if(id===f.id||options.has(id))continue;
      const caption=placeName(tag)+' · '+side+' · '+id;
      group.append(new Option(caption,id));
      options.set(id,col);
    }
  }
  if(group.childElementCount)menu.append(group);
  menu.value=f.id;
  menu.onchange=()=>{
    const id=menu.value;
    menu.value=f.id;
    if(id===':other:'){
      $('renameBox').hidden=false;
      $('customName').value=f.id;
      $('customName').oninput();
      $('customName').select();
      return;
    }
    if(options.has(id))change(id,options.get(id));
  };
}
