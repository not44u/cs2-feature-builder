// World space has positive Y pointing up. Every overlay uses one isotropic transform.
import {placeName} from './rounds.js';

const W=1080, H=810, ct='#77c0ff', tt='#ffb56a', mint='#76efc5';
const sideColor=s=>s==='CT'?ct:s==='T'?tt:'#cbd4dc';
export const located=p=>Number.isFinite(p.x)&&Number.isFinite(p.y);
const circle=(c,x,y,r,fill,stroke)=>{
  c.beginPath();c.arc(x,y,r,0,2*Math.PI);
  if(fill){c.fillStyle=fill;c.fill();}
  if(stroke){c.strokeStyle=stroke;c.lineWidth=2;c.stroke();}
};
function line(c,x,y,u,v,color,width=2) {
  c.strokeStyle=color;c.lineWidth=width;
  c.beginPath();c.moveTo(x,y);c.lineTo(u,v);c.stroke();
}
function bounds(points) {
  let lo=Infinity,left=Infinity,hi=-Infinity,right=-Infinity;
  for(const p of points)if(located(p)){
    left=Math.min(left,p.x);right=Math.max(right,p.x);
    lo=Math.min(lo,p.y);hi=Math.max(hi,p.y);
  }
  if(!Number.isFinite(lo))return [0,0,.1];
  return [(left+right)/2,(lo+hi)/2,Math.min((W-152)/Math.max(600,right-left),(H-140)/Math.max(600,hi-lo))];
}

// Construct an observation backdrop, independent of round, side and time filters.
function footprint(c,points,project,scale,labels) {
  const bins=new Map(),names=new Map(),step=Math.max(6,Math.min(22,scale*50));
  for(const p of points){
    const [x,y]=project(p);
    if(x< -30||y< -30||x>W+30||y>H+30)continue;
    const a=Math.round(x/step),b=Math.round(y/step),k=a+'|'+b;
    if(!bins.has(k))bins.set(k,[a*step,b*step]);
    if(!p.place)continue;
    if(!names.has(p.place))names.set(p.place,{count:0,cells:new Map()});
    const record=names.get(p.place),cell=Math.floor(x/68)+'|'+Math.floor(y/68);
    record.count++;
    if(!record.cells.has(cell))record.cells.set(cell,{hits:0,x:0,y:0});
    const item=record.cells.get(cell);
    item.hits++;item.x+=x;item.y+=y;
  }
  for(const [expand,color] of [[4,'#385260'],[2,'#213745']]){
    c.fillStyle=color;
    for(const [x,y] of bins.values())c.fillRect(x-step-expand,y-step-expand,2*(step+expand),2*(step+expand));
  }
  if(labels){
    for(const [name,record] of [...names].sort((a,b)=>b[1].count-a[1].count)){
      let best=null;
      for(const cell of record.cells.values())if(!best||cell.hits>best.hits)best=cell;
      labels.push([placeName(name),best.x/best.hits,best.y/best.hits]);
    }
  }
}

