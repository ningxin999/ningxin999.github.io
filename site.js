'use strict';
const $ = selector => document.querySelector(selector);
const root = document.documentElement;
const nav = $('#nav');
const toggle = $('#menu');
const links = [...nav.querySelectorAll('a')];
const zh = () => root.lang==='zh-CN';
function menu(open) {
  toggle.setAttribute('aria-expanded', String(open));
  nav.classList.toggle('open',open);
}
toggle.onclick = () => menu(!nav.classList.contains('open'));
document.addEventListener('click', e => {if (!toggle.contains(e.target)) menu(false)});
document.addEventListener('keydown', e => {
  if(e.key==='Escape' && nav.classList.contains('open')) {menu(false);toggle.focus()}
});
function track(){
  const last = window.scrollY + window.innerHeight >= root.scrollHeight - 3;
  let active = links[0];
  for(const a of links) if($(a.hash).getBoundingClientRect().top <= 135) active=a;
  if(last){
    const target=links.find(a=>a.hash===location.hash);
    const section=target && $(target.hash).getBoundingClientRect();
    active=section && section.top>=parseFloat(getComputedStyle(root).scrollPaddingTop)-2 ? target : links.at(-1);
  }
  links.forEach(a=>a===active ? a.setAttribute('aria-current','location') : a.removeAttribute('aria-current'));
}
window.addEventListener('hashchange',track);
window.addEventListener('scroll',track,{passive:true});
window.addEventListener('resize',()=>{menu(false);track()});
const cv=$('#cv');
if(cv.getAttribute('href').startsWith('data:')){
  const bytes=Uint8Array.from(atob(cv.getAttribute('href').split(',')[1]),c=>c.charCodeAt(0));
  cv.href=URL.createObjectURL(new Blob([bytes],{type:'application/pdf'}));
}
function language(cn) {
  root.lang=cn?'zh-CN':'en';
  document.title=cn?'杨宁欣 | 岩土工程':'Ningxin Yang | Geotechnical Engineering';
  toggle.setAttribute('aria-label',cn?'菜单':'Menu');
  document.querySelectorAll('.fellow').forEach(el=>{
    el.title=cn?'英国皇家工程院院士':'Fellow of the Royal Academy of Engineering';
    el.setAttribute('aria-label',el.dataset.name+' · '+el.title);
  });
  $('.mark').setAttribute('aria-label',cn?'杨宁欣':'Ningxin Yang');
  $('.filters').setAttribute('aria-label',cn?'按成果类型筛选':'Publication categories');
  $('.campus').title=cn?'查看帝国理工学院岩土工程博士生名录':'View Imperial’s Geotechnics research student directory';
  document.querySelectorAll('.sketch,.formula').forEach(el=>el.setAttribute('aria-label',cn?el.dataset.zh:el.dataset.en));
  document.querySelectorAll('.photo').forEach(el=>el.querySelector('img').alt=el.querySelector(cn?'.caption [lang="zh-CN"]':'.caption [lang="en"]').textContent);
  $('#album').setAttribute('aria-label',cn?'慕尼黑访学照片':'Munich research visit');
  nav.setAttribute('aria-label',cn?'导航':'Sections');
  $('#close').setAttribute('aria-label',cn?'关闭':'Close');

  track();
}
language(zh());
$('#lang').onclick=()=>{
  const current=nav.querySelector('[aria-current]') || links[0];
  const anchor=[...document.querySelectorAll('main>section,.papers article:not([hidden]),.lines>div,.entry,.areas article')].filter(el=>el.getBoundingClientRect().top<=135).at(-1)||$(current.hash);
  const before=anchor.getBoundingClientRect().top;
  language(!zh());
  const address = new URL(location.href);
  if (address.searchParams.has('lang')) {
    address.searchParams.set('lang', zh() ? 'zh' : 'en');
    history.replaceState(history.state, '', address);
  }
  window.scrollBy({top:anchor.getBoundingClientRect().top-before,behavior:'instant'});
  try{localStorage.setItem('ny-language',root.lang)}catch{}
};
const dialog=$('dialog');
const pre=$('pre');
const statusLine=$('#status');
document.querySelectorAll('.cite').forEach(btn=>{
  btn.onclick=()=>{
    const data=btn.closest('article').querySelector('template').content.textContent;
    pre.textContent=data;
    $('#bib').href='data:application/x-bibtex;charset=utf-8,'+encodeURIComponent(data);
    $('#bib').download=data.split('{')[1].split(',')[0]+'.bib';
    statusLine.textContent='';
    dialog.showModal();
    pre.scrollTop=0;
  };
});
$('#copy').onclick=async ()=>{
  try{
    await navigator.clipboard.writeText(pre.textContent);
    statusLine.textContent=zh()?'已复制引用。':'Citation copied.';
  }catch{
    const r=document.createRange();r.selectNodeContents(pre);
    const s=window.getSelection();s.removeAllRanges();s.addRange(r);
    statusLine.textContent=zh()?'已选中，请按 Ctrl+C 或 ⌘C 复制。':'Text selected. Press Ctrl+C or ⌘C to copy.';
  }
};
$('#close').onclick=()=>dialog.close();
dialog.addEventListener('click',event=>{
  if(event.target!==dialog)return;
  const box=dialog.getBoundingClientRect();
  if(event.clientX<box.left||event.clientX>box.right||event.clientY<box.top||event.clientY>box.bottom)dialog.close();
});
track();

const filters=[...document.querySelectorAll('[data-filter]')];
const publications=[...document.querySelectorAll('[data-kind]')];
function selectGroup(filter){
  for(const node of filters) node.setAttribute('aria-pressed',String(node.dataset.filter===filter));
  for(const node of publications){
    node.hidden=filter!=='all' && node.dataset.kind!==filter;
  }
  track();
}
filters.forEach(button=>button.onclick=()=>{
  const shouldReturn=$('#publications').getBoundingClientRect().top<0;
  selectGroup(button.dataset.filter);
  if(shouldReturn) $('#publications').scrollIntoView({behavior:'instant'});
});
selectGroup('all');
const photos=[...document.querySelectorAll('.photo')];
const album=$('#album');
const big=album.querySelector('img');
let which=0;
function photo(n){
  which=(n+photos.length)%photos.length;
  const small=photos[which].querySelector('img');
  big.src=small.src;
  big.alt=photos[which].querySelector(zh()?'.caption [lang="zh-CN"]':'.caption [lang="en"]')?.textContent||small.alt;
  $('#album [role="status"]').textContent=(which+1)+' / '+photos.length;
  $('#exit').setAttribute('aria-label',zh()?'关闭':'Close');
}
photos.forEach((item,i)=>item.onclick=()=>{photo(i);album.showModal()});
$('#exit').onclick=()=>album.close();
$('#prev').onclick=()=>photo(which-1);
$('#next').onclick=()=>photo(which+1);
album.addEventListener('keydown',e=>{
  if(e.key==='ArrowLeft')photo(which-1);
  if(e.key==='ArrowRight')photo(which+1);
});
album.onclick=e=>{if(e.target===album)album.close()};


