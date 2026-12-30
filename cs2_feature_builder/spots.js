// Local game art is decoded in memory. The editor and tactical map use one transform.
import {radar} from './radar.js';
import {mapTitle,placeName} from './rounds.js';

export async function loadOverview(map,post){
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
        const lower=await decode('lower'),both=document.createElement('canvas');
        both.width=main.width;both.height=main.height;
        const ctx=both.getContext('2d');
        ctx.globalAlpha=.55;ctx.drawImage(lower,0,0,both.width,both.height);
        ctx.globalAlpha=1;ctx.drawImage(main,0,0);
        result.lower=make(lower,sites.filter(([site])=>map!=='de_nuke'||site==='B'));
        if(map==='de_nuke')result.main.sites=sites.filter(([site])=>site==='A');
        result.both=make(both,sites);
      }
      // Use a stable camera on both floors. Fit the opaque map, not the texture margins.
      const preview=document.createElement('canvas'),n=160;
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
  return result;
}

// Reference splits are a fallback for observed tracks. Installed metadata wins.
const reference={de_nuke:-495,de_train:-50,de_vertigo:11700};
export const splitFor=(map,overview)=>overview?.split??reference[map];
export function heightBand(level,split){
  if(!Number.isFinite(split))return [-65536,65536];
  if(level==='main')return [split,65536];
  if(level==='lower')return [-65536,split-0.000001];
  return [-65536,65536];
}
export function floorLabel(map,level,t){
  if(level==='both')return t('bothFloors');
  if(level==='custom')return t('keepHeight');
  return t(level==='main'?'upper':'lower')+(map==='de_nuke'?' · '+(level==='main'?'A':'B'):'');
}
export function pointBox(x,y,width=192){
  const half=width/2;
  const box=[x-half,x+half,y-half,y+half].map(n=>Math.max(-65536,Math.min(65536,Math.round(n))));
  return box[0]<box[1]&&box[2]<box[3]?box:null;
}
export const spotWords={
  pickSpot:['Choose on map','在地图上选点'],spotEdit:['Edit on map','在地图上调整'],
  spotIntro:['Choose a floor and click or drag on the map. Height is filled automatically.','选楼层，再单击或拖框。楼层高度自动填写。'],
  spotStart:['Click for a small square or drag a rectangle. Scroll to zoom.','点一下选小范围，拖动可画任意矩形。滚轮缩放。'],
  spotPan:['Pan','拖动地图'],spotDraw:['Select','选点 / 框选'],spotApply:['Use this area','使用这个位置'],
  spotCancel:['Cancel','取消'],spotReset:['Reset view','恢复全图'],spotSize:['Click size','单击范围'],
  spotSmall:['Small','小'],spotMedium:['Medium','中'],spotLarge:['Large','大'],
  spotSelected:['Selected','已选位置'],spotWaiting:['Choose a spot on the map','请在地图上选一个位置'],
  spotChanged:['Replaces only this location filter. Run preview to update the table.','只替换当前的位置条件，其他设置不变。选好后请点「运行预览」。'],
  spotGame:['Installed CS2 radar · check the demo map version.','本机 CS2 雷达，请核对地图版本。'],
  spotSample:['No demo selected. The fictional demo positions do not correspond to the game radar.','未选录像。示例坐标是虚构的，请载入真实录像验证选区。'],
  spotObserved:['No local radar. The outline uses available observations, not walls.','未找到本机雷达。轮廓来自当前观测点，不能代表墙体。'],
  spotFiction:['Synthetic positions for practice only.','合成位置示例，仅用于练习。'],
  spotNone:['No local radar or observations. Select a demo and preview positions, or use a game label.','暂无本机雷达或观测点。请选择录像并预览站位，也可直接用游戏标签。'],
  spotNoFloor:['No observed points on this floor. Try another floor.','这层没有可用观测点，请切换楼层。'],
  spotFallback:['Using reference floor heights. Check the map version.','当前使用参考楼层高度，请核对地图版本。'],
  spotPreview:['Zoom to','放大查看'],spotCenter:['Selected area','已选区域'],
  keepHeight:['Keep current height','保留原高度'],
  spotAdvanced:['Coordinates (optional)','查看或微调坐标（可选）'],
  spotDetails:['View coordinates','查看坐标'],
  spotThrow:['Filters the thrower’s position at release, regardless of landing point.','按出手位置筛选，落点不限。'],
  spotVisit:['Shows stays within the selected area.','统计选手在选区内的停留。'],
  spotWithin:['Selection uses the actor’s position.','按行动者所在的位置筛选。'],
  spotClear:['Clear area','取消选区'],
  spotLocate:['Zoom to an observed place…','跳转到这层的观测地点…'],
  spotSampleData:['First demo · sampled labels help you navigate. Click to select.','首份录像的地名采样仅供定位，跳转后请点选。'],
};