function heat(c,rows,project) {
  // Accumulate in floating point before normalization. Dense sites must not clip to one color.
  const grid=document.createElement('canvas'),w=grid.width=W/3,h=grid.height=H/3;
  const g=grid.getContext('2d'),bins=new Map(),density=new Float32Array(w*h);
  for(const p of rows){
    const [x,y]=project(p);
    if(x< -21||y< -21||x>W+21||y>H+21)continue;
    const a=Math.round(x/3),b=Math.round(y/3),key=a+'|'+b;
    const cell=bins.get(key)||{a,b,n:0};
    cell.n++;bins.set(key,cell);
  }
  let peak=0;
  const weights=Array.from({length:50},(_,d)=>Math.exp(-d/11));
  for(const {a,b,n} of bins.values()){
    for(let i=Math.max(-7,-a);i<=7&&a+i<w;i++)for(let j=Math.max(-7,-b);j<=7&&b+j<h;j++){
      const d=i*i+j*j;
      if(d<=49)peak=Math.max(peak,density[(j+b)*w+i+a]+=weights[d]*n);
    }
  }
  if(!peak)return;
  const paint=g.createImageData(w,h),px=paint.data;
  const palette=[[31,97,162],[35,172,213],[45,224,168],[253,211,83],[255,83,56]];
  for(let i=0;i<density.length;i++){
    if(!density[i])continue;
    const v=Math.min(3.999,4*Math.pow(density[i]/peak,.38)),a=Math.floor(v);
    for(let j=0;j<3;j++)px[4*i+j]=palette[a][j]*(1-v+a)+palette[a+1][j]*(v-a);
    px[4*i+3]=Math.min(245,174*v);
  }
  g.putImageData(paint,0,0);c.drawImage(grid,0,0,W,H);
}
function overlayNames(c,labels) {
  c.font='600 17px "Segoe UI","Microsoft YaHei",sans-serif';
  c.textAlign='center';c.textBaseline='middle';
  const used=[];
  for(const [text,x,y] of labels){
    const w=c.measureText(text).width+14;
    const cx=Math.min(W-w/2-12,Math.max(w/2+12,x)),cy=y-28;
    if(cy<50||cy>H-38||used.some(([a,b,s])=>Math.abs(cx-a)<(w+s)/2+6&&Math.abs(cy-b)<31))continue;
    used.push([cx,cy,w]);
    c.beginPath();c.roundRect(cx-w/2,cy-14,w,28,6);
    c.fillStyle='#0c1520da';c.fill();c.fillStyle='#c5dce8';c.fillText(text,cx,cy);
  }
}

