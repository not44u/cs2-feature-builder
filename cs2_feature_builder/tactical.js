import {makeReport,reportWords} from './report.js';
import {radar,located} from './radar.js';
import {placeName,mapTitle} from './rounds.js';

export const mapWords={
  ...reportWords,
  atlas:['Map overview','雷达底图'],
  localMaps:['CS2 radar · this PC','本机 CS2 雷达'],
  radarLoading:['Reading local radar…','正在读取本机雷达…'],
  radarAbsent:['No local radar found. Showing observed positions.','未找到本机雷达，使用轨迹底图。'],
  radarUnsupported:['Unavailable map or texture version. Showing observed positions.','地图或纹理版本不支持，使用轨迹底图。'],
  nativeNote:['Check the installed map version against the demo. Game art is omitted from PNG exports.','请核对安装的地图与录像版本。导出 PNG 不含游戏底图。'],
  atlasHint:['Zoom or draw a region. Choose a demo to see real positions.','可缩放、平移或框选区域。选择录像即可叠加实际站位。'],
  atlasFixture:['The other layers use fictional samples on a separate backdrop.','当前未选录像。其他图层展示合成记录，使用独立的轨迹底图。'],
  floor:['Floor','楼层'],upper:['Upper','上层'],lower:['Lower','下层'],bothFloors:['Both floors','全部楼层'],
  mapBox:['Draw region','框选区域'],cancelBox:['Cancel drawing','取消框选'],boxClear:['Clear','清除'],
  useRegion:['Add to Classic Tag','添加到经典 Tag'],boxClock:['Snapshot · s','快照秒数'],
  boxPeriod:['Tag time range','Tag 统计时段'],oneTime:['Snapshot','指定时刻'],
  mapFullNote:['Blank times cover the selected round or all rounds. Replay shows one round.','起止留空查选中整小局，回合选全部则查整场。回放一次看一局。'],
  boxPeriodNote:['Uses this box, height and side over every full round. Other map filters stay here.','按选框、高度和阵营统计。仅使用存活采样，不带入当前单人、单局、武器或秒数筛选。'],
  boxFireNote:['Counts releases from this zone using the selected utility and side. Player and round filters stay on the map.','按选框内的出手位置、道具类型和阵营统计投掷次数。不带入单人、单局或秒数筛选。'],
  boxHint:['Drag diagonally on the map. Set optional height bounds on the left.','在地图上沿对角线拖动，可在左侧设置高度范围。'],
  boxFilter:['The box filters actor positions. Tag creates an alive count at one time with this box and side only.','选框按行动者位置筛选。转到 Tag 时仅带入选框、高度和阵营，统计指定时刻存活人数。'],
  boxError:['Check the box, Z range and time (0–300 s).','请检查选框、高度范围与快照时间（0–300 秒）。'],
  mapBase:['Backdrop','底图'],observedBase:['Observed paths','轨迹范围'],
  mapRate:['Replay speed','播放倍速'],mapDrawing:['Selection','当前选区'],
  mapRound:['Round','回合'],
  playback:['Round replay','逐秒回放'],
  playHint:['Living positions every 0.25 s. Gaps are left empty. Select one round.','每 0.25 秒显示存活位置，缺失时不插值。单次播放一个回合。'],
  mapPlay:['Play','播放'],mapPause:['Pause','暂停'],
  mapLive:['Players in view','当前显示人数'],
  mapLow:['Low','低'],mapHigh:['High','高'],
  tactical:['Tactical map','战术地图'],
  mapHint:['Explore positions, throws and opening fights on one demo at a time.','每次复盘一份录像，查看站位、投掷和开局交火。'],
  heat:['Position heatmap','站位热力'],
  routes:['Player routes','移动路线'],
  contact:['First enemy damage','首次敌我伤害'],
  opening:['Opening kill & trade','首杀与补枪'],
  mapWait:['Reading movement and events…','正在读取移动轨迹和交火事件…'],
  mapFilters:['Filters','筛选条件'],
  mapDemo:['Demo','当前录像'],
  anyRound:['All rounds','全部回合'],
  anyPlayer:['All players','全部队员'],
  anySide:['Both sides','双方'],
  anyLabel:['Whole map','全图'],
  mapPlayer:['Player','队员'],
  actor:['Attacker','攻击者'],
  thrower:['Thrower','投掷者'],
  mapPlace:['Exact place','精确标签'],
  mapRange:['Seconds after freeze','冻结结束后（秒）'],
  mapHeight:['Height in world units','Z 高度（世界坐标）'],
  mapInvalid:['Check the time and Z range.','请检查时间和高度上下限。'],
  mapReset:['Reset filters','重置筛选'],
  mapFit:['Fit','复位'],
  mapLabels:['Labels','地点'],
  mapPNG:['Export PNG','导出 PNG'],
  mapCSV:['Filtered CSV','筛选结果 CSV'],
  mapDemoOnly:['Synthetic positions · invented layout','合成样例 · 虚构坐标'],
  mapFootprint:['Observed routes · no wall geometry','实际移动范围 · 不代表墙体'],
  mapImport:['Local radar image','本地雷达底图'],
  mapRadarHint:['Optional square PNG, JPEG or WebP. Enter overview pos_x, pos_y and scale for the current map. The image stays in this tab.','可选正方形 PNG、JPEG 或 WebP。按当前地图的 overview 填入左上角 pos_x、pos_y 和 scale，图片仅在当前页面使用。'],
  mapBadImage:['Use a square image up to 4096 px and 12 MiB. Check the origin and positive scale.','请用不超过 4096 像素、12 MiB 的正方形图片。确认原点有效，比例大于 0。'],
  mapLocal:['Custom radar','自定义雷达图'],
  mapClear:['Clear image','移除底图'],
  mapHintMove:['Hover for coordinates · Drag to pan · Wheel to zoom','悬停看坐标 · 拖动平移 · 滚轮缩放'],
  mapViewNote:['Filters apply to the actor. Local game art is for viewing only. The observed backdrop uses all rounds in the selected height band.','按行动者的位置筛选。本机雷达仅用于查看，轨迹底图取所选高度内全部回合的轨迹。'],
  mapObservations:['Position samples','位置采样数'],
  mapRounds:['Rounds with matches','符合条件的回合'],
  mapPeople:['Players','队员数'],
  mapOmit:['Missing coordinates','缺坐标'],
  unfinished:['Unconfirmed rounds','未确认结束的回合'],
  mapped:['Plotted','图上记录'],
  mapThrows:['Throws','投掷次数'],
  mapMate:['Known effects','已关联生效点'],
  mapFights:['First hits','首次交火'],
  mapTraded:['Traded in 5 s','5 秒内补枪'],
  mapOpens:['Opening kills','首杀次数'],
  mapMedian:['Median time','时间中位数'],
  mapCases:['Review','逐条复盘'],
  mapSample:['Sample every 0.25 s. Warmer areas have more observations in this view.','每 0.25 秒采样。暖色表示当前视图中采样更密集。'],
  mapTrack:['Lines connect consecutive observations only. Solid dots show the last observation.','线段仅连接连续采样。实心点代表末次观测。'],
  mapEffect:['Solid = thrower. Ring = confirmed effect. Dashed links show endpoints only.','实心点是出手位置，空心圈是确认的生效点。虚线只连接两端。'],
  mapCombat:['Solid = attacker. Ring = victim. First per round before filters. Includes utility.','实心点是攻击者，空心圈是受害者。先取每局首次再筛选，包含道具伤害。'],
  mapTradeNote:['First enemy kill per round. A trade needs a teammate to kill the opener within 5 s. Unknowns are excluded.','先取每局首个敌我击杀。队友在 5 秒内击杀首杀者算补枪，未知不计入分母。'],
  mapOcc:['Observed presence','区域人数走势'],
  mapOccNote:['Mean observed living players per side at each second. Filters for time, round, place, box and height apply.','统计当秒仍在进行且有观测的回合。跟随时间、回合、地点、选框与高度。'],
  mapOff:['Unconfirmed','未确认'],
  mapTradeYes:['Traded','补枪成功'],
  mapTradeNo:['Untraded','未及时补枪'],
  mapUse:['Apply','应用底图'],
  mapHelp:['All matching records are exported. The list shows the first 60.','列表展示前 60 条，可导出全部筛选记录。'],
  mapEmpty:['No points in this selection','当前条件下没有可显示的坐标'],
  mapTitle:['Review map','地图复盘'],
  mapTiming:['Position samples by second','按秒查看站位'],
  mapZ:['Height','高度'],
  mapMore:['Top locations','常见位置'],
  mapStart:['Start','起点'],
  mapEnd:['End','终点'],
  mapUnknown:['Unknown','未知'],
  mapNoName:['Use player IDs','使用匿名编号'],
  mapMatch:['Released → effect','出手 → 生效'],
  mapQuestion:['Try a review','复盘示例'],
  mapQFire:['Fire in 5–20 s','5–20 秒投火'],
  mapQEntry:['CT routes in 0–20 s','前 20 秒 CT 路线'],
  mapQTrade:['Opening trades','首杀后补枪'],
  mapUnsure:['Some matches have no position. They remain in the list and CSV.','部分记录缺坐标，仍保留在列表和 CSV 中。']
};

