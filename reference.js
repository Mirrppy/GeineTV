(()=>{'use strict';
const $=id=>document.getElementById(id);
function jump(id){const el=$(id);if(el){el.scrollIntoView({behavior:'smooth',block:'start'});history.replaceState(null,'','#'+id)}}
const toggle=$('shortcutToggle'),body=$('shortcutInner');
toggle?.addEventListener('click',()=>{body.hidden=!body.hidden;toggle.setAttribute('aria-expanded',String(!body.hidden));toggle.textContent=body.hidden?'[ 펼치기 ]':'[ 펼치기 · 접기 ]'});
$('randomSection')?.addEventListener('click',()=>{const sections=[...document.querySelectorAll('h2.wiki-heading[id]')];if(sections.length)jump(sections[Math.floor(Math.random()*sections.length)].id)});
$('requestEdit')?.addEventListener('click',()=>jump('s5'));
$('discussionJump')?.addEventListener('click',()=>jump('s5'));
$('historyJump')?.addEventListener('click',()=>jump('s6'));
$('moreActions')?.addEventListener('click',()=>jump('toc'));
$('accountButton')?.addEventListener('click',()=>jump('s0'));
// Wrap heading sections using the standard wiki hierarchy so each arrow actually collapses content.
const doc=document.querySelector('.wiki-document');
const hs=[...doc.querySelectorAll('h2.wiki-heading,h3.wiki-subheading')];
const rank=h=>h.tagName==='H2'?2:3;
for(let i=hs.length-1;i>=0;i--){
 const h=hs[i],wrapper=document.createElement('div');wrapper.className='heading-content';wrapper.id=h.id+'-content';
 let el=h.nextSibling;
 while(el){if(el.nodeType===1&&el.matches('h2.wiki-heading,h3.wiki-subheading')&&rank(el)<=rank(h))break;
 const next=el.nextSibling;wrapper.appendChild(el);el=next;}
 h.after(wrapper);
 const b=h.querySelector('.heading-collapse'); b?.setAttribute('aria-controls',wrapper.id);
 
 function setFold(collapsed){
  wrapper.hidden=collapsed;h.dataset.collapsed=String(collapsed);
  b?.setAttribute('aria-expanded',String(!collapsed));
  b?.setAttribute('aria-label',collapsed?'문단 펼치기':'문단 접기');
 }
 setFold(false);
 b?.addEventListener('click',()=>setFold(!wrapper.hidden));
 
}
// A TOC / in-page link must unfold its hidden ancestors before jumping.
function revealDestination(el){
 if(!el)return;
 if(el.matches?.('h2.wiki-heading,h3.wiki-subheading')){
  const own=document.getElementById(el.id+'-content');
  if(own?.hidden){own.hidden=false;el.dataset.collapsed='false';const b=el.querySelector('.heading-collapse');
   b?.setAttribute('aria-expanded','true');b?.setAttribute('aria-label','문단 접기');}
 }
 for(let ancestor=el.parentElement;ancestor;ancestor=ancestor.parentElement){
  if(ancestor.classList?.contains('heading-content')&&ancestor.hidden){
   ancestor.hidden=false;
   const head=document.getElementById(ancestor.id.replace(/-content$/,''));
   if(head){head.dataset.collapsed='false';const button=head.querySelector('.heading-collapse');
    button?.setAttribute('aria-expanded','true');button?.setAttribute('aria-label','문단 접기');}
  }
 }
}
document.addEventListener('click',e=>{
 const link=e.target.closest('a[href^="#"]');
 if(!link)return;const id=decodeURIComponent(link.getAttribute('href').slice(1));
 if(id)revealDestination(document.getElementById(id));
},true);
window.addEventListener('hashchange',()=>{
 const id=decodeURIComponent(location.hash.slice(1));const target=document.getElementById(id);
 if(target){revealDestination(target);requestAnimationFrame(()=>target.scrollIntoView({block:'start'}));}
});
if(location.hash){revealDestination(document.getElementById(decodeURIComponent(location.hash.slice(1))))}
// Local-only editable text via wiki edit control. No fake external wiki editing endpoint.
const modal=$('editDialog'),txt=$('editText');let editorHeading=null;
function secStorage(id){return 'genie-wiki-local-section-'+id}
// Keep nested subsection headings and links intact when editing a parent section.
function ownContent(container){return [...container.children].filter(e=>!e.matches('.wiki-heading,.wiki-subheading,.heading-content'))}
function sourceText(container){return ownContent(container).map(e=>e.innerText||e.textContent||'').join('\n').trim()}
function setText(container,text){
 const nodes=ownContent(container); const block=document.createElement('div'); block.className='wiki-local-edit';
 for(const line of text.split('\n')){const p=document.createElement('p');p.textContent=line;block.append(p)}
 if(nodes.length){nodes[0].before(block);nodes.forEach(n=>n.remove())}else{container.prepend(block)}
}
for(const h of hs){const container=$(h.id+'-content');let saved=null;try{saved=localStorage.getItem(secStorage(h.id))}catch(e){}
 if(saved!==null&&saved!==undefined)setText(container,saved);
 h.querySelector('.heading-edit')?.addEventListener('click',()=>{editorHeading=h;txt.value=sourceText(container);modal.showModal()});
}
$('editSave')?.addEventListener('click',()=>{if(!editorHeading)return;const container=$(editorHeading.id+'-content');setText(container,txt.value);try{localStorage.setItem(secStorage(editorHeading.id),txt.value)}catch(e){}modal.close()});
$('editReset')?.addEventListener('click',()=>{if(!editorHeading)return;try{localStorage.removeItem(secStorage(editorHeading.id))}catch(e){}location.reload()});
})();
