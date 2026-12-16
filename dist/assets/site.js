'use strict';
document.documentElement.classList.add('js');
const one=(s,root=document)=>root.querySelector(s);
const all=(s,root=document)=>Array.from(root.querySelectorAll(s));
const theme=one('.theme'), menu=one('.menu'), nav=one('#nav'), more=one('.more');
const narrow=matchMedia('(max-width:920px)');
function dark(enabled){
  document.documentElement.classList.toggle('dark',enabled);
  theme.setAttribute('aria-pressed',String(enabled));
}
try{dark(localStorage.getItem('yh-theme')==='dark')}catch{}
theme.addEventListener('click',()=>{
  dark(!document.documentElement.classList.contains('dark'));
  try{localStorage.setItem('yh-theme',document.documentElement.classList.contains('dark')?'dark':'light')}catch{}
});
function toggleNav(on){
  menu.setAttribute('aria-expanded',String(on));
  nav.classList.toggle('open',on);
  more.open=narrow.matches && on;
}
menu.addEventListener('click',()=>toggleNav(!nav.classList.contains('open')));
narrow.addEventListener('change',()=>toggleNav(false));
document.addEventListener('click',e=>{
  if(e.target.closest('a')||!e.target.closest('header'))toggleNav(false);
  else if(!narrow.matches&&!more.contains(e.target))more.open=false;
});
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'){
    if(nav.classList.contains('open'))menu.focus();
    else if(more.open)one('summary',more).focus();
    toggleNav(false);
    const open=e.target.closest('.actions')?.querySelector('details[open]');
    if(open){open.open=false;one('summary',open).focus()}
  }
});
function initPapers(){
  const form=one('.filters');
  if(!form || form.dataset.ready)return;
  form.dataset.ready='true';
  form.hidden=false;
  const entries=all('.paper');
  const fold=s=>s.toLowerCase().normalize('NFD').replace(/\p{Diacritic}/gu,'');
  const terms=entries.map(a=>fold(a.dataset.search+' '+['h3','.authors','.venue'].map(s=>one(s,a).textContent).join(' ')));
  function filter(){
    const words=fold(one('input',form).value.trim()).split(/\s+/);
    const {year,kind,authorship}=form.elements;
    const role=authorship.value;
    let count=0;
    entries.forEach((p,i)=>{
      p.hidden=Boolean(
        (year.value && p.dataset.year!==year.value) ||
        (kind.value && p.dataset.kind!==kind.value) ||
        (role && !p.dataset.roles.split(' ').includes(role)) ||
        !words.every(w=>terms[i].includes(w))
      );
      if(!p.hidden)count++;
    });
    all('.year-group').forEach(g=>g.hidden=!one('.paper:not([hidden])',g));
    one('#count').textContent=count?count+' publication'+(count===1?'':'s'):'No publications match. Try another term or reset the filters.';
    one('#patents').hidden=Boolean(year.value || kind.value || role || one('input',form).value.trim());
  }
  form.addEventListener('submit',e=>e.preventDefault());
  form.addEventListener('input',filter);
  form.addEventListener('change',filter);
  // A native reset restores the controls after the reset event has fired.
  form.addEventListener('reset',()=>setTimeout(filter,0));
  filter();
  all('details.pop').forEach(panel=>{
    panel.addEventListener('toggle',()=>{
      if(panel.open){
        all('details.pop',panel.parentNode).forEach(other=>{
          if(other!==panel)other.open=false;
        });
      }
    });
  });
  all('button.copy').forEach(b=>{
    b.hidden=false;
    const message=one('span',b.parentNode);
    let timer;
    b.addEventListener('click',async()=>{
      const pre=one('pre',b.closest('.pane'));
      clearTimeout(timer);
      try{
        await navigator.clipboard.writeText(pre.textContent);
        b.classList.add('done');
        b.dataset.hint='Copied';
        message.textContent='Copied';
      }catch{
        const r=document.createRange(),s=window.getSelection();
        r.selectNodeContents(pre);s.removeAllRanges();s.addRange(r);
        message.textContent='Text selected. Copy with Ctrl+C or ⌘C.';
      }
      timer=setTimeout(()=>{
        b.classList.remove('done');b.dataset.hint='Copy BibTeX';message.textContent='';
      },2700);
    });
  });
}
initPapers();
