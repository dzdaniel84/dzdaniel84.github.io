// Keep phone navigation compact without hiding links when JavaScript is unavailable.
function initNavigation(){
 const header=document.querySelector('.site-header'),button=document.querySelector('.menu-toggle'),nav=document.querySelector('#main-navigation');
 if(!header||!button||!nav)return;
 button.hidden=false;header.classList.add('has-menu');
 const setOpen=open=>{header.classList.toggle('nav-open',open);button.setAttribute('aria-expanded',String(open));button.innerHTML=(open?'Close':'Menu')+' <span aria-hidden="true">'+(open?'−':'＋')+'</span>';};
 button.addEventListener('click',()=>setOpen(button.getAttribute('aria-expanded')!=='true'));
 nav.addEventListener('click',e=>{if(e.target.closest('a'))setOpen(false);});
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&header.classList.contains('nav-open')){setOpen(false);button.focus();}});
 document.addEventListener('click',e=>{if(!header.contains(e.target))setOpen(false);});
 matchMedia('(max-width:760px)').addEventListener('change',()=>setOpen(false));
}
initNavigation();
