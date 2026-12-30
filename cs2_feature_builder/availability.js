// Explain the existing cutoff split without changing the exported schema.
const tr=(en,zh)=>document.documentElement.lang==='zh-CN'?zh:en;
const sec=n=>tr(n+' s','第 '+n+' 秒');
const fmt=n=>String(+n.toFixed(5));

export function tabLabel(key,cutoff,t){
  if(cutoff==null)return t(key);
  const s=sec(cutoff);
  return ({
    features:tr('Known by '+s,'截至 '+cutoff+' 秒已知'),
    later:tr('Known after '+s,cutoff+' 秒后才知道'),
    timing:tr('When & why','何时知道 / 为何留空'),
    outcomes:tr('Duration & winner','时长与胜方')
  })[key]||t(key);
}

export function cutoffText(cutoff,dataset=false){
  if(cutoff==null)return tr('Enter a cutoff in seconds.','请填写预测截止秒数。');
  if(dataset)return tr('Predict at '+sec(cutoff)+' after freeze end. Keep only rounds still live then and input values known by that time.',
    '假设在冻结结束后'+sec(cutoff)+'做预测。只保留此时仍在进行的回合，模型输入只使用已经知道的值。');
  return tr('At '+sec(cutoff)+' after freeze end, what could you already know? This time sorts the results. It does not shorten your rules.',
    '假设你在冻结结束后'+sec(cutoff)+'做预测，此时能知道什么？这个时间只决定结果放在哪张表，不会截短统计区间。');
}

export function resultText(key,cutoff){
  const s=cutoff==null?'…':cutoff;
  return ({
    features:tr('Features · Values known by '+s+' s, including that instant. 0 is a measured result. Click a cell to see why it is filled or blank.',
      '特征是你定义的统计值。这里显示到第 '+s+' 秒（含）已经知道的值。0 表示结果确实为零。点任意统计值或横线查看原因。'),
    later:tr('Later · Values first known after '+s+' s. Use for review only. Click a cell to see its timing.',
      '这些值在第 '+s+' 秒之后才确定，只供事后复盘。点单元格查看具体时间。'),
    timing:tr('Availability · One row per field per round. The time is when a result or its absence became known. An empty time means it could not be established.',
      '每小局、每个字段各一行。时间从冻结结束起算，表示何时能确定结果或确认它无法取得。时间留空表示无法判定。'),
    outcomes:tr('The recorded end time and winning side are outcomes. Keep them separate from the information available during play.',
      '每小局结束后才能确认的回合时长和胜方。训练时把胜方作为要预测的答案，与当时已知的数据分开。')
  })[key]||'';
}

export function timingStatus(code,t){
  return ({
    ok:tr('Known by cutoff','截止时已知'),later:tr('Known later','截止后才知道'),
    ended:tr('Round ended before observation','未到统计时刻，回合已结束'),
    incomplete:tr('No confirmed round end','没有确认的回合结束记录'),
    no_event:tr('No qualifying event','没有符合条件的事件'),
    unknown:tr('Insufficient data','现有数据无法判定'),
    missing_input:tr('A formula input is missing','公式引用的值缺失')
  })[code]||t(code);
}

export function timingHeader(key){
  return ({
    demo:tr('Demo','录像'),map:tr('Map','地图'),round:tr('Round','回合'),field:tr('Field','字段'),
    available_s:tr('Determined at (s)','确定时间（秒）'),status:tr('Result or reason','状态或留空原因'),
    end_s:tr('Duration (s)','回合时长（秒）'),winner:tr('Winner','胜方')
  })[key]||key;
}

export function cellInfo(time,cutoff,table,t){
  const {round,field,status,available_s:at}=time;
  const start=tr('Round '+round,'第 '+round+' 局')+' · '+field+' · ';
  const when=at==null?'':sec(fmt(at));
  if(!['ok','later'].includes(status)){
    return start+(when?when+' · ':'')+timingStatus(status,t)+tr('. No value in either table.','。两张表都留空。');
  }
  const late=status==='later';
  const reason=late?
    tr('First known at '+when+', after the '+cutoff+' s cutoff.','到'+when+'才知道，晚于 '+cutoff+' 秒的预测截止时间。'):
    tr('Known at '+when+', by the '+cutoff+' s cutoff.','在'+when+'已知，未超过 '+cutoff+' 秒的预测截止时间。');
  const dest=late?'later':'features';
  return start+reason+(table===dest?'':tr(' See “'+tabLabel(dest,cutoff,t)+'”.','请看「'+tabLabel(dest,cutoff,t)+'」。'));
}
