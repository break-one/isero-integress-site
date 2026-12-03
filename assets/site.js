(function(){
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};
var b=document.body;b.style.opacity=0;requestAnimationFrame(function(){b.style.transition='opacity .6s';b.style.opacity=1});
var bg=$('#burger');if(bg)bg.addEventListener('click',function(){var o=b.classList.toggle('menu');bg.setAttribute('aria-expanded',o)});
$$('#drawer a').forEach(function(a){a.addEventListener('click',function(){b.classList.remove('menu')})});
var sh=$('#sheet');function close(){sh.classList.remove('open');b.style.overflow=''}
$$('[data-sheet]').forEach(function(e){e.addEventListener('click',function(){sh.classList.add('open');b.style.overflow='hidden'})});
$$('[data-close]').forEach(function(e){e.addEventListener('click',close)});
document.addEventListener('keydown',function(e){if(e.key==='Escape')close()});
var sel=$('#midSel');if(sel)sel.addEventListener('change',function(){$$('.mres').forEach(function(r){r.hidden=r.getAttribute('data-i')!==sel.value})});
// 見出しの文字分割
var h1=$('#h1');if(h1&&!h1.dataset.s){h1.dataset.s=1;var t=h1.textContent;h1.innerHTML='';[].forEach.call(t,function(ch,i){var s=document.createElement('span');s.className='c';s.style.setProperty('--i',i);s.textContent=ch;h1.appendChild(s)});setTimeout(function(){h1.classList.add('on')},200)}
var hr=$('#hrule');if(hr)setTimeout(function(){hr.classList.add('on')},500);
// スクロール表示
var els=$$('.rv,.rule');
if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('on');io.unobserve(e.target)}})},{rootMargin:'0px 0px -6% 0px'});els.forEach(function(e){io.observe(e)})}else els.forEach(function(e){e.classList.add('on')});
// 固定CTA
var fx=$('#fixcta');function sc(){if(!fx)return;var y=scrollY,hide=y<500;['#clinic','.midcta','.clcta','#contact','footer'].forEach(function(s){$$(s).forEach(function(e){var r=e.getBoundingClientRect();if(r.top<innerHeight&&r.bottom>0)hide=true})});fx.classList.toggle('show',!hide)}
addEventListener('scroll',sc,{passive:true});sc();
})();
