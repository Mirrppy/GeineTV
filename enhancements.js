
(()=>{'use strict';
const toggle=document.getElementById('notesToggle'), notes=document.getElementById('notesBody');
if(toggle&&notes)toggle.addEventListener('click',()=>{notes.hidden=!notes.hidden;toggle.textContent=notes.hidden?'[펼치기]':'[접기]';toggle.setAttribute('aria-expanded',String(!notes.hidden))});
// Search/click within folded sections must unfold all hidden containers without changing original links.
function reveal(el){for(let p=el;p;p=p.parentElement){if(p.classList?.contains('heading-content')&&p.hidden){p.hidden=false;const h=document.getElementById(p.id.replace(/-content$/,''));if(h){h.dataset.collapsed='false';const b=h.querySelector('.heading-collapse');if(b)b.setAttribute('aria-expanded','true')}}}}
for(const a of document.querySelectorAll('a[href^="#"]'))a.addEventListener('click',()=>{const id=decodeURIComponent(a.hash.slice(1));const el=document.getElementById(id);if(el)reveal(el)},true);
// User footnote/cameo is an internal anchor only.
})();