// Use a real position in the busiest cell rather than an average between rooms.
function landmarks(points){
  const groups=new Map();
  for(const p of points){
    if(!p.place)continue;
    if(!groups.has(p.place))groups.set(p.place,new Map());
    const cells=groups.get(p.place),key=Math.floor(p.x/256)+'/'+Math.floor(p.y/256);
    if(!cells.has(key))cells.set(key,{point:p,hits:0});
    cells.get(key).hits++;
  }
  return [...groups].map(([label,cells])=>[label,[...cells.values()].sort((a,b)=>b.hits-a.hits)[0].point])
    .sort(([a],[b])=>a.localeCompare(b));
}

function initialLevel(obj,split,map){
  const old=obj.box?.slice(-2);
  if(old&&old.every(Number.isFinite)&&old[0]<old[1]){
    for(const key of ['both','main','lower']){
      if(heightBand(key,split).every((v,i)=>old[i]===v))return key;
    }
    return 'custom';
  }
  if(!Number.isFinite(split))return 'both';
  return map==='de_nuke'&&obj.place==='BombsiteB'?'lower':'main';
}

// The dialog edits a draft. It never modifies the original rule on cancel or Escape.
export async function pickSpot({map,title,obj,points,synthetic,t,post,apply}){
  const modal=document.createElement('dialog');
  modal.id='spotDialog';
  modal.setAttribute('aria-labelledby','spotTitle');
  modal.innerHTML=`
    <div class="row heading"><h2 id="spotTitle"></h2><button class="push" id="spotCancel" data-key="spotCancel"></button></div>
    <div class="spotLayout">
      <section>
        <div class="row spotTools">
          <button id="spotDraw" data-key="spotDraw"></button><button id="spotPan" data-key="spotPan"></button>
          <button id="spotMinus" class="push">−</button><button id="spotPlus">＋</button><button id="spotReset" data-key="spotReset"></button>
        </div>
        <canvas id="spotMap" hidden></canvas>
        <p id="spotLoading" role="status"></p>
        <p id="spotSource"></p>
      </section>
      <aside>
        <div id="spotLevels"><h2 data-key="floor"></h2><div class="row" id="spotFloors"></div></div>
        <div id="spotJump" class="row"></div>
        <div id="spotPlaces" hidden><select id="spotLocate"></select><p data-key="spotSampleData"></p></div>
        <p data-key="spotStart"></p>
        <label><span data-key="spotSize"></span><select id="spotSize">
          <option value="96" data-key="spotSmall"></option><option value="192" selected data-key="spotMedium"></option><option value="384" data-key="spotLarge"></option>
        </select></label>
        <label><span data-key="zoneName"></span><input id="spotName" maxlength="40"></label>
        <div id="spotChoice" role="status"></div>
        <details id="spotDetails" hidden><summary data-key="spotDetails"></summary><code id="spotCoords"></code></details>
        <p data-key="spotChanged"></p>
        <button id="spotApply" class="primary" data-key="spotApply" disabled></button>
      </aside>
    </div>`;
  document.body.append(modal);
  const el=id=>modal.querySelector('#spot'+id);
  for(const node of modal.querySelectorAll('[data-key]'))node.textContent=t(node.dataset.key);
  el('Title').textContent=[mapTitle(map,t),title,t('pickSpot')].filter(Boolean).join(' · ');
  el('Map').setAttribute('aria-label',t('pickSpot'));
  el('Name').value=obj.box_name||'';
  el('Loading').textContent=t('radarLoading');
  el('Cancel').onclick=()=>modal.close();
  let board;
  modal.onclose=()=>{board?.set(null);modal.remove();};
  modal.showModal();
  const local=await loadOverview(map,post);
  if(!modal.open)return;
  const split=splitFor(map,local);
  const levels=Number.isFinite(split)?['main','lower','both']:['both'];
  let level=initialLevel(obj,split,map);
  if(level==='custom')levels.push(level);
  let box=obj.box?.every(Number.isFinite)&&obj.box[0]<obj.box[1]&&obj.box[2]<obj.box[3]?obj.box.slice(0,4):null;
  let center=null,lastLevel;
  const band=()=>level==='custom'?obj.box.slice(-2):heightBand(level,split);
  const all=local.main&&synthetic?[]:points;
  if(!local.main&&!obj.box&&all.length&&!all.some(p=>p.z>=band()[0]&&p.z<=band()[1]))level='both';
  const mode=select=>{
    board.selectBox(select);
    el('Draw').setAttribute('aria-pressed',select);
    el('Pan').setAttribute('aria-pressed',!select);
  };
  const pick=(next,at=null)=>{box=next;center=at;render();};
  const click=(x,y)=>pick(pointBox(x,y,+el('Size').value),[x,y]);
  board=radar(el('Map'),()=>{},next=>pick(next),click);
  mode(true);
  function button(parent,id,text,fn){
    const b=document.createElement('button');
    b.id='spot'+id;b.textContent=text;b.onclick=fn;parent.append(b);
    return b;
  }
  el('Levels').hidden=levels.length===1;
  for(const key of levels){
    button(el('Floors'),'-'+key,floorLabel(map,key,t),()=>{level=key;render();});
  }
  function render(){
    const [lo,hi]=band();
    const bg=local[level]||local.both||local.main;
    const visible=all.filter(p=>p.z>=lo&&p.z<=hi);
    const loaded=Boolean(bg||visible.length);
    if(lastLevel!==level){
      lastLevel=level;
      const places=landmarks(visible),select=el('Locate');
      el('Places').hidden=!places.length;
      select.setAttribute('aria-label',t('spotLocate'));
      select.replaceChildren(new Option(t('spotLocate'),''),...places.map(([name])=>new Option(placeName(name),name)));
      select.onchange=()=>{
        const target=places.find(([name])=>name===select.value);
        if(target)board.center(target[1]);
        select.value='';
        mode(true);
      };
    }
    for(const key of ['Draw','Pan','Minus','Plus','Reset','Size'])el(key).disabled=!loaded;
    for(const key of levels)el('-'+key).setAttribute('aria-pressed',key===level);
    el('Loading').hidden=loaded;
    el('Loading').textContent=t(all.length?'spotNoFloor':'spotNone');
    el('Map').hidden=!loaded;
    const notes=[t(bg?'spotGame':synthetic?'spotFiction':'spotObserved')];
    if(bg&&synthetic)notes.push(t('spotSample'));
    if(!Number.isFinite(local.split)&&Number.isFinite(split))notes.push(t('spotFallback'));
    el('Source').textContent=notes.join(' ');
    const jumps=el('Jump');
    jumps.replaceChildren();
    for(const [site,x,y] of bg?.sites||[]){
      button(jumps,'Zoom'+site,t('spotPreview')+' '+site,()=>board.center({x:bg.x+x*1024*bg.scale,y:bg.y-y*1024*bg.scale}));
    }
    if(box&&loaded)button(jumps,'ZoomBox',t('spotCenter'),()=>board.center({x:(box[0]+box[1])/2,y:(box[2]+box[3])/2}));
    jumps.hidden=!jumps.childElementCount;
    if(loaded)board.set({layer:'atlas',extent:all,rows:[],context:visible,labels:true,box,background:bg});
    else board.set(null);
    el('Apply').disabled=!box||!loaded;
    el('Details').hidden=!box;
    if(box)el('Coords').textContent='X '+box[0]+' … '+box[1]+'\nY '+box[2]+' … '+box[3]+'\nZ '+lo+' … '+hi;
    el('Choice').textContent=box?[t('spotSelected'),levels.length>1&&floorLabel(map,level,t),box[1]-box[0]+' × '+(box[3]-box[2])].filter(Boolean).join(' · '):t('spotWaiting');
  }
  el('Draw').onclick=()=>mode(true);
  el('Pan').onclick=()=>mode(false);
  el('Plus').onclick=()=>board.magnify(1.4);
  el('Minus').onclick=()=>board.magnify(1/1.4);
  el('Reset').onclick=board.reset;
  el('Size').onchange=()=>{if(center)click(...center);mode(true);};
  el('Apply').onclick=()=>{
    if(!box||el('Apply').disabled)return;
    const name=el('Name').value.trim();
    modal.close();
    apply([...box,...band()],name,level);
  };
  render();
}
