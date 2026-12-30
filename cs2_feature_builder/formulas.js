// Display only. The server validates and evaluates expressions using its restricted AST.
import {placeName,openingGear} from './rounds.js';
import {coachSummary} from './coach.js';

export const formulaLabels={
  formulaTitle:['What this formula means','公式含义'],
  actualValues:['Worked example','代入本局数值'],
  needPreview:['Run a preview to see a worked example from the first demo.','运行预览后显示首份录像中的一局算式。'],
  noCalculation:['No complete example in the first demo. Check When & why.','首份录像没有可代入的完整回合，请查看「何时知道 / 为何留空」。'],
  formulaLater:['This example uses values known after the cutoff.','该局使用了截止后才知道的值。'],
  missingRef:['Check the expression and earlier column names.','请检查表达式和前面引用的列名。'],
  conditionHelp:['1 means the rule holds, 0 means it does not. Missing inputs leave a blank.','条件成立记 1，不成立记 0。缺少输入时留空。'],
  formulaHelp:['Each input comes from this round. A missing input or division by zero leaves a blank.','各项取自同一回合。输入缺失或除以 0 时留空。'],
};
const $=id=>document.getElementById(id);
const tr=(en,zh)=>document.documentElement.lang==='zh-CN'?zh:en;
const glyphs={'+':'+','-':'−','*':'×','/':'÷','>=':'≥','<=':'≤','==':'=','!=':'≠'};
const operators={
  '+':['plus','加上'],'-':['minus','减去'],'*':['times','乘以'],'/':['divided by','除以'],
  '>=':['is at least','至少为'],'<=':['is at most','至多为'],'==':['equals','等于'],'!=':['is not equal to','不等于'],
  '>':['is greater than','大于'],'<':['is less than','小于'],and:['and','且'],or:['or','或'],not:['not','非']
};
const flags=['>','<','>=','<=','==','!=','and','or','not'];
const metricUnits={
  current_equip_value:'$', balance:'$', health:'HP',armor_value:'AP',
  X:'XYZ',Y:'XYZ',Z:'XYZ'
};
function unit(f) {
  if(f.kind==='snapshot'||f.kind==='trigger'){
    if(!f.agg||f.agg==='count')return tr('players','人');
    return metricUnits[f.metric||'current_equip_value'];
  }
  if(f.kind==='trade'||f.measure==='occurred')return '0/1';
  if(f.kind==='distance')return tr('world units','游戏单位');
  if(f.measure==='players')return tr('players','人');
  if(f.measure==='person_s')return tr('player-seconds','人秒');
  if(f.measure?.endsWith('_s'))return tr('seconds','秒');
  if(f.measure==='damage_sum')return 'HP';
  if(f.measure==='count'&&f.on.event==='grenades')return tr('throws','颗');
  if(f.measure==='returns'||f.measure==='count')return tr('events','次');
  return '';
}
function area(f,t) {
  return f.box?(f.box_name||t('box')):f.place?placeName(f.place):t('all');
}
const side=f=>f.side&&f.side!=='any'?f.side:'CT + T';
function measure(f,t) {
  const life=f.life||'alive';
  const group=side(f)+' '+(life==='any'?tr('all players','全部选手'):t(life));
  if(!f.agg||f.agg==='count')return group+tr(' · count','人数');
  return [group,t(f.metric||'current_equip_value'),t(f.agg)].join(' · ');
}
function filters(f,t) {
  return [f.weapon,f.gear&&f.gear!=='any'?t(f.gear):'',f.min_value?t('value')+' '+f.min_value:''].filter(Boolean);
}
const instant=s=>s===0?tr('At freeze end','冻结结束时'):tr(s+' s after freeze','冻结结束后第 '+s+' 秒');
export function describeField(f,t) {
  if(f.kind==='snapshot'||f.kind==='trigger'){
    const at=f.kind==='trigger'?coachSummary(f,t):instant(f.at);
    return [at,area(f,t),measure(f,t),...filters(f,t)].join(' · ');
  }
  if(f.kind==='formula')return t('formula')+' · '+f.expr;
  if(f.kind==='trade')return t('trade')+' · '+f.window+' s';
  return coachSummary(f,t);
}

