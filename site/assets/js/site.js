(function(){
  var d=document,root=d.documentElement;
  root.classList.add('js');
  var header=d.querySelector('.site-header');
  function onScroll(){if(header)header.classList.toggle('scrolled',window.scrollY>8)}
  onScroll();window.addEventListener('scroll',onScroll,{passive:true});

  var btn=d.getElementById('menu-btn'),sheet=d.getElementById('menu-sheet');
  if(btn&&sheet){
    var closeBtn=sheet.querySelector('[data-close]');
    function focusables(){return Array.prototype.slice.call(sheet.querySelectorAll('a,button'))}
    function open(){sheet.classList.add('open');d.body.classList.add('menu-open');btn.setAttribute('aria-expanded','true');closeBtn.focus()}
    function close(){sheet.classList.remove('open');d.body.classList.remove('menu-open');btn.setAttribute('aria-expanded','false');btn.focus()}
    btn.addEventListener('click',open);closeBtn.addEventListener('click',close);
    sheet.addEventListener('click',function(e){if(e.target.tagName==='A')close()});
    d.addEventListener('keydown',function(e){
      if(!sheet.classList.contains('open'))return;
      if(e.key==='Escape'){close();return}
      if(e.key==='Tab'){var f=focusables(),a=f[0],z=f[f.length-1];
        if(e.shiftKey&&d.activeElement===a){e.preventDefault();z.focus()}
        else if(!e.shiftKey&&d.activeElement===z){e.preventDefault();a.focus()}}
    });
    window.addEventListener('resize',function(){if(window.innerWidth>=640&&sheet.classList.contains('open')){sheet.classList.remove('open');d.body.classList.remove('menu-open');btn.setAttribute('aria-expanded','false')}});
  }

  var els=d.querySelectorAll('.reveal');
  if(!('IntersectionObserver' in window)||window.matchMedia('(prefers-reduced-motion: reduce)').matches){
    Array.prototype.forEach.call(els,function(e){e.classList.add('in')});
  }else{
    var io=new IntersectionObserver(function(en){en.forEach(function(x){if(x.isIntersecting){x.target.classList.add('in');io.unobserve(x.target)}})},{rootMargin:'0px 0px -5% 0px'});
    Array.prototype.forEach.call(els,function(e){io.observe(e)});
  }

  // gallery (app pages)
  var rail=d.querySelector('[data-rail]');
  if(rail){
    var prev=d.querySelector('[data-rail-prev]'),next=d.querySelector('[data-rail-next]'),bar=d.querySelector('[data-rail-bar]');
    function upd(){
      var max=rail.scrollWidth-rail.clientWidth,over=max>1;
      if(over){rail.setAttribute('tabindex','0');rail.setAttribute('role','group');rail.setAttribute('aria-label','App screenshots, scrollable')}
      else{rail.removeAttribute('tabindex');rail.removeAttribute('role');rail.removeAttribute('aria-label')}
      if(prev&&next){prev.hidden=next.hidden=!over;prev.disabled=rail.scrollLeft<=1;next.disabled=rail.scrollLeft>=max-1}
      if(bar)bar.style.width=over?(Math.max(.1,rail.clientWidth/rail.scrollWidth)*100)+'%':'100%',bar.style.transform=over?'translateX('+(rail.scrollLeft/max*(100/Math.max(.1,rail.clientWidth/rail.scrollWidth)-100))+'%)':'none';
    }
    rail.addEventListener('scroll',upd,{passive:true});window.addEventListener('resize',upd);upd();
    var step=function(dir){rail.scrollBy({left:dir*(rail.clientWidth*.8),behavior:window.matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'})};
    if(prev)prev.addEventListener('click',function(){step(-1)});
    if(next)next.addEventListener('click',function(){step(1)});
  }
})();