export function radar(canvas,describe){
  canvas.width=W;canvas.height=H;
  const c=canvas.getContext('2d');
  let cache=null;
  let zoom=1, panX=0,panY=0, data, drag, points=[],picked=null,project,inverse,frame=0;
  const coords=e=>{
    const rect=canvas.getBoundingClientRect();
    return [(e.clientX-rect.left)*W/rect.width,(e.clientY-rect.top)*H/rect.height];
  };
  function draw(){
    if(!data)return;
    const {rows,context,layer,labels,background,fit}=data;
    const [cx,cy,base]=fit,scale=base*zoom;
    project=p=>[W/2+(p.x-cx)*scale+panX,H/2-(p.y-cy)*scale+panY];
    inverse=(x,y)=>[cx+(x-W/2-panX)/scale,cy-(y-H/2-panY)/scale];
    if(cache&&cache.zoom===zoom&&cache.panX===panX&&cache.panY===panY){
      c.drawImage(cache.image,0,0);
      renderPoints(rows,layer,cache.names,labels);
      return;
    }
    c.fillStyle='#0c141e';c.fillRect(0,0,W,H);
    const names=[];
    footprint(c,context,project,scale,names);
    if(background){
      const [x,y]=project(background),size=1024*background.scale*scale;
      c.globalAlpha=.75;c.drawImage(background.image,x,y,size,size);c.globalAlpha=1;
    }
    const step=[10,20,50,100,200,500,1000,2000,5000,10000].find(k=>k*scale>=100)||20000;
    const [ox,oy]=project({x:0,y:0}),span=step*scale;
    for(let x=ox%span;x<W;x+=span)line(c,x,0,x,H,'#92c5e118',1);
    for(let y=oy%span;y<H;y+=span)line(c,0,y,W,y,'#92c5e118',1);
    c.textBaseline='middle';c.textAlign='left';c.font='18px Consolas,monospace';
    c.fillStyle='#c0d6e4';c.fillText('Y ↑',21,28);c.fillText('X →',W-62,H-27);
    const bar=span>225?step/2:step;
    line(c,23,H-25,23+bar*scale,H-25,'#adbfce',2);
    for(const x of [23,23+bar*scale])line(c,x,H-32,x,H-20,'#adbfce');
    c.fillText(String(bar),24,H-46);
    const image=document.createElement('canvas');image.width=W;image.height=H;
    image.getContext('2d').drawImage(canvas,0,0);
    cache={image,names,zoom,panX,panY};
    renderPoints(rows,layer,names,labels);
  }
  function renderPoints(rows,layer,names,labels){
    points=[];
    if(layer==='playback'&&labels)overlayNames(c,names);
    if(layer==='heat')heat(c,rows,project);
    const last=new Map();
    for(const p of rows){
      const [x,y]=project(p),col=sideColor(p.side);
      if(x>=0&&y>=0&&x<=W&&y<=H)points.push([x,y,p]);
      if(layer==='heat')continue;
      if(layer==='playback'){
        circle(c,x,y,10,col,'#07141f');
        const label=data.name(p.player_id);
        c.font='bold 17px "Segoe UI",sans-serif';c.textAlign='center';c.textBaseline='middle';
        c.lineWidth=5;c.strokeStyle='#07141f';c.strokeText(label,x,y+22,150);
        c.fillStyle=col;c.fillText(label,x,y+22,150);
        continue;
      }
      if(layer==='routes'){
        const key=p.round+'|'+p.player_id;
        const prev=last.get(key);
        if(prev&&p.time_s-prev.t===.25)line(c,prev.x,prev.y,x,y,col+'a5',3);
        else circle(c,x,y,4,'#0e1823',col);
        last.set(key,{x,y,t:p.time_s,col});
        continue;
      }
      const other=layer==='grenades'?'effect_':'victim_';
      if(Number.isFinite(p[other+'x'])&&Number.isFinite(p[other+'y'])&&
          (layer!=='grenades'||p.effect_status==='matched')){
        const [a,b]=project({x:p[other+'x'],y:p[other+'y']});
        c.setLineDash([7,5]);line(c,x,y,a,b,col+'aa',2.3);c.setLineDash([]);
        circle(c,a,b,8,'#111922',layer==='grenades'?mint:sideColor(p.victim_side));
        points.push([a,b,p,true]);
      }
      circle(c,x,y,7.5,col,'#0b131c');
    }
    for(const {x,y,col} of last.values())circle(c,x,y,7,col,'#0a121a');
    if(labels&&layer!=='playback')overlayNames(c,names);
    if(picked){
      for(const [x,y,row] of points)if(row===picked)circle(c,x,y,15,'#ffffff18','#fff');
    }
    if(!rows.length){
      c.fillStyle='#101a26eb';c.fillRect(0,H/2-36,W,72);
      c.fillStyle='#d1e1eb';c.textAlign='center';c.font='23px "Segoe UI","Microsoft YaHei"';
      c.fillText(data.empty,W/2,H/2);
    }
  }
  function schedule(){cancelAnimationFrame(frame);frame=requestAnimationFrame(draw);}
  function reset(){zoom=1;panX=panY=0;draw();}
  function magnify(factor,x=W/2,y=H/2){
    const z=Math.max(.65,Math.min(10,zoom*factor)),r=z/zoom;
    panX=(panX-x+W/2)*r+x-W/2;panY=(panY-y+H/2)*r+y-H/2;
    zoom=z;schedule();
  }
  canvas.onwheel=e=>{e.preventDefault();magnify(e.deltaY>0?.83:1.2,...coords(e));};
  canvas.onpointerdown=e=>{
    if(!e.isPrimary||e.button!==0)return;
    drag=[...coords(e),panX,panY];canvas.setPointerCapture(e.pointerId);
  };
  canvas.onlostpointercapture=()=>{drag=null;};
  canvas.onpointermove=e=>{
    if(!data)return;
    const [x,y]=coords(e);
    if(drag){panX=drag[2]+x-drag[0];panY=drag[3]+y-drag[1];schedule();return;}
    let best=20**2,hit;
    for(const point of points){
      const distance=(point[0]-x)**2+(point[1]-y)**2;
      if(distance<best){best=distance;hit=point;}
    }
    describe(hit?.[2],hit?.[3],inverse(x,y));
  };
  canvas.onpointerleave=()=>describe(picked);
  return {
    update(rows){if(data){picked=null;data.rows=rows;draw();}},
    set(next){
      cache=null;
      picked=null;
      if(!next){data=null;points=[];cancelAnimationFrame(frame);return;}
      const fit=bounds(next.extent);
      const resetView=data?.extent!==next.extent;
      data={...next,fit};
      if(resetView)reset();else draw();
    },
    select(row){picked=row;draw();describe(row);},
    reset,magnify
  };
}
