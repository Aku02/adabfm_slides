
(() => {
  const slides = [...document.querySelectorAll('.slide')];
  slides.forEach((slide,index)=>{
    if (!slide.classList.contains('title-slide') && slide.dataset.section) {
      const h2 = slide.querySelector('h2');
      if (h2) {
        const kicker = document.createElement('div');
        kicker.className = 'slide-kicker';
        kicker.textContent = slide.dataset.section;
        slide.insertBefore(kicker, h2);
      }
    }
    const number=document.createElement('footer');
    number.className='slide-number';
    number.textContent=String(index+1);
    number.setAttribute('aria-label',`Slide ${index+1}`);
    slide.append(number);
  });
  let current = 0;
  let revealed = 0;
  const fragments = () => [...slides[current].querySelectorAll('.fragment')];
  const params = new URLSearchParams(location.search);
  const all = params.get('all') === '1';
  if (params.get('social') === '1') document.body.classList.add('social-export');
  const revealParam = params.has('reveal') ? parseInt(params.get('reveal'), 10) : null;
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
      slides[current].querySelectorAll('.scene-labels .step').forEach((label,i)=>label.classList.toggle('current',scenes[i]===active));
    });
  }
  function math() {
    if (!window.renderMathInElement) return;
    renderMathInElement(document.body, {
      delimiters: [{left:'$$',right:'$$',display:true},{left:'$',right:'$',display:false}],
      macros: {
        '\\bel': '\\textcolor{##C41E4A}{#1}',
        '\\ctx': '\\textcolor{##AD6200}{#1}',
        '\\suc': '\\textcolor{##683E91}{#1}',
        '\\tsk': '\\textcolor{##0A8524}{#1}',
        '\\pol': '\\textcolor{##2F64C8}{#1}'
      },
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
  function updateNotes() {}
  function show(index,showAll=false) {
    document.querySelectorAll('video').forEach(v=>v.pause());
    current=Math.max(0,Math.min(slides.length-1,index));
    slides.forEach((s,i)=>s.classList.toggle('active',i===current));
    revealed = showAll || all ? fragments().length : (revealParam !== null && !Number.isNaN(revealParam) ? Math.min(revealParam, fragments().length) : 0);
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
    else if (event.key.toLowerCase()==='f') document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();
    else if (event.key.toLowerCase()==='a') {revealed=fragments().length;fragments().forEach(f=>f.classList.add('visible'));syncScenes();fitEquations();playVisibleVideos();}
    else if (event.key.toLowerCase()==='r') {show(current);slides[current].querySelectorAll('video').forEach(v=>{v.currentTime=0;v.play().catch(()=>{});});}
    else if (event.key==='Home') show(0);
    else if (event.key==='End') show(slides.length-1);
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
  show((parseInt(location.hash.slice(1))||1)-1);
  document.fonts.ready.then(fitEquations);
})();
