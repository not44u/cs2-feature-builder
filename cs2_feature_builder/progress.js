// Six milestones per demo. Only the local file transfer reports a byte percentage.
const $ = id => document.getElementById(id);
const steps = 6;
const phases = {
  validating:1, checking:1, reading:1,
  fingerprint:2, waiting:2, cache:2,
  timeline:3, coach_bomb:4, coach_movement:4, coach_damage:4, coach_kills:4, coach_grenades:4,
  snapshots:4, trades:4, extracting:4, payments:4, projectiles:4, releasePositions:4, roster:4, indexPlaces:4,
  verify:5, saving:5, building:6
};
export const progressLabels = {
  coach_bomb:['Reading bomb actions','正在读取雷包事件'],coach_movement:['Sampling live positions every 0.25 s','正在每 0.25 秒采样存活选手位置'],
  coach_damage:['Reading damage events','正在读取伤害事件'],coach_kills:['Reading kills','正在读取击杀事件'],coach_grenades:['Reading grenade throws','正在读取道具出手事件'],
  indexPlaces:['Collecting place labels across the demo (first run)','正在汇总整份录像的区域标签（首次读取）'],
  roster:['Reading player nicknames','正在读取队员昵称'],
  timeSpent:['Elapsed','已用时间'], dismiss:['Dismiss','收起'],processing:['Demo','当前录像'], step:['Step','步骤'],
  validating:['Checking template','正在检查模板'],checking:['Checking saved data','正在检查已有数据'],
  reading:['Reading local file','正在读取本地文件'],fingerprint:['Identifying demo','正在校验录像文件'],
  waiting:['Waiting for another local task','等待本机其他解析任务完成'],cache:['Checking local cache','正在检查本地缓存'],
  timeline:['Identifying live rounds','正在识别正式回合'],snapshots:['Reading player snapshots','正在提取选手快照'],
  trades:['Reading kills and trades','正在提取击杀与补枪'],extracting:['Extracting','正在提取'],
  projectiles:['Locating projectile spawns','正在从道具轨迹定位出手时刻'],
  releasePositions:['Reading thrower positions','正在读取投掷者出手位置'],
  payments:['Checking cash changes','正在核对现金变化'],tickCount:['time points','个时间点'],
  verify:['Verifying demo contents','正在复核录像完整性'],saving:['Saving local cache','正在保存本地缓存'],
  building:['Building preview','正在生成预览'],nativeHint:['Large demos can take longer here','大文件在此步骤可能需要较长时间'],
  complete:['Complete','解析完成'],partial:['Partially complete','部分完成'],failedRun:['Could not finish','解析未完成'],
  succeeded:['succeeded','份成功'],failedCount:['failed','份失败'],
  lostStream:['Incomplete reply from local server. Check that the console is open.','本地服务响应中断，请检查控制台是否仍在运行。']
};

