(()=>{'use strict';
  const $ = id => document.getElementById(id);
  const root = document.documentElement;
  const savedTheme = (()=>{ try{return localStorage.getItem('genietv-wiki-theme')}catch(e){return null} })();
  const systemDark = window.matchMedia && matchMedia('(prefers-color-scheme: dark)').matches;
  let currentTheme = savedTheme || (systemDark ? 'dark' : 'light');
  function applyTheme(next){ currentTheme=next;root.setAttribute('data-theme',next);$('themeButton').setAttribute('aria-label',next==='dark'?'라이트 모드 전환':'다크 모드 전환');try{localStorage.setItem('genietv-wiki-theme',next)}catch(e){} }
  function toggleTheme(){applyTheme(currentTheme==='dark'?'light':'dark');}
  applyTheme(currentTheme);
  $('themeButton').addEventListener('click',toggleTheme);
  $('drawerTheme').addEventListener('click',()=>{toggleTheme();closeDrawer()});
  let toastTimer;
  function toast(msg){const el=$('toast');el.textContent=msg;el.classList.add('show');clearTimeout(toastTimer);toastTimer=setTimeout(()=>el.classList.remove('show'),2400)}
  async function copyLink(){let url=location.href;try{await navigator.clipboard.writeText(url);toast('문서 링크를 복사했음')}catch(e){const inp=document.createElement('textarea');inp.value=url;inp.style.position='fixed';inp.style.opacity='0';document.body.appendChild(inp);inp.select();const ok=document.execCommand('copy');inp.remove();toast(ok?'문서 링크를 복사했음':'주소창에서 링크를 복사하세요')}}
  $('btnCopyLink').addEventListener('click',copyLink);$('shareNav').addEventListener('click',copyLink);$('drawerShare').addEventListener('click',()=>{copyLink();closeDrawer()});
  function goto(id){const target=$(id);if(!target)return; if(target.matches('details'))target.open=true; if(location.hash!=='#'+id){location.hash=id;}else{target.scrollIntoView({behavior:'smooth',block:'start'})} closeDrawer();hideSearch();}
  $('btnTocTop').addEventListener('click',()=>goto('toc'));
  $('floatToc').addEventListener('click',()=>goto('toc'));
  $('floatTop').addEventListener('click',()=>goto('top'));
  $('floatBottom').addEventListener('click',()=>{window.scrollTo({top:document.documentElement.scrollHeight,behavior:'smooth'});closeDrawer()});
  const tocToggle=$('tocToggle'),tocList=$('tocList');
  tocToggle.addEventListener('click',()=>{const opened=!tocList.hidden;tocList.hidden=opened;tocToggle.textContent=opened?'[펼치기]':'[접기]';tocToggle.setAttribute('aria-expanded',String(!opened))});
  let faqCollapsed=false;
  $('btnAllFaq').addEventListener('click',()=>{faqCollapsed=!faqCollapsed;document.querySelectorAll('.faq-item').forEach(el=>el.open=!faqCollapsed);$('btnAllFaq').textContent=faqCollapsed?'FAQ 펼치기':'FAQ 접기';$('btnAllFaq').title=faqCollapsed?'FAQ 모두 펼치기':'FAQ 모두 접기'});
  // Mobile drawer
  const drawer=$('mobileDrawer'),backdrop=$('drawerBackdrop');
  function openDrawer(){drawer.classList.add('open');drawer.setAttribute('aria-hidden','false');backdrop.hidden=false;$('openMenu').setAttribute('aria-expanded','true');$('closeMenu').focus();document.body.style.overflow='hidden'}
  function closeDrawer(){drawer.classList.remove('open');drawer.setAttribute('aria-hidden','true');backdrop.hidden=true;$('openMenu').setAttribute('aria-expanded','false');document.body.style.overflow=''}
  $('openMenu').addEventListener('click',()=>drawer.classList.contains('open')?closeDrawer():openDrawer());$('closeMenu').addEventListener('click',closeDrawer);backdrop.addEventListener('click',closeDrawer);
  drawer.querySelectorAll('a[href^="#"]').forEach(a=>a.addEventListener('click',closeDrawer));
  // Search only the actual article's headings and FAQ. No server request is made.
  const input=$('siteSearch'),results=$('searchResults'),all=window.__SEARCH_INDEX__||[];
  let visible=[];let current=-1;
  const normalize=s=>(s||'').toLocaleLowerCase().replace(/\s+/g,'');
  function hideSearch(){results.hidden=true;input.setAttribute('aria-expanded','false');current=-1}
  function renderSearch(){const q=normalize(input.value);results.innerHTML='';if(!q){hideSearch();return}visible=all.filter(x=>normalize(x.title+' '+x.num).includes(q)).slice(0,12);current=-1;results.hidden=false;input.setAttribute('aria-expanded','true');if(!visible.length){results.innerHTML='<div class="search-empty">일치하는 문단이 없습니다.</div>';return}const label=document.createElement('div');label.className='search-label';label.textContent=`문서 내 검색 결과 ${visible.length}건`;results.appendChild(label);visible.forEach((x,i)=>{const b=document.createElement('button');b.className='search-result';b.type='button';b.setAttribute('role','option');const no=document.createElement('span');no.textContent=x.num|| (x.level===4?'Q.':'§');const title=document.createElement('span');title.textContent=x.title;b.append(no,title);b.addEventListener('click',()=>goto(x.id));results.appendChild(b)})}
  input.addEventListener('input',renderSearch);
  $('searchButton').addEventListener('click',()=>{if(input.value.trim()){if(visible[0])goto(visible[0].id);else renderSearch()}else input.focus()});
  input.addEventListener('keydown',e=>{if(e.key==='ArrowDown'||e.key==='ArrowUp'){if(results.hidden||!visible.length)return;e.preventDefault();current=(current+(e.key==='ArrowDown'?1:-1)+visible.length)%visible.length;results.querySelectorAll('button').forEach((b,i)=>b.classList.toggle('active',i===current));}else if(e.key==='Enter'){if(visible.length){e.preventDefault();goto(visible[current<0?0:current].id)}}else if(e.key==='Escape'){hideSearch();input.blur()}});
  document.addEventListener('click',e=>{if(!$('searchRoot').contains(e.target))hideSearch()});
  document.addEventListener('keydown',e=>{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){e.preventDefault();input.focus();input.select()}if(e.key==='Escape'){hideSearch();closeDrawer()}});
  // Highlight current heading in TOC, sidebar and mobile drawer.
  const targets=[...document.querySelectorAll('.wiki-heading[id],.wiki-subheading[id],.faq-item[id]')];
  const navs=[...document.querySelectorAll('.toc-list a,.drawer-list a,.rail-toc a')];
  function activate(id){navs.forEach(a=>{const same=a.getAttribute('href')==='#'+id;a.classList.toggle('is-active',same);if(same){a.setAttribute('aria-current','location')}else{a.removeAttribute('aria-current')}})}
  if('IntersectionObserver' in window){const positions=new Map();const observer=new IntersectionObserver(entries=>{for(const e of entries){if(e.isIntersecting)positions.set(e.target.id,e.boundingClientRect.top);else positions.delete(e.target.id)}if(positions.size){const id=[...positions].sort((a,b)=>Math.abs(a[1]-100)-Math.abs(b[1]-100))[0][0];activate(id)}},{rootMargin:'-70px 0px -68% 0px',threshold:0});targets.forEach(x=>observer.observe(x))}
  window.addEventListener('hashchange',()=>{const id=decodeURIComponent(location.hash.substring(1));if(id&&$(id)){if($(id).matches('details'))$(id).open=true;activate(id)}});
  if(location.hash){const id=decodeURIComponent(location.hash.slice(1));if($(id)){if($(id).matches('details'))$(id).open=true;setTimeout(()=>$(id).scrollIntoView({block:'start'}),80)}}
})();