const $=id=>document.getElementById('tm-'+id);
const layers=['heat','routes','playback','grenades','contact','opening'];
const unique=xs=>[...new Set(xs.filter(Boolean))].sort();
const control=(tag,txt,cls)=>{
  const el=document.createElement(tag);
  if(txt!=null)el.textContent=txt;
  if(cls)el.className=cls;
  return el;
};
function select(el,pairs,key){
  el.replaceChildren(...pairs.map(([k,label])=>new Option(label,k)));
  if(pairs.some(([k])=>String(k)===String(key)))el.value=key;
}
const seconds=n=>Number.isFinite(n)?+n.toFixed(4)+' s':'—';
const xyz=(row,prefix='')=>['x','y','z'].map(k=>{
  const value=row[prefix+k];
  return Number.isFinite(value)?Math.round(value):'—';
}).join(' / ');
const median=values=>{
  if(!values.length)return null;
  const sorted=[...values].sort((a,b)=>a-b);
  return (sorted[Math.floor((values.length-1)/2)]+sorted[Math.floor(values.length/2)])/2;
};
const formatNumber=x=>Number.isFinite(x)?+x.toFixed(2):'—';
function getData(raw){
  const positions=raw.positions.map(([round,time_s,player_id,side,place,x,y,z])=>({round,time_s,player_id,side,place,x,y,z}));
  const extent=positions.filter(located);
  for(const k of ['contact','opening','grenades'])for(const r of raw[k]){
    if(located(r))extent.push(r);
    const to=k==='grenades'?'effect_':'victim_';
    const point={x:r[to+'x'],y:r[to+'y']};
    if(located(point))extent.push(point);
  }
  const max=Math.max(1,...Object.values(raw.rounds).map(Math.ceil));
  return {...raw,positions,extent,max};
}
function csvValue(value){
  const raw=value??'';
  const prefix=typeof raw==='string'&&/^[\s]*[=+@＝＋＠－-]/.test(raw)?"'":'';
  return '"'+prefix+String(raw).replaceAll('"','""')+'"';
}
function reportCSV(rows,map,layer,roster,anon){
  const names=['round','time_s','side','player_id',...anon?[]:['player_name'],'place','x','y','z'];
  if(layer==='grenades')names.push('event_id','weapon','throw_source','effect_status','effect_s','effect_x','effect_y','effect_z');
  if(['opening','contact'].includes(layer))names.push('event_id','weapon','victim_id',...anon?[]:['victim_name'],'victim_place','victim_x','victim_y','victim_z',...layer==='opening'?['traded','delay']:['dmg_health']);
  const lines=[['map','layer',...names].join(',')];
  for(const r of rows){
    const full={...r,player_name:roster[r.player_id],victim_name:roster[r.victim_id]};
    lines.push([map,layer,...names.map(k=>full[k])].map(csvValue).join(','));
  }
  return new Blob(['\ufeff',lines.join('\r\n')],{type:'text/csv;charset=utf-8'});
}
function summary(layer,rows,t){
  if(layer==='playback')return [[t('mapLive'),rows.length],...['CT','T'].map(k=>[k,rows.filter(r=>r.side===k).length])];
  const rounds=new Set(rows.map(r=>r.round)).size;
  const players=new Set(rows.map(r=>r.player_id).filter(Boolean)).size;
  const trade=rows.filter(r=>r.traded!=null);
  const n=trade.filter(r=>r.traded===1).length;
  const traded=trade.length?Math.round(n/trade.length*100)+'% · '+n+'/'+trade.length:'—';
  const time=seconds(median(rows.map(r=>r.time_s)));
  const matched=rows.filter(r=>r.effect_status==='matched'&&Number.isFinite(r.effect_x)&&Number.isFinite(r.effect_y)).length;
  const base=[[t('mapObservations'),rows.length],[t('mapPeople'),players],[t('mapRounds'),rounds]];
  if(layer==='grenades')return [[t('mapThrows'),rows.length],[t('mapMate'),matched],[t('mapMedian'),time]];
  if(layer==='opening')return [[t('mapOpens'),rows.length],[t('mapTraded'),traded],[t('mapMedian'),time]];
  if(layer==='contact')return [[t('mapFights'),rows.length],[t('mapPeople'),players],[t('mapMedian'),time]];
  return base;
}

