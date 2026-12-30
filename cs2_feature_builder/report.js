import {radar,located} from './radar.js';
import {placeName,mapTitle} from './rounds.js';

export const reportWords={
  mapResetFile:['Clear the selected files and load the synthetic map?','清除已选录像，切换到合成地图样例？'],
  fullReport:['Match report','整场报告'],
  fullScope:['Uses all confirmed rounds in this demo. Only the selected place changes the presence chart. No names or imported images.','使用当前录像所有已确认回合。仅人数走势跟随所选地点。报告不含昵称或导入的底图。'],
  fullSave:['Save report PNG','保存报告 PNG'],
  fullClose:['Close','关闭'],
  fullTitle:['Tactical review','战术复盘'],
  fullMovement:['Living player positions','存活站位热力'],
  fullContact:['First enemy damage','首次敌我伤害'],
  fullContactHint:['Median time after freeze','冻结结束后时间中位数'],
  fullThrow:['Fire grenades · 5–20 s','开局 5–20 秒投火'],
  fullEffect:['Confirmed effects','已确认生效点'],
  fullTrade:['Opening trades · 5 s','首杀后 5 秒补枪率'],
  fullCount:['Confirmed rounds','已确认回合'],
  fullKnown:['Known openings','可判定首杀回合'],
  fullRaw:['samples at 0.25 s intervals','个位置采样点，间隔 0.25 秒'],
  fullAreas:['Most common release positions','最常见投火出手位置'],
  fullPresence:['Living players · mean by second','每秒平均存活人数'],
  fullSides:['n = observed rounds for each side. Gaps are unknown.','n 为各阵营当秒可观测的回合数，缺失处断线。'],
  fullClue:['Place labels can lag. The heatmap shows observed positions only.','游戏区域标签可能滞后，热力图只表示实际观测到的位置。']
};

export function makeReport(pic,data,sample,place,t,chart,series,seconds,median,format){
  const canvas=()=>document.createElement('canvas');
  pic.width=1600;pic.height=1090;
  const c=pic.getContext('2d');
  const mint='#76efc5',muted='#9dafc5',white='#edf5fb',blue='#83c6ff',gold='#ffb871';
  const text=(v,x,y,n=22,color=white,width=1500,weight=550)=>{
    c.fillStyle=color;c.font=weight+' '+n+'px "Segoe UI","Microsoft YaHei",sans-serif';
    c.fillText(String(v),x,y,width);
  };
  function rect(x,y,w,h,color,r=14){
    c.beginPath();c.roundRect(x,y,w,h,r);c.fillStyle=color;c.fill();
  }
  const count=Object.keys(data.rounds).length;
  const known=data.opening.filter(p=>p.traded!=null);
  const wins=known.filter(p=>p.traded===1).length;
  const fire=data.grenades.filter(p=>['fire','molotov','incgrenade'].includes(p.weapon)&&p.time_s>=5&&p.time_s<=20);
  const matched=fire.filter(p=>p.effect_status==='matched'&&Number.isFinite(p.effect_x)&&Number.isFinite(p.effect_y)).length;
  const areas=new Map();
  for(const p of fire)areas.set(p.place,(areas.get(p.place)||0)+1);
  const hits=data.contact.map(p=>p.time_s);
  const title=mapTitle(data.map,t);
  rect(0,0,pic.width,pic.height,'#0c141e',0);
  text('CS2  /  FEATURE BUILDER',46,48,20,mint,560,750);
  text(title+'   /   '+t('fullTitle'),44,108,47,white,940,750);
  c.textAlign='right';
  text(sample?t('mapDemoOnly'):t('mapFootprint'),1550,53,23,gold,550);
  text(t('fullCount')+'  '+count,1550,101,25,white);
  c.textAlign='left';
  const stats=[
    [t('fullContact'),seconds(median(hits)),t('fullContactHint')+'   ·   n = '+hits.length,blue],
    [t('fullThrow'),fire.length,t('fullEffect')+'   '+matched+' / '+fire.length,gold],
    [t('fullTrade'),known.length?format(100*wins/known.length)+'%':'—',t('fullKnown')+'   '+wins+' / '+known.length,mint]
  ];
  for(const [i,[label,value,note,col]] of stats.entries()){
    const x=44+i*511;
    rect(x,143,490,172,'#182532');
    text(label,x+25,181,24,white,438);
    text(value,x+23,248,54,col,436,750);
    text(note,x+25,289,21,muted,440);
  }
  rect(44,338,812,668,'#14212c');
  const board=canvas(),pos=data.positions.filter(located);
  radar(board,()=>{}).set({extent:data.extent,rows:pos,context:pos,layer:'heat',labels:true,empty:t('mapEmpty')});
  text(t('fullMovement'),66,384,26,white,345);
  c.textAlign='right';
  text(pos.length+' '+t('fullRaw'),833,384,19,muted,409);
  c.textAlign='left';c.drawImage(board,62,405,776,582);
  rect(877,338,679,668,'#14212c');
  text((place?placeName(place):t('anyLabel'))+'  /  '+t('fullPresence'),903,384,25,white,628);
  const curve=canvas();curve.width=600;curve.height=245;chart(curve,series);
  c.drawImage(curve,901,406,630,257);
  const at=series.find(p=>p.s===20);
  text('20 s',905,707,23,white);
  for(const [i,side] of ['CT','T'].entries()){
    text(side+'   '+format(at?.[side])+'   (n='+(at?.[side+'n']||0)+')',1014+i*264,707,23,i?gold:blue,244);
  }
  text(t('fullSides'),905,745,19,muted,620);
  text(t('fullAreas'),905,805,25,white,610);
  if(!fire.length)text('—',905,865);
  for(const [i,[k,num]] of [...areas].sort((a,b)=>b[1]-a[1]).slice(0,3).entries()){
    const y=836+50*i;
    rect(905,y,620,38,'#0e1924',5);
    rect(905,y,Math.max(2,620*num/fire.length),38,'#345248',5);
    text(placeName(k)||t('mapUnknown'),918,y+26,20,white,411);
    c.textAlign='right';text(num+'   ·   '+format(num/fire.length*100)+'%',1505,y+26,20,mint,160);c.textAlign='left';
  }
  text(t('fullClue'),46,1057,20,muted,1190);
  text('CS2 FEATURE BUILDER',1328,1057,19,mint,230);
}
