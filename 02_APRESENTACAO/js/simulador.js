(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const canvas = $('graph'), ctx = canvas.getContext('2d');
  let elapsed = 0, playing = false, previous = 0, frameId = 0;
  function model() {
    const v = Number($('v').value), theta = Number($('angle').value)*Math.PI/180, g = Number($('g').value);
    const vx = v*Math.cos(theta), vy = v*Math.sin(theta), T = 2*vy/g;
    return {v,g,theta,vx,vy,T,R:vx*T,H:vy*vy/(2*g)};
  }
  function paint() {
    const m = model(), w=canvas.width,h=canvas.height, left=56, right=w-25, top=20, floor=h-46;
    const W=right-left,H=floor-top, maxX=Math.max(1,m.R*1.1), maxY=Math.max(1,m.H*1.35);
    const X=x=>left+x/maxX*W,Y=y=>floor-y/maxY*H;
    ctx.clearRect(0,0,w,h); ctx.lineWidth=1;ctx.strokeStyle='#30363d';ctx.font='14px Arial';ctx.fillStyle='#8b949e';
    for(let i=0;i<=5;i++){const px=left+i*W/5,py=floor-i*H/5;ctx.beginPath();ctx.moveTo(px,top);ctx.lineTo(px,floor);ctx.moveTo(left,py);ctx.lineTo(right,py);ctx.stroke();ctx.fillText((maxX*i/5).toFixed(1),px-10,floor+23);ctx.fillText((maxY*i/5).toFixed(1),7,py+4)}
    ctx.fillText('x (m)',right-30,floor+37);ctx.fillText('y (m)',10,14);
    ctx.beginPath();ctx.strokeStyle='#58a6ff';ctx.lineWidth=3;
    for(let i=0;i<=150;i++){const t=m.T*i/150,x=m.vx*t,y=Math.max(0,m.vy*t-m.g*t*t/2);i?ctx.lineTo(X(x),Y(y)):ctx.moveTo(X(x),Y(y))}ctx.stroke();
    const t=Math.min(elapsed,m.T),x=m.vx*t,y=Math.max(0,m.vy*t-m.g*t*t/2);
    ctx.beginPath();ctx.arc(X(x),Y(y),9,0,Math.PI*2);ctx.fillStyle='#3fb950';ctx.fill();
    $('range').textContent=m.R.toFixed(2)+' m'; $('height').textContent=m.H.toFixed(2)+' m';$('flight').textContent=m.T.toFixed(2)+' s';
    $('status').textContent=`t = ${t.toFixed(2)} s · x = ${x.toFixed(2)} m · y = ${y.toFixed(2)} m${t>=m.T?' · chegou ao solo':''}`;
  }
  function tick(timestamp){if(!playing)return;if(!previous)previous=timestamp;elapsed+=Math.min((timestamp-previous)/1000,.05);previous=timestamp;if(elapsed>=model().T){elapsed=model().T;playing=false;previous=0;}paint();if(playing)frameId=requestAnimationFrame(tick)}
  function stop(){playing=false;previous=0;cancelAnimationFrame(frameId)}
  $('start').onclick=()=>{stop();elapsed=0;playing=true;frameId=requestAnimationFrame(tick)};
  $('pause').onclick=()=>{if(playing){stop();$('pause').textContent='Continuar'}else if(elapsed<model().T){playing=true;$('pause').textContent='Pausar';frameId=requestAnimationFrame(tick)}};
  $('reset').onclick=()=>{stop();elapsed=0;$('pause').textContent='Pausar';paint()};
  for(const id of ['v','angle','g']) $(id).addEventListener('input',()=>{stop();elapsed=0;$('vLabel').textContent=$('v').value;$('aLabel').textContent=$('angle').value;$('gLabel').textContent=$('g').value;$('pause').textContent='Pausar';paint()});
  paint();
})();