// Each side/round contributes at most once to the denominator at a sampled second.
function presence(data,f){
  const seconds=new Map();
  for(const p of data.positions){
    const s=p.time_s;
    if(!Number.isInteger(s)||s<f.from||s>f.to||f.round&&p.round!==f.round)continue;
    if(!seconds.has(s))seconds.set(s,{CT:new Map(),T:new Map()});
    const side=seconds.get(s)[p.side];
    if(!side)continue;
    if(!side.has(p.round))side.set(p.round,0);
    if(side.get(p.round)==null)continue;
    if((f.place&&!p.place)||(f.box&&!located(p))||(f.z&&!Number.isFinite(p.z))){side.set(p.round,null);continue;}
    if(f.spatial(p))side.set(p.round,side.get(p.round)+1);
  }
  const out=[];
  const hi=Math.min(Math.floor(f.to),data.max);
  for(let s=Math.ceil(f.from);s<=hi;s++){
    const rec={s};
    for(const k of ['CT','T']){
      const a=[...(seconds.get(s)?.[k].values()||[])].filter(Number.isFinite);
      rec[k]=a.length?a.reduce((x,y)=>x+y,0)/a.length:null;
      rec[k+'n']=a.length;
    }
    out.push(rec);
  }
  return out;
}
function chart(canvas,series){
  const c=canvas.getContext('2d'),w=canvas.width,h=canvas.height;
  c.fillStyle='#101a24';c.fillRect(0,0,w,h);
  const x=i=>45+(w-75)*(series.length===1?.5:i/Math.max(series.length-1,1));
  const y=n=>h-41-(h-70)*n/5;
  c.textAlign='center';c.font='19px Consolas, monospace';
  for(let i=0;i<=5;i++){
    c.fillStyle='#2b3b4b';c.fillRect(42,y(i),w-70,1);
    c.fillStyle='#aec1d2';c.fillText(i,21,y(i)+5);
  }
  for(const i of new Set([0,Math.floor((series.length-1)/2),series.length-1])){
    if(series[i])c.fillText(series[i].s+'s',x(i),h-11);
  }
  for(const k of ['CT','T']){
    c.strokeStyle=c.fillStyle=k==='CT'?'#79bbff':'#ffb777';c.lineWidth=3.4;
    c.setLineDash(k==='T'?[9,5]:[]);
    let last=false;
    c.beginPath();
    for(const [i,p] of series.entries()){
      if(p[k]==null){last=false;continue;}
      if(last)c.lineTo(x(i),y(p[k]));
      else c.moveTo(x(i),y(p[k]));
      c.fillRect(x(i)-1.5,y(p[k])-1.5,3,3);last=true;
    }
    c.stroke();
  }
  c.setLineDash([]);
}
const layout=`
  <div class="tm-bar row"><div class="row" id="tm-layers"></div>
    <div class="push row tm-data"><button id="tm-full" class="primary" data-v="fullReport"></button><button id="tm-png" data-v="mapPNG"></button><button id="tm-csv" data-v="mapCSV"></button></div>
  </div>
  <dialog id="tm-dialog" aria-labelledby="tm-reportHeading"><div class="row">
    <h2 id="tm-reportHeading" data-v="fullReport"></h2>
    <button id="tm-saveReport" class="primary push" data-v="fullSave"></button>
    <button id="tm-close" data-v="fullClose"></button>
  </div><p data-v="fullScope"></p><canvas id="tm-report"></canvas></dialog>
  <div class="tm-grid">
   <aside class="panel tm-filters">
    <div class="row"><h2 data-v="mapFilters"></h2><button class="push" id="tm-reset" data-v="mapReset"></button></div>
    <label id="tm-file"><span data-v="mapDemo"></span><select id="tm-demo"></select></label>
    <label id="tm-backdrop"><span data-v="mapBase"></span><select id="tm-base"></select></label>
    <label id="tm-level" hidden><span data-v="floor"></span><select id="tm-floor"></select></label>
    <div class="tm-pair"><label class="tm-data"><span data-v="mapRound"></span><select id="tm-round"></select></label>
      <label><span data-v="side"></span><select id="tm-side"></select></label></div>
    <label class="tm-data"><span id="tm-personTitle"></span><select id="tm-player"></select></label>
    <label id="tm-type"><span data-v="eventType"></span><select id="tm-weapon"></select></label>
    <label class="tm-data"><span data-v="mapPlace"></span><select id="tm-place"></select></label>
    <div class="tm-data"><div data-v="mapRange"></div><div class="tm-pair">
     <input type="number" id="tm-from" min="0" step="any" placeholder="0">
     <input type="number" id="tm-to" min="0" step="any"></div>
     <div class="tm-pair tm-periods"><button id="tm-fullRound" data-v="fullRound"></button><button id="tm-fullMatch" data-v="fullMatch"></button></div>
     <p data-v="mapFullNote"></p></div>
    <div><div data-v="mapHeight"></div><div class="tm-pair">
     <input type="number" id="tm-low" step="any" placeholder="Z min">
     <input type="number" id="tm-high" step="any" placeholder="Z max"></div></div>
    <div id="tm-invalid" hidden data-v="mapInvalid" role="alert"></div>
    <label class="tm-check tm-data"><input type="checkbox" id="tm-anon"><span data-v="mapNoName"></span></label>
    <p id="tm-sourceHint"></p>
    <details id="tm-custom"><summary data-v="mapImport"></summary>
      <p data-v="mapRadarHint"></p><input type="file" id="tm-image" accept="image/png,image/jpeg,image/webp">
      <div class="tm-pair"><label>pos_x<input type="number" id="tm-ox" step="any"></label><label>pos_y<input type="number" id="tm-oy" step="any"></label></div>
      <label>scale<input type="number" id="tm-scale" step="any" min="0.01"></label>
      <div class="row"><button id="tm-apply" data-v="mapUse"></button><button id="tm-remove" data-v="mapClear"></button></div>
      <p id="tm-imageError" role="alert"></p>
    </details>
   </aside>
   <section class="panel tm-board">
    <div class="row tm-head"><h2 id="tm-title"></h2><div class="push row">
      <button id="tm-draw" data-v="mapBox"></button>
      <label class="tm-check"><input type="checkbox" checked id="tm-labels"><span data-v="mapLabels"></span></label>
      <button id="tm-minus" aria-label="Zoom out">−</button><button id="tm-plus" aria-label="Zoom in">+</button><button id="tm-fit" data-v="mapFit"></button>
    </div></div>
    <div id="tm-timeline" class="row" hidden>
     <button id="tm-play" data-v="mapPlay"></button><input type="range" id="tm-clock" step="0.25" min="0" value="0">
     <span id="tm-time"></span>
     <select id="tm-speed"><option>0.5×</option><option selected>1×</option><option>2×</option><option>4×</option><option>8×</option></select>
    </div>
    <div class="tm-stage"><canvas id="tm-canvas"></canvas></div>
    <div id="tm-hover" class="tm-hover"></div>
    <div class="tm-caption"><div class="row"><span id="tm-legend"></span><span class="push" id="tm-origin"></span></div>
      <p id="tm-note"></p><p id="tm-count"></p></div>
   </section>
   <aside class="tm-sidebar">
    <section id="tm-region" class="panel tm-card" hidden>
      <div class="row"><h2 data-v="mapDrawing"></h2><button id="tm-clearbox" class="push" data-v="boxClear"></button></div>
      <code id="tm-coords"></code>
      <label><span data-v="zoneName"></span><input id="tm-boxName" maxlength="40" autocomplete="off"></label>
      <label><span data-v="boxPeriod"></span><select id="tm-period"></select></label>
      <label><span data-v="measure"></span><select id="tm-measure"></select></label>
      <label><span data-v="boxClock"></span><input id="tm-at" type="number" min="0" max="300" step="any" value="20"></label>
      <button class="primary" id="tm-toTag" data-v="useRegion"></button>
      <p id="tm-boxState" role="status" data-v="boxFilter"></p>
    </section>
    <section id="tm-how" class="panel tm-card" hidden><h2 data-v="workspaceMap"></h2><p data-v="atlasHint"></p><p id="tm-fixture" data-v="atlasFixture"></p></section>
    <section class="panel tm-card tm-data"><div class="tm-stats" id="tm-stats"></div><div id="tm-top"></div></section>
    <section class="panel tm-card tm-data"><div class="row"><h2 data-v="mapOcc"></h2><span class="push ct">● CT</span><span class="t">● T</span></div>
      <canvas id="tm-chart" width="600" height="245"></canvas>
      <div id="tm-chartTip"></div><p data-v="mapOccNote"></p>
    </section>
   </aside>
  </div>
  <div class="tm-bottom row"><strong data-v="mapQuestion"></strong><button id="tm-fire" data-v="mapQFire"></button>
   <button id="tm-entry" data-v="mapQEntry"></button><button id="tm-trade" data-v="mapQTrade"></button>
   <span class="muted" data-v="mapViewNote"></span></div>
  <section class="panel tm-log tm-data"><div class="heading row"><h2 data-v="mapCases"></h2><p data-v="mapHelp"></p></div><div id="tm-list"></div></section>
`;
export function mapView(t,download,post,toTag){
  const root=document.getElementById('tactical');
  let timer=null, ticks=null;
  function stop(){
    clearInterval(timer);timer=null;
    if($('play'))$('play').textContent=t('mapPlay');
  }
  function seek(){
    const at=$('clock').valueAsNumber;
    $('time').textContent=seconds(at);
    records=ticks.get(at)||[];
    const rows=records.filter(located);
    board.update(rows);
    $('count').textContent=t('mapped')+' '+rows.length+' / '+records.length;
    $('png').disabled=!rows.length;$('csv').disabled=!records.length;
    stats();log();describe(null);
    chartTip(series.findIndex(p=>p.s===Math.floor(at)));
  }
  function toggle(){
    if(timer){stop();return;}
    const input=$('clock');
    if(input.valueAsNumber>=+input.max)input.value=input.min;
    seek();$('play').textContent=t('mapPause');
    timer=setInterval(()=>{
      if(input.valueAsNumber>=+input.max){stop();return;}
      input.stepUp();seek();
    },250/parseFloat($('speed').value));
  }
  let layer='heat',board,items=[],data,shown,records=[],series=[],fileIds=[],bg=null,token=0;
  let pending=null,local=null,generation=0,region=null,drawing=false;
  const isSample=()=>items[+$('demo').value]?.id==='sample';
  const isCombat=()=>['contact','opening'].includes(layer);
  const player=id=>!id?'—':!$('anon').checked&&data.roster[id]||id;
  const place=label=>placeName(label)||t('mapUnknown');
  const filterKeys=['round','side','player','weapon','place','from','to','low','high'];
  const browse=()=>layer==='atlas';
  const useGame=()=>local?.main&&(browse()||(!isSample()&&$('base').value==='local'));
  const floor=()=>useGame()&&local.lower?$('floor').value:'';
  const backing=()=>useGame()?local[floor()||'main']:browse()?null:bg;
  function range(){
    const lo=$('low').value===''?-65536:$('low').valueAsNumber;
    const hi=$('high').value===''?65536:$('high').valueAsNumber;
    // Source overviews split the two floors at a half-open altitude boundary.
    return [Math.max(lo,floor()==='main'?local.split:-65536),
      Math.min(hi,floor()==='lower'?local.split-0.000001:65536)];
  }
  function arm(value){
    drawing=value;
    board.selectBox(value);
    $('draw').textContent=t(value?'cancelBox':'mapBox');
    $('draw').setAttribute('aria-pressed',value);
    if(value){stop();$('hover').textContent=t('boxHint');}
    else describe(null);
  }
  function setBox(box){
    region=box;
    arm(false);
    $('boxName').value='';
    if(box){
      $('place').value='';
      $('at').value=layer==='playback'?$('clock').value:$('from').value!==''&&$('from').value===$('to').value?$('from').value:20;
    }
    refresh();
  }
  function regionControls(f){
    $('region').hidden=!region;
    if(!region)return;
    const [x,u,y,v]=region,[a,b]=range();
    $('coords').textContent='X '+x+' … '+u+'   Y '+y+' … '+v;
    const at=$('at').valueAsNumber, full=Boolean($('period').value);
    $('at').parentElement.hidden=full;
    $('measure').parentElement.hidden=!full;
    const measures=['players','person_s','returns','first_seen_s','entry_s','exit_s'];
    if(layer==='grenades')measures.unshift('eventCount');
    select($('measure'),measures.map(k=>[k,t(k)]),$('measure').value);
    const ok=f.valid&&a<b&&a>=-65536&&b<=65536&&(full||at>=0&&at<=300);
    $('toTag').disabled=!ok;
    $('boxState').textContent=!ok?t('boxError'):!full?t('boxFilter'):
      t($('measure').value==='eventCount'?'boxFireNote':'boxPeriodNote')+' '+t($('period').value+'PeriodHint');
  }
  function sourceHint(){
    $('sourceHint').textContent=t(!local?'radarLoading':local.reason?local.reason==='missing'?'radarAbsent':'radarUnsupported':
      useGame()?'nativeNote':isSample()?'atlasFixture':'mapViewNote');
  }
  async function readLocal(){
    const current=++generation, map=data.map;
    local=null;
    sourceHint();
    let result;
    try{
      const meta=map.startsWith('de_')?await post('/local-radar',{map}):null;
      if(!meta?.main)result={reason:meta?.reason||'unsupported'};
      else {
        const {x,y,scale,sites,split}=meta;
        const radius=1024*scale;
        const extent=[{x,y},{x:x+radius,y:y-radius}];
        const make=(image,marks)=>({image,x,y,scale,extent,native:true,sites:marks});
        async function decode(key){
          const img=new Image();
          img.src='data:image/png;base64,'+meta[key];
          await img.decode();
          return img;
        }
        const main=await decode('main');
        result={main:make(main,sites),split};
        if(meta.lower){
          const lower=await decode('lower'),both=control('canvas');
          both.width=main.width;both.height=main.height;
          const ctx=both.getContext('2d');
          ctx.globalAlpha=.55;ctx.drawImage(lower,0,0,both.width,both.height);
          ctx.globalAlpha=1;ctx.drawImage(main,0,0);
          result.lower=make(lower,sites.filter(([site])=>map!=='de_nuke'||site==='B'));
          if(map==='de_nuke')result.main.sites=sites.filter(([site])=>site==='A');
          result.both=make(both,sites);
        }
        // Use a stable camera on both floors. Fit the opaque map, not the texture margins.
        const preview=control('canvas'),n=160;
        preview.width=n;preview.height=n;
        const ctx=preview.getContext('2d');ctx.drawImage((result.both||result.main).image,0,0,n,n);
        const pixels=ctx.getImageData(0,0,n,n).data;
        let minX=n,minY=n,maxX=0,maxY=0;
        for(let j=0;j<n;j++)for(let i=0;i<n;i++)if(pixels[(j*n+i)*4+3]>60){
          minX=Math.min(i,minX);maxX=Math.max(i,maxX);minY=Math.min(j,minY);maxY=Math.max(j,maxY);
        }
        if(maxX>minX&&maxY>minY){
          extent[0]={x:x+radius*minX/n,y:y-radius*minY/n};
          extent[1]={x:x+radius*(maxX+1)/n,y:y-radius*(maxY+1)/n};
        }
      }
    }catch{result={reason:'unsupported'};}
    if(generation!==current||!data)return;
    local=result;
    if(!local.main&&browse())layer='heat';
    if(local.main&&!bg)$('base').value='local';
    setup();
  }
  function applyRequest(request){
    if(!request)return;
    layer=request.layer;
    if(!isSample()&&layer==='atlas')layer='heat';
    if(request.anon!=null)$('anon').checked=request.anon;
    for(const [k,v] of Object.entries(request.filters||{})){
      if(!filterKeys.includes(k))continue;
      const el=$(k);
      if(v&&el.tagName==='SELECT'&&![...el.options].some(option=>option.value===String(v)))el.append(new Option(v,v));
      el.value=v;
    }
  }
  function clear(){
    stop();ticks=null;
    generation++;local=null;region=null;drawing=false;
    token++;bg?.image.close();bg=null;data=null;shown=null;items=[];records=[];fileIds=[];series=[];
    board?.set(null);board=null;root.replaceChildren();
  }
  function describe(p,end=false,xy){
    if(!data)return;
    if(!p){
      $('hover').textContent=xy?'X '+Math.round(xy[0])+'   Y '+Math.round(xy[1]):t(drawing?'boxHint':'mapHintMove');
      return;
    }
    const prefix=end?(isCombat()?'victim_':'effect_'):'';
    const time=prefix==='effect_'?p.effect_s:p.time_s;
    const who=prefix==='victim_'?p.victim_id:p.player_id;
    const parts=['R'+p.round,seconds(time),player(who),p.weapon,placeName(p[prefix+'place']),xyz(p,prefix)];
    $('hover').textContent=parts.filter(Boolean).join(' · ');
  }
  function filter(){
    const get=(id,fallback)=>$(id).value===''?fallback:$(id).valueAsNumber;
    const from=get('from',0),to=get('to',Infinity),[low,high]=range();
    const round=+$('round').value,side=$('side').value,player=$('player').value;
    const place=$('place').value,weapon=$('weapon').value,z=low> -65536||high<65536;
    const altitude=p=>!z||Number.isFinite(p.z)&&p.z>=low&&p.z<=high;
    const spatial=p=>(!place||p.place===place)&&altitude(p)&&(!region||located(p)&&p.x>=region[0]&&p.x<=region[1]&&p.y>=region[2]&&p.y<=region[3]);
    const valid=from>=0&&to>=from&&low<=high&&!['from','to','low','high'].some(k=>$(k).validity.badInput);
    const accept=p=>valid&&(!round||round===p.round)&&(!player||player===p.player_id)&&(!side||side===p.side)&&
     p.time_s>=from&&p.time_s<=to&&spatial(p)&&(layer!=='grenades'||!weapon||
      (weapon==='fire'?['molotov','incgrenade','fire'].includes(p.weapon):weapon===p.weapon));
    return {valid,from,to,low,high,round,side,place,player,weapon,z,accept,spatial,altitude,box:region};
  }
  function reset(){
    for(const k of filterKeys)$(k).value='';
    region=null;arm(false);$('floor').value='both';$('clock').value=0;
    board.reset();
  }
  function legend(){
    const box=$('legend');
    box.replaceChildren();
    if(browse())return;
    if(layer==='heat')box.append(control('span',t('mapLow')),control('i',null,'tm-scale'),control('span',t('mapHigh')));
    else box.append(control('span','● CT','ct'),control('span','● T','t'));
  }
  function heading(){
    root.classList.toggle('tm-atlas',browse());
    $('draw').disabled=browse()&&!local?.main;
    $('how').hidden=!browse();
    $('fixture').hidden=!isSample();
    $('backdrop').hidden=browse()||isSample()||!local?.main||Boolean(bg);
    $('level').hidden=!useGame()||!local?.lower;
    $('labels').parentElement.hidden=browse();
    $('custom').hidden=browse();
    sourceHint();
    $('layers').replaceChildren(...(local?.main||browse()?['atlas',...layers]:layers).map(key=>{
      const b=control('button',t(key));
      b.id='tm-'+key;b.setAttribute('aria-pressed',String(layer===key));
      b.onclick=()=>{
        if(isSample()&&browse()!==(key==='atlas'))reset();
        if(key==='atlas')reset();
        layer=key;heading();refresh();
      };return b;
    }));
    $('timeline').hidden=layer!=='playback';
    $('round').options[0].disabled=layer==='playback';
    $('clock').setAttribute('aria-label',t('mapTiming'));
    $('type').hidden=layer!=='grenades';
    $('personTitle').textContent=t(isCombat()?'actor':layer==='grenades'?'thrower':'mapPlayer');
    $('title').textContent=mapTitle(data.map,t)+' · '+t(layer);
    $('canvas').setAttribute('aria-label',$('title').textContent);
    $('note').textContent=t(({atlas:'atlasHint',heat:'mapSample',routes:'mapTrack',playback:'playHint',grenades:'mapEffect',contact:'mapCombat',opening:'mapTradeNote'})[layer]);
    legend();
  }
  function setup(request=null){
    select($('demo'),items.map((r,i)=>[i,fileIds[i]]),items.indexOf(shown));
    $('file').hidden=items.length<2;
    select($('round'),[['',t('anyRound')],...Object.keys(data.rounds).map(k=>[k,'R'+k])],$('round').value);
    select($('side'),[['',t('anySide')],['CT','CT'],['T','T']],$('side').value);
    const source=[...data.positions,...data.grenades,...data.opening,...data.contact];
    const names=unique(source.map(p=>p.player_id)),used=new Set(),duplicates=new Set();
    for(const id of names){if(used.has(player(id)))duplicates.add(player(id));used.add(player(id));}
    select($('player'),[['',t('anyPlayer')],...unique([...names,$('player').value]).map(id=>[id,player(id)+(duplicates.has(player(id))?' · '+id:'')])],$('player').value);
    select($('place'),[['',t('anyLabel')],...unique([...source.map(p=>p.place),$('place').value]).map(k=>[k,place(k)])],$('place').value);
    select($('weapon'),[['',t('any')],['fire',t('allFire')],...unique([...data.grenades.map(p=>p.weapon),$('weapon').value]).filter(k=>k!=='fire').map(k=>[k,t(k)])],$('weapon').value);
    select($('base'),[['local',t('localMaps')],['observed',t('observedBase')]],$('base').value);
    select($('floor'),[['both',t('bothFloors')],['main',t('upper')+' · Z ≥ '+local?.split],['lower',t('lower')+' · Z < '+local?.split]],$('floor').value);
    $('speed').setAttribute('aria-label',t('mapRate'));
    select($('period'),[['',t('oneTime')],['round',t('fullRound')],['match',t('fullMatch')]],$('period').value);
    applyRequest(request?.layer?request:null);
    $('to').placeholder=String(data.max);
    $('demo').title=fileIds[items.indexOf(shown)];
    for(const [k,l] of [['from','from_s'],['to','to_s'],['low','min'],['high','max']])$(k).setAttribute('aria-label',t(l));
    root.querySelectorAll('[data-v]').forEach(el=>el.textContent=t(el.dataset.v));
    arm(drawing);heading();refresh();
  }
  function stats(){
    const groups=summary(layer,records,t);
    $('stats').replaceChildren(...groups.map(([label,value])=>{
      const row=control('div');row.append(control('span',label),control('strong',value));return row;
    }));
    const places=new Map();
    for(const p of records)places.set(p.place,(places.get(p.place)||0)+1);
    const top=$('top');
    top.replaceChildren(control('h2',t('mapMore')));
    for(const [k,count] of [...places].sort((a,b)=>b[1]-a[1]).slice(0,4)){
      const bar=control('button');
      const amount=(count*100/records.length).toFixed(1);
      bar.style.setProperty('--amount',amount+'%');
      bar.append(control('span',place(k)),control('strong',count+' · '+amount+'%'));
      bar.disabled=!k;
      bar.onclick=()=>{$('place').value=$('place').value===k?'':k;refresh();};
      top.append(bar);
    }
    if(!records.length)top.append(control('p','—'));
  }
  function log(){
    const list=$('list');list.replaceChildren();
    for(const row of records.slice(0,60)){
      const line=control('button');
      let detail=xyz(row);
      if(layer==='grenades')detail=row.effect_status==='matched'?seconds(row.effect_s)+' · '+xyz(row,'effect_'):t('mapOff');
      if(isCombat()){
        detail=player(row.victim_id)+' · '+place(row.victim_place);
        if(layer==='opening')detail+=' · '+(row.traded==null?t('mapUnknown'):row.traded?t('mapTradeYes')+' '+seconds(row.delay):t('mapTradeNo'));
        else detail+=' · '+row.dmg_health+' HP';
      }
      for(const value of ['R'+row.round,seconds(row.time_s),row.side,player(row.player_id),row.weapon,place(row.place),detail])
        line.append(control('span',value??'—'));
      line.onclick=()=>{
        list.querySelector('[aria-pressed=true]')?.setAttribute('aria-pressed','false');
        line.setAttribute('aria-pressed','true');board.select(row);
        $('canvas').scrollIntoView({block:'nearest'});
      };
      list.append(line);
    }
  }
  function chartTip(i){
    const p=series[i];
    $('chartTip').textContent=p?seconds(p.s)+' · '+['CT','T'].map(k=>k+' '+formatNumber(p[k])+' (n='+p[k+'n']+')').join(' · '):'—';
  }
  function refresh(){
    if(!data)return;
    stop();ticks=null;
    if(layer==='playback'&&!$('round').value&&$('round').options.length>1)$('round').selectedIndex=1;
    const f=filter(),source=data[layer]||data.positions;
    const full=$('from').value===''&&$('to').value==='';
    $('fullRound').setAttribute('aria-pressed',full&&!!f.round);
    $('fullMatch').setAttribute('aria-pressed',full&&!f.round);
    $('fullMatch').disabled=layer==='playback';
    records=browse()?[]:source.filter(f.accept);
    regionControls(f);
    const rows=records.filter(located);
    $('invalid').hidden=f.valid;
    $('png').disabled=!rows.length;
    $('csv').disabled=!records.length;
    $('count').textContent=t('mapped')+' '+rows.length+' / '+records.length+
      (rows.length!==records.length?' · '+t('mapUnsure'):'')+(data.incomplete?' · '+t('unfinished')+' '+data.incomplete:'');
    $('origin').textContent=t(useGame()?'localMaps':isSample()?'mapDemoOnly':bg?'mapLocal':'mapFootprint');
    board.set({layer,rows:layer==='playback'?[]:rows,name:player,context:browse()?[]:data.positions.filter(p=>located(p)&&f.altitude(p)),extent:data.extent,
      labels:$('labels').checked,background:backing(),box:region,empty:t('mapEmpty')});
    describe(null);
    if(browse()){
      $('count').textContent=local?.main?[mapTitle(data.map,t),floor()?$('floor').selectedOptions[0].text:'','scale '+local.main.scale].filter(Boolean).join('  ·  '):t('radarLoading');
      $('list').replaceChildren();
      return;
    }
    series=f.valid?presence(data,f):[];
    chart($('chart'),series);
    if(layer==='playback'){
      const input=$('clock');
      const low=Math.ceil(f.from*4)/4;
      const high=Math.min(Math.floor(f.to*4)/4,(Math.ceil((data.rounds[f.round]||0)*4)-1)/4);
      input.min=low;input.max=Math.max(low,high);
      input.value=Math.max(low,Math.min(high,input.valueAsNumber));
      $('play').disabled=input.disabled=!f.valid||high<=low;
      ticks=new Map();
      for(const row of records){
        if(!ticks.has(row.time_s))ticks.set(row.time_s,[]);
        ticks.get(row.time_s).push(row);
      }
      seek();return;
    }
    stats();log();
    chartTip(Math.min(Math.max(20-Math.ceil(f.from),0),series.length-1));
  }
  function exportPNG(){
    const f=filter(),pic=control('canvas');pic.width=1480;pic.height=995;
    const c=pic.getContext('2d');
    c.fillStyle='#111c27';c.fillRect(0,0,1480,995);
    function write(s,x,y,n=23,color='#d8e7ef',limit=1360){
      c.font='600 '+n+'px "Segoe UI","Microsoft YaHei",sans-serif';c.fillStyle=color;
      c.fillText(s,x,y,limit);
    }
    write('CS2 Feature Builder    /    '+$('title').textContent,32,49,32,'#72edc1');
    const range=layer==='playback'?$('time').textContent:seconds(f.from)+' – '+seconds(Math.min(f.to,data.max));
    const filters=[f.round?'R'+f.round:t('anyRound'),f.side||t('anySide'),f.player?player(f.player):'',placeName(f.place)||t('anyLabel'),
      layer==='grenades'&&f.weapon?(f.weapon==='fire'?t('allFire'):t(f.weapon)):'',range,f.z?'Z '+f.low+' … '+f.high:'',region?$('coords').textContent:''];
    write(filters.filter(Boolean).join('   /   '),32,90);
    board.copyTo(c,26,116);
    write(useGame()?t('mapFootprint'):$('origin').textContent,1132,156,20,'#ffbe74',312);
    for(const [i,[label,value]] of summary(layer,records,t).entries()){
      write(label,1132,216+101*i,20,'#a4bbcb',315);
      write(value,1132,260+101*i,32,'#ffffff',315);
    }
    write(t('mapOcc'),1132,555,22,'#72edc1');
    write('CT',1132,594,21,'#79bbff');write('T',1190,594,21,'#ffb777');
    c.drawImage($('chart'),1120,614,344,141);
    const note=t('mapOccNote');
    let line='',baseline=773;
    c.font='16px "Segoe UI","Microsoft YaHei"';
    for(const ch of document.documentElement.lang==='en'?note.split(/(?<= )/):Array.from(note)){
      if(c.measureText(line+ch).width>282){write(line,1132,baseline,16,'#a4bbcb',310);line='';baseline+=22;}
      line+=ch;
    }
    write(line,1132,baseline,16,'#a4bbcb',310);
    write($('count').textContent,1132,913,19,'#b1c3d3',312);
    write($('note').textContent,33,968,21,'#a8c1d6');
    const filename='cs2-'+data.map+'-'+layer+'.png';
    pic.toBlob(blob=>{if(blob)download(blob,filename);});
  }
  function clearImage(){
    token++;bg?.image.close();bg=null;
    for(const key of ['image','ox','oy','scale'])$(key).value='';
    $('imageError').textContent='';
  }
  async function importImage(){
    const id=++token;
    const file=$('image').files[0],x=$('ox').valueAsNumber,y=$('oy').valueAsNumber,scale=$('scale').valueAsNumber;
    try{
      if(!file||file.size>12582912||!['image/png','image/jpeg','image/webp'].includes(file.type)||
        !(Math.abs(x)<=65536&&Math.abs(y)<=65536&&scale>=.01&&scale<=256))throw Error();
      const image=await createImageBitmap(file);
      if(id!==token){image.close();return;}
      if(image.width!==image.height||image.width>4096){image.close();throw Error();}
      bg?.image.close();bg={x,y,scale,image};
      $('imageError').textContent='';heading();refresh();
    }catch{if(id===token)$('imageError').textContent=t('mapBadImage');}
  }
  function init(){
    root.innerHTML=layout;
    board=radar($('canvas'),describe,setBox);
    $('draw').onclick=()=>arm(!drawing);
    $('clearbox').onclick=()=>setBox(null);
    $('base').onchange=()=>{heading();refresh();};
    $('floor').onchange=refresh;
    $('speed').onchange=()=>{if(timer){stop();toggle();}};
    $('at').oninput=()=>regionControls(filter());
    $('period').onchange=$('measure').onchange=()=>regionControls(filter());
    for(const key of ['fullRound','fullMatch'])$(key).onclick=()=>{
      $('from').value=$('to').value='';
      $('round').value=key==='fullMatch'?'':$('round').value||$('round').options[1]?.value||'';
      $('clock').value=0;
      refresh();
    };
    $('toTag').onclick=()=>{
      if(!region)return;
      const f=filter();
      regionControls(f);
      if($('toTag').disabled)return;
      stop();
      toTag({map:data.map,at:$('at').valueAsNumber,box:[...region,...range()],side:f.side,name:$('boxName').value.trim(),
        period:$('period').value,measure:$('measure').value,weapon:f.weapon});
    };
    $('clock').oninput=()=>{stop();seek();};
    $('play').onclick=toggle;
    $('full').onclick=()=>{
      stop();
      const chosen=$('place').value||data.focus;
      const series=presence(data,{from:0,to:Math.min(60,data.max),place:chosen,spatial:p=>!chosen||chosen===p.place});
      makeReport($('report'),data,isSample(),chosen,t,chart,series,seconds,median,formatNumber);
      $('dialog').showModal();
    };
    $('close').onclick=()=>$('dialog').close();
    $('saveReport').onclick=()=>{
      const filename='cs2-'+data.map+'-report.png';
      $('report').toBlob(blob=>{if(blob)download(blob,filename);});
    };
    $('fit').onclick=board.reset;
    $('minus').onclick=()=>board.magnify(.8);
    $('plus').onclick=()=>board.magnify(1.25);
    for(const k of [...filterKeys,'labels'])$(k).oninput=refresh;
    $('anon').onchange=()=>setup();
    $('reset').onclick=()=>{reset();refresh();};
    $('demo').onchange=()=>{
      reset();clearImage();shown=items[+$('demo').value];data=getData(shown.tactical);readLocal();setup();
    };
    $('apply').onclick=importImage;
    $('remove').onclick=()=>{clearImage();heading();refresh();};
    $('chart').onpointermove=e=>{
      const rect=$('chart').getBoundingClientRect();
      const i=Math.round(((e.clientX-rect.left)/rect.width*600-45)/525*(series.length-1));
      chartTip(Math.max(0,Math.min(series.length-1,i)));
    };
    $('png').onclick=()=>{stop();exportPNG();};
    $('csv').onclick=()=>{stop();download(reportCSV(records,data.map,layer,data.roster,$('anon').checked),'cs2-'+data.map+'-'+layer+'.csv');};
    for(const [key,mode] of [['fire','grenades'],['entry','routes'],['trade','opening']]){
      $(key).onclick=()=>{
        reset();layer=mode;
        if(key==='fire'){$('weapon').value='fire';$('from').value='5';$('to').value='20';}
        if(key==='entry'){$('side').value='CT';$('to').value='20';}
        heading();refresh();$('layers').scrollIntoView({block:'nearest'});
      };
    }
  }
  return {clear,request(value){pending=value;},show(results,files,known,busy){
    if(!results.length){
      clear();root.textContent=busy?t('mapWait'):t('emptyResult');return;
    }
    if(!board)init();
    if(!shown||!results.includes(shown)){
      items=results;shown=items.find(item=>item.id===pending?.id)||items[0];data=getData(shown.tactical);
      fileIds=items.map(item=>files.find(file=>known.get(file)===item.id)?.name||item.id);
      if(!isSample()&&browse())layer='heat';
      if(pending?.anon!==undefined)$('anon').checked=pending.anon;
      readLocal();
    }
    setup(pending);pending=null;
  }};
}
