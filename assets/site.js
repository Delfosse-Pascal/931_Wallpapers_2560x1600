
// keep external menu intact, only protect MY toolbar/social from injection
(function(){
  let obs;
  let running=false;
  function clean(){
    if(running) return;
    running=true;
    if(obs) obs.disconnect();
    const wrap = document.querySelector('.top-bar-wrap');
    if(wrap){
      const tb = wrap.querySelector('.app-tb');
      if(tb){
        [...tb.children].forEach(c=>{
          if(!c.classList.contains('app-tb-inner')) c.remove();
        });
      }
      const sm = wrap.querySelector('.social-menu');
      if(sm){
        [...sm.children].forEach(c=>{
          if(c.tagName!=='UL') c.remove();
        });
      }
    }
    if(obs) obs.observe(document.body,{childList:true,subtree:true});
    running=false;
  }
  clean();
  obs = new MutationObserver(()=>requestAnimationFrame(clean));
  obs.observe(document.body,{childList:true,subtree:true});
  setTimeout(()=>{if(obs)obs.disconnect();}, 8000);
})();

// theme persist
(function(){
  const t = localStorage.getItem('theme') || 'light';
  document.documentElement.setAttribute('data-theme', t);
  const f = localStorage.getItem('fontIdx') || '5';
  document.body.classList.add('font-'+f);
})();
function toggleTheme(){
  const cur = document.documentElement.getAttribute('data-theme')==='dark'?'light':'dark';
  document.documentElement.setAttribute('data-theme', cur);
  localStorage.setItem('theme', cur);
}
function cycleFont(){
  let cur = parseInt(localStorage.getItem('fontIdx')||'5',10);
  for(let i=1;i<=5;i++) document.body.classList.remove('font-'+i);
  cur = cur>=5?1:cur+1;
  document.body.classList.add('font-'+cur);
  localStorage.setItem('fontIdx', cur);
}
// music popup
let MUSIC_WIN = null;
function openMusicPlayer(href){
  try{
    if(MUSIC_WIN && !MUSIC_WIN.closed){ MUSIC_WIN.focus(); return; }
    MUSIC_WIN = window.open(href,'lecteurMusique','width=460,height=640,menubar=no,toolbar=no,location=no,status=no,resizable=yes,scrollbars=yes');
    if(!MUSIC_WIN){ location.href = href; }
  }catch(e){ location.href = href; }
}
// dims/duration callbacks
function setDims(img){
  const fig = img.closest('.media-tile');
  if(!fig) return;
  const el = fig.querySelector('.m-dim');
  if(el) el.textContent = img.naturalWidth+'×'+img.naturalHeight;
}
function setDur(au){
  const card = au.closest('.audio-card');
  if(!card) return;
  const el = card.querySelector('.m-dur');
  if(el){
    const d = au.duration;
    if(isFinite(d)){
      const m = Math.floor(d/60), s = Math.floor(d%60).toString().padStart(2,'0');
      el.textContent = m+':'+s;
    }
  }
}
function setVideoMeta(v){
  const card = v.closest('.video-card');
  if(!card) return;
  const dim = card.querySelector('.m-dim');
  if(dim) dim.textContent = v.videoWidth+'×'+v.videoHeight;
  const dur = card.querySelector('.m-dur');
  if(dur && isFinite(v.duration)){
    const m = Math.floor(v.duration/60), s = Math.floor(v.duration%60).toString().padStart(2,'0');
    dur.textContent = m+':'+s;
  }
}
// lightbox
let LB_LIST = [], LB_IDX = 0;
function buildLB(){
  LB_LIST = [...document.querySelectorAll('.media-tile')].map(t=>({
    src: t.dataset.src, name: t.dataset.name
  }));
  document.querySelectorAll('.media-tile').forEach((t,i)=>{
    t.addEventListener('click', e=>openLB(i));
  });
}
function openLB(i){
  const lb = document.getElementById('lightbox'); if(!lb) return;
  LB_IDX = i;
  const it = LB_LIST[i]; if(!it) return;
  document.getElementById('lb-img').src = it.src;
  document.getElementById('lb-cap').textContent = it.name;
  lb.classList.add('open');
}
function closeLightbox(e, force){
  const lb = document.getElementById('lightbox');
  if(!lb) return;
  if(force || e.target === lb || e.target.classList.contains('lb-close')){
    lb.classList.remove('open');
  }
}
function lbNav(d,e){
  e && e.stopPropagation();
  if(!LB_LIST.length) return;
  LB_IDX = (LB_IDX + d + LB_LIST.length) % LB_LIST.length;
  openLB(LB_IDX);
}
document.addEventListener('keydown', e=>{
  const lb = document.getElementById('lightbox');
  if(!lb || !lb.classList.contains('open')) return;
  if(e.key==='Escape') lb.classList.remove('open');
  else if(e.key==='ArrowLeft') lbNav(-1,e);
  else if(e.key==='ArrowRight') lbNav(1,e);
});
document.addEventListener('DOMContentLoaded', buildLB);