export function progressPanel(t) {
  const panel=$('parsePanel'), bar=$('parseProgress');
  let batch, timer;
  const clock=()=>{
    const seconds=Math.floor((performance.now()-batch.start)/1000);
    $('elapsed').textContent=[Math.floor(seconds/60),seconds%60].map(v=>String(v).padStart(2,'0')).join(':');
  };
  function render() {
    if(!batch) return;
    const {index,files,stage,count,topic,summary}=batch;
    const total=files.length;
    const title=$('parseTitle'), status=$('parseStage'), details=$('parseDetails'), name=$('parseFile');
    if(summary){
      const {ok,errors,rows}=summary;
      title.textContent=t(!ok?'failedRun':errors.length?'partial':'complete');
      name.textContent=total===1?files[0].name:'';
      name.title=name.textContent;
      if(errors.length)status.textContent=errors[0].slice(0,200);
      else status.textContent=rows+' '+t(topic==='rounds'?'ready':'rowCount');
      details.textContent=ok+' '+t('succeeded')+(errors.length?' · '+errors.length+' '+t('failedCount'):'');
      bar.value=ok?bar.max:0;
      bar.setAttribute('aria-valuetext',title.textContent+' · '+details.textContent);
      return;
    }
    title.textContent=t('processing')+' '+(index+1)+' / '+total;
    name.textContent=files[index].name;
    name.title=files[index].name;
    const step=phases[stage];
    const stepLabel=t('step')+' '+step+' / '+steps;
    const prefix=stage==='extracting'?t(stage)+' · '+t(topic):t(stage);
    let detail='';
    let transfer=0;
    if(stage==='reading' && count!=null) {
      const totalBytes=files[index].size;
      transfer=totalBytes?Math.min(1,count/totalBytes):0;
      const mb=bytes=>(bytes/1048576).toFixed(1);
      detail=Math.floor(100*transfer)+'% · '+mb(count)+' / '+mb(totalBytes)+' MiB';
    } else if(count!=null) detail=count+' '+t('tickCount');
    else if(step===3 || step===4) detail=t('nativeHint');
    status.textContent=stepLabel+' · '+prefix;
    details.textContent=detail;
    bar.value=index*steps+step-1+transfer;
    bar.setAttribute('aria-valuetext',title.textContent+' · '+status.textContent);
  }
  function update(stage,count=null) {
    if(!batch || batch.summary || !Object.hasOwn(phases,stage))return;
    Object.assign(batch,{stage,count});
    render();
  }
  function start(files,topic) {
    clearInterval(timer);
    if(!files.length){hide();return;}
    batch={index:0,files,topic,start:performance.now()};
    bar.max=steps*files.length;
    $('hideProgress').hidden=true;
    panel.hidden=false;
    panel.dataset.state='running';
    update('validating');
    clock();
    timer=setInterval(clock,500);
  }
  function next(index) {
    if(!batch)return;
    batch.index=index;
    update('checking');
  }
  function finish(ok,errors,rows) {
    if(!batch)return;
    clearInterval(timer);
    clock();
    batch.summary={ok,errors,rows};
    panel.dataset.state=!ok?'error':errors.length?'warning':'done';
    $('hideProgress').hidden=false;
    render();
  }
  function hide(){
    clearInterval(timer);
    panel.hidden=true;
    batch=null;
  }
  $('hideProgress').onclick=hide;
  return {start,next,update,render,finish,hide};
}

// XHR reports bytes sent to loopback, then delivers newline-delimited stage updates.
// Never treat HTTP 200 or an early disconnect as a completed parse.
export function extractFile(blob,fileSize,progress,t,tactical=false) {
  return new Promise((resolve,reject)=>{
    const request=new XMLHttpRequest();
    request.open('POST','/extract');
    request.setRequestHeader('Content-Type','application/octet-stream');
    request.setRequestHeader('Accept','application/x-ndjson');
    if(tactical)request.setRequestHeader('X-CS2-View','map');
    const failed=()=>reject(new Error(t('lostStream')));
    const overhead=blob.size-fileSize;
    let offset=0, final;
    progress.update('reading',0);
    request.upload.onprogress=e=>progress.update('reading',Math.max(0,e.loaded-overhead));
    request.onerror=request.onabort=request.ontimeout=failed;
    function consume() {
      const body=request.responseText;
      let end;
      while((end=body.indexOf('\n',offset))!==-1){
        const record=JSON.parse(body.slice(offset,end));
        offset=end+1;
        if(record.stage)progress.update(record.stage,record.count);
        else final=record;
      }
    }
    request.onprogress=()=>{
      if(request.status!==200)return;
      try{consume();}catch{failed();request.abort();}
    };
    request.onload=()=>{
      try {
        if(request.status!==200) return reject(new Error(JSON.parse(request.responseText).error||t('bad')));
        consume();
        if(offset!==request.responseText.length || !final?.result)return failed();
        if(final.status!==200) return reject(new Error(final.result.error||t('bad')));
        if(!final.result.id || !(tactical?final.result.tactical:final.result.tables))return failed();
        resolve(final.result);
      } catch {failed();}
    };
    request.send(blob);
  });
}