// Keep scientific notation and identifiers intact when displaying or renaming a reference.
export const formulaToken=/(?:\d[\d_]*(?:\.[\d_]*)?|\.\d[\d_]*)(?:[eE][+-]?[\d_]+)?|[a-zA-Z_]\w*|==|!=|<=|>=|[^\s]/g;
function parts(doc,i) {
  const expr=doc.fields[i].expr.trim();
  const tokens=expr.match(formulaToken)||[];
  const previous=new Map(doc.fields.slice(0,i).filter(f=>f.period!=='match').map(f=>[f.id,f]));
  const ids=[...new Set(tokens.filter(x=>/^[A-Za-z_]/.test(x)&&!Object.hasOwn(operators,x)))];
  const known=ids.length>0&&ids.every(id=>previous.has(id));
  const operands=known?ids.map(id=>previous.get(id)):[];
  return {tokens,previous,operands,known};
}
function sameScope(a,b,t) {
  return a.kind==='snapshot'&&b.kind==='snapshot'&&a.at===b.at&&a.place===b.place&&
    JSON.stringify(a.box)===JSON.stringify(b.box)&&(a.life||'alive')===(b.life||'alive')&&
    (a.agg||'count')===(b.agg||'count')&&((a.agg||'count')==='count'||
    (a.metric||'current_equip_value')===(b.metric||'current_equip_value'))&&
    !filters(a,t).length&&!filters(b,t).length;
}
function pairInfo(doc,i,t,partsInfo) {
  const {tokens,previous}=partsInfo;
  if(tokens.length!==3||tokens[1]!=='-')return null;
  const a=previous.get(tokens[0]),b=previous.get(tokens[2]);
  if(!a||!b||!sameScope(a,b,t)||side(a)===side(b))return null;
  const count=(a.agg||'count')==='count';
  const noun=count?tr('player count','人数'):t(a.metric||'current_equip_value')+' '+t(a.agg);
  const state=a.life==='any'?tr('all players','所有选手'):t(a.life||'alive');
  const difference=count?tr('Player count difference',state+'人数差'):
    tr(noun+' difference',noun+'差');
  const scope=[instant(a.at),area(a,t),tr(state+' · ','')+difference].join(' · ');
  const meaning=openingGear(doc,i)?t('gearDifference'):tr(
    side(a)+' '+noun+' minus '+side(b)+' '+noun+'. Positive means '+side(a)+' has more, negative means '+side(b)+' has more. Zero means equal.',
    side(a)+' '+noun+'减去 '+side(b)+' '+noun+'。正数表示 '+side(a)+' 更多，负数表示 '+side(b)+' 更多，0 表示相等。');
  return {scope,meaning,unit:unit(a),title:openingGear(doc,i)?tr('Equipment value difference','开局装备价值差'):difference};
}
function isCondition(tokens) {
  let depth=0;
  for(const token of tokens) {
    if(token==='(')depth++;
    if(token===')')depth--;
    if(!depth&&flags.includes(token))return true;
  }
  return false;
}
export function formulaTitle(doc,i,t) {
  const parsed=parts(doc,i);
  const pair=pairInfo(doc,i,t,parsed);
  if(pair)return pair.title;
  return isCondition(parsed.tokens)?tr('Condition · 1 or 0','条件判断 · 1 或 0'):t('formula');
}
function conditionText(tokens,previous,t) {
  // Use the real filters. Fall back to the full description for edited or complex rules.
  if(tokens.length!==7||!['and','or'].includes(tokens[3]))return null;
  const clauses=[];
  for(const pos of [0,4]){
    const f=previous.get(tokens[pos]),op=tokens[pos+1],n=tokens[pos+2];
    if(!f||!['>=','==','<='].includes(op)||!/^\d+$/.test(n))return null;
    const how=tr(...operators[op]).replace(/^is /,'');
    if(f.kind==='snapshot'&&(f.agg||'count')==='count'&&(f.life||'alive')==='alive'&&!filters(f,t).length){
      clauses.push(tr('At '+f.at+' s, the living '+side(f)+' count in '+area(f,t)+' is '+how+' '+n,
        '第 '+f.at+' 秒，'+area(f,t)+' 的存活 '+side(f)+' 人数'+how+' '+n+' 人'));
    } else if(f.kind==='interval'&&!f.period&&f.measure==='count'&&f.on.event==='grenades'&&f.on.weapon==='fire'&&(!f.on.side||f.on.side==='any')){
      clauses.push(tr('From '+f.from_s+' to '+f.to_s+' s, fire throws from '+area(f.on,t)+' total '+how+' '+n,
        f.from_s+'–'+f.to_s+' 秒从'+area(f.on,t)+'投出的火'+how+' '+n+' 颗'));
    } else return null;
  }
  return clauses.join(tr(' '+tokens[3]+' ',tokens[3]==='and'?'，并且':'，或者'))+tr('.','。');
}
function translated(tokens,previous,t) {
  return tokens.map(x=>{
    if(previous.has(x))return '〔'+describeField(previous.get(x),t)+'〕';
    return Object.hasOwn(operators,x)?tr(...operators[x]):x;
  }).join(' ');
}
export function formulaMeaning(doc,i,t) {
  const parsed=parts(doc,i);
  if(!parsed.known)return t('missingRef');
  const pair=pairInfo(doc,i,t,parsed);
  if(pair)return pair.scope+' · '+pair.meaning;
  return conditionText(parsed.tokens,parsed.previous,t)||translated(parsed.tokens,parsed.previous,t);
}
function workedExample(doc,i,operands,output) {
  if(!output)return null;
  const {features,later}=output.tables;
  const names=[...operands.map(f=>f.id),doc.fields[i].id];
  for(const late of [false,true]) {
    for(const [j,row] of features.entries()) {
      const values=new Map(names.map(id=>[id,row[id]??(late?later[j][id]:null)]));
      if(names.every(id=>Number.isFinite(values.get(id))))return {round:row.round,values,late};
    }
  }
  return null;
}
const fmt=v=>Number(v.toPrecision(7)).toString();
function el(tag,value,cls=''){
  const n=document.createElement(tag);n.textContent=value;n.className=cls;return n;
}
export function formulaPanel(doc,i,output,t) {
  const f=doc?.fields[i];
  const active=f?.kind==='formula';
  $('formulaPanel').hidden=!active;
  if(!active)return;
  $('plot').hidden=true;
  const parsed=parts(doc,i);
  const {tokens,operands,previous,known}=parsed;
  const pair=known&&pairInfo(doc,i,t,parsed);
  const conditional=isCondition(tokens);
  const example=workedExample(doc,i,operands,output);
  const list=$('operandList'),box=$('formulaExample');
  list.replaceChildren();
  $('formulaMeaning').textContent=pair?pair.scope:known?conditionText(tokens,previous,t)||tr('Inputs in this round','本回合的输入字段'):t('missingRef');
  for(const operand of operands) {
    const line=el('div','','operand');
    const units=unit(operand);
    const value=example?fmt(example.values.get(operand.id)):'';
    const title=el('div','','row');
    title.append(el('code',operand.id),el('b',[value,units].filter(Boolean).join(' '),'push'));
    line.append(title,el('p',describeField(operand,t)));
    list.append(line);
  }
  $('formulaNote').textContent=pair?pair.meaning:known?t(conditional?'conditionHelp':'formulaHelp'):'';
  box.hidden=!known;
  if(!known)return;
  box.replaceChildren();
  if(!example){box.textContent=t(output?'noCalculation':'needPreview');return;}
  const result=example.values.get(f.id);
  const numeric=tokens.map(key=>{
    if(previous.has(key)){
      const n=example.values.get(key);
      return n<0?'('+fmt(n)+')':fmt(n);
    }
    if(Object.hasOwn(glyphs,key))return glyphs[key];
    return Object.hasOwn(operators,key)?tr(...operators[key]):key;
  }).join(' ');
  const eq=conditional?' → ':' = ';
  const suffix=pair?' '+pair.unit:conditional?' · '+(result?tr('true','成立'):tr('false','不成立')):'';
  box.append(el('b',t('actualValues')+' · '+t('roundExample')+' '+example.round),el('div',numeric+eq+fmt(result)+suffix));
  if(example.late)box.append(el('p',t('formulaLater'),'future'));
}
