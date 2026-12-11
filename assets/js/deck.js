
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
  let titleFrame = 0;
  const fragments = () => [...slides[current].querySelectorAll('.fragment')];
  const all = new URLSearchParams(location.search).get('all') === '1';
  function resize() {
    const scale = Math.min(innerWidth / 1280, innerHeight / 720);
    document.querySelector('#deck').style.transform = `scale(${scale})`;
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
    document.querySelectorAll('.equation').forEach(block => {
      const rendered=block.querySelector('.katex-display');
      if (rendered && rendered.scrollWidth > block.clientWidth)
        block.style.fontSize = `${parseFloat(getComputedStyle(block).fontSize)*block.clientWidth/rendered.scrollWidth*.98}px`;
    });
  }
  function fitEquations() {
    document.querySelectorAll('.equation').forEach(block => {
      const rendered=block.querySelector('.katex-html');
      if (!rendered) return;
      const width=Math.max(rendered.scrollWidth,rendered.getBoundingClientRect().width);
      if (width>block.clientWidth) block.style.fontSize=`${parseFloat(getComputedStyle(block).fontSize)*block.clientWidth/width*.97}px`;
    });
  }
  function titleAnimation() {
    cancelAnimationFrame(titleFrame);
    const trail = slides[0].querySelector('#s1-trail');
    const dot = slides[0].querySelector('#s1-agent');
    if (!trail || current !== 0) return;
    const length=trail.getTotalLength();
    if (new URLSearchParams(location.search).get('static')==='1') return;
    const start=performance.now();
    function frame(now) {
      const fraction=Math.min(1,((now-start)%6500)/5000);
      trail.style.strokeDasharray=length;
      trail.style.strokeDashoffset=length*(1-fraction);
      const point=trail.getPointAtLength(length*fraction);
      dot.setAttribute('cx',point.x);dot.setAttribute('cy',point.y);
      titleFrame=requestAnimationFrame(frame);
    }
    titleFrame=requestAnimationFrame(frame);
  }
  function updateNotes() {
    document.querySelector('#notes-title').textContent=`${current+1} / ${slides.length} · ${slides[current].dataset.time}`;
    document.querySelector('#notes-content').innerHTML=slides[current].querySelector('.notes')?.innerHTML || '';
  }
  function show(index,showAll=false) {
    document.querySelectorAll('video').forEach(v=>v.pause());
    cancelAnimationFrame(titleFrame);
    current=Math.max(0,Math.min(slides.length-1,index));
    slides.forEach((s,i)=>s.classList.toggle('active',i===current));
    revealed=showAll||all ? fragments().length : 0;
    fragments().forEach((el,i)=>el.classList.toggle('visible',i<revealed));
    history.replaceState(null,'',`#${current+1}`);
    syncScenes();fitEquations();updateNotes();playVisibleVideos();titleAnimation();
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
  addEventListener('resize',resize);
  addEventListener('hashchange',()=>show((parseInt(location.hash.slice(1))||1)-1));
  window.deck={show,next,previous};
  document.fonts.ready.then(()=>{resize();math();show((parseInt(location.hash.slice(1))||1)-1);document.fonts.ready.then(fitEquations);});
})();
