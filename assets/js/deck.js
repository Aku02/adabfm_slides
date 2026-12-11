
(() => {
  const slides = [...document.querySelectorAll('.slide')];
  slides.forEach((slide,index)=>{
    const number=document.createElement('footer');
    number.className='slide-number';
    number.textContent=String(index+1);
    number.setAttribute('aria-label',`Slide ${index+1}`);
    slide.append(number);
  });
  let current = 0;
  let revealed = 0;
  const fragments = () => [...slides[current].querySelectorAll('.fragment')];
  const all = new URLSearchParams(location.search).get('all') === '1';
  function resize() {
    const scale = Math.min(innerWidth / 1280, innerHeight / 720);
    document.querySelector('#deck').style.transform = `scale(${scale})`;
    fitEquations();
  }
  function playVisibleVideos() {
    slides[current].querySelectorAll('video').forEach(video => {
      if (video.closest('.fragment:not(.visible),.scene:not(.scene-current)')) { video.pause(); return; }
      video.play().catch(() => {});
    });
  }
  function syncScenes() {
    slides[current].querySelectorAll('.scene-stack').forEach(stack=>{
      const scenes=[...stack.querySelectorAll(':scope > .scene')];
      const active=scenes.filter(scene=>!scene.classList.contains('fragment')||scene.classList.contains('visible')).at(-1);
      scenes.forEach(scene=>{scene.classList.toggle('scene-current',scene===active);scene.setAttribute('aria-hidden',String(scene!==active));});
      slides[current].querySelectorAll('.scene-labels span').forEach((label,i)=>label.classList.toggle('current',scenes[i]===active));
    });
  }
  function math() {
    if (!window.renderMathInElement) return;
    renderMathInElement(document.body, {
      delimiters: [{left:'$$',right:'$$',display:true},{left:'$',right:'$',display:false}],
      throwOnError:false, strict:false
    });
  }
  function fitEquations() {
    const scale=document.querySelector('#deck').getBoundingClientRect().width/1280;
    document.querySelectorAll('.slide.active .equation').forEach(block => {
      if (!block.clientWidth||getComputedStyle(block).visibility!=='visible'||block.closest('.scene:not(.scene-current)')) return;
      const rendered=block.querySelector('.katex-html');
      if (!rendered) return;
      const base=Number(block.dataset.baseFontSize)||parseFloat(getComputedStyle(block).fontSize);
      block.dataset.baseFontSize=String(base);
      block.style.fontSize=`${base}px`;
      const width=Math.max(rendered.scrollWidth,rendered.getBoundingClientRect().width/scale);
      if (width>block.clientWidth+.5) block.style.fontSize=`${base*block.clientWidth/width*.98}px`;
    });
  }
  function updateNotes() {
    document.querySelector('#notes-title').textContent=`${current+1} / ${slides.length} · ${slides[current].dataset.time}`;
    document.querySelector('#notes-content').innerHTML=slides[current].querySelector('.notes')?.innerHTML || '';
  }
  function show(index,showAll=false) {
    document.querySelectorAll('video').forEach(v=>v.pause());
    current=Math.max(0,Math.min(slides.length-1,index));
    slides.forEach((s,i)=>s.classList.toggle('active',i===current));
    revealed=showAll||all ? fragments().length : 0;
    fragments().forEach((el,i)=>el.classList.toggle('visible',i<revealed));
    history.replaceState(null,'',`#${current+1}`);
    syncScenes();fitEquations();updateNotes();playVisibleVideos();
  }
  function next() {
    if (revealed < fragments().length) {
      fragments()[revealed++].classList.add('visible');
      syncScenes();fitEquations();playVisibleVideos();
    } else show(current+1);
  }
  function previous() {
    if (revealed>0) {fragments()[--revealed].classList.remove('visible');syncScenes();fitEquations();playVisibleVideos();}
    else show(current-1,true);
  }
  addEventListener('keydown',event=>{
    if (['INPUT','TEXTAREA'].includes(event.target.tagName)) return;
    if (['ArrowRight',' ','PageDown'].includes(event.key)) {event.preventDefault();next();}
    else if (['ArrowLeft','PageUp'].includes(event.key)) {event.preventDefault();previous();}
    else if (event.key.toLowerCase()==='s') document.querySelector('#notes-drawer').hidden=!document.querySelector('#notes-drawer').hidden;
    else if (event.key.toLowerCase()==='f') document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();
    else if (event.key.toLowerCase()==='a') {revealed=fragments().length;fragments().forEach(f=>f.classList.add('visible'));syncScenes();fitEquations();playVisibleVideos();}
    else if (event.key.toLowerCase()==='r') {show(current);slides[current].querySelectorAll('video').forEach(v=>{v.currentTime=0;v.play().catch(()=>{});});}
    else if (event.key==='Home') show(0);
    else if (event.key==='End') show(slides.length-1);
    else if (event.key==='Escape') document.querySelector('#notes-drawer').hidden=true;
  });
  document.querySelectorAll('video').forEach(video => video.addEventListener('click',()=>video.paused?video.play():video.pause()));
  document.querySelector('#deck').addEventListener('click',event=>{
    if (event.target.closest('video,a,button,input,textarea')||window.getSelection().toString()) return;
    next();
  });
  addEventListener('resize',resize);
  addEventListener('hashchange',()=>show((parseInt(location.hash.slice(1))||1)-1));
  window.deck={show,next,previous};
  resize();math();
  document.fonts.ready.then(()=>show((parseInt(location.hash.slice(1))||1)-1));
})();
