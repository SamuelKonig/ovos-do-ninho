
(()=>{let vt=0;const raf=[];let timers=[];let tid=1;
performance.now=()=>vt;
window.requestAnimationFrame=cb=>{raf.push(cb);return raf.length;};
window.setTimeout=(f,ms)=>{const id=tid++;timers.push({id,t:vt+(ms||0),f});return id;};
window.clearTimeout=id=>{timers=timers.filter(x=>x.id!==id);};
const ints=[];window.setInterval=(f,ms)=>{ints.push({f,ms,t:vt+ms});return 0;};
window.__step=ms=>{vt+=ms;const due=timers.filter(x=>x.t<=vt);timers=timers.filter(x=>x.t>vt);due.forEach(x=>{try{x.f()}catch(e){}});
 ints.forEach(x=>{if(vt>=x.t){x.t+=x.ms;try{x.f()}catch(e){}}});const q=raf.splice(0);q.forEach(f=>f(vt));};
localStorage.setItem('ninho_save',JSON.stringify({v:1,xp:7000,cash:3500,veh:'picape',owned:{picape:true,niva:true},cannon:3,nitro:2,diesel:1,feed:500}));
})();