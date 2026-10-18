"""Second pass: closer espejo reading layout. Run after build.py."""
from pathlib import Path
from bs4 import BeautifulSoup
ROOT=Path(__file__).parent
p=ROOT/'index.html'
soup=BeautifulSoup(p.read_text(encoding='utf8'),'html.parser')

def frag(markup):return BeautifulSoup(markup,'html.parser')

# Replace invented feature navigation with recognizable NamuWiki structure.
nav=soup.select_one('.nav-links')
nav.clear()
for block in frag('''
<a href="#rail-recent" class="nav-core"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8"/><path d="M12 5v7l4 3"/></svg>최근 변경</a>
<a href="#rail-discuss" class="nav-core"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5h16v12H8l-4 3V5Z"/><path d="M8 9h8m-8 4h5"/></svg>최근 토론</a>
<details class="nav-special"><summary><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="7" width="16" height="13" rx="2"/><path d="M8 7V4h8v3M4 12h16"/></svg> 특수 기능 <span class="nav-chevron">▾</span></summary><div class="special-popover"><a href="#toc">문서 목차</a><a href="#s2-a">Android 설치</a><a href="#s2-b">iOS 설치</a><a href="#s5">문제 해결</a><button id="shareNav" type="button">문서 링크 복사</button></div></details>
''').contents[:]:
 nav.append(block)

# Article title tool cluster aligns right of h1 as on actual reading pages.
title=soup.select_one('.title-row')
tool=frag('''<div class="document-tools" aria-label="문서 도구">
<button type="button" id="favoriteButton" title="즐겨찾기" aria-label="즐겨찾기 등록">☆</button>
<button type="button" id="btnTocTop" title="문서 목차" aria-label="목차로 이동">☷</button>
<button type="button" id="btnCopyLink" title="문서 링크 복사" aria-label="문서 링크 복사">↗</button>
<button type="button" id="btnAllFaq" title="FAQ 모두 접기" aria-label="FAQ 접기">▤</button>
</div>''').find('div')
title.append(tool)
actions=soup.select_one('.article-actions')
actions.decompose()
meta=soup.select_one('.document-submeta')
meta.clear()
meta.append('최근 수정 시각 : 2026-10-18 (안내 원문 기준)')
# Create realistic breathing space as in original wiki's title and category separation.
article_top=soup.select_one('.article-top')
article_top.insert_after(frag('<div class="ad-gap" aria-hidden="true"></div>').find('div'))
# Content is always ahead of the outline in a standard article.
supported=soup.select_one('.wiki-document .supported-line')
if supported:
 supported.extract()
 soup.select_one('.category-line').insert_after(supported)
# Discard made-up faux banner. Replace with a compact one-line wiki notice.
box=soup.select_one('.wiki-infobox')
box.clear()
for ch in frag('''<div class="infobox-icon">!</div><div class="infobox-message"><strong>공지 다 읽고 질문해라</strong><span>모바일 운영체제에 맞는 항목을 선택하고 순서대로 진행하면 됨.</span></div>''').contents[:]:box.append(ch)
# Use actual right rail information architecture; local links, no fake live information.
rail=soup.select_one('.right-rail')
rail.clear()
rail_frag=frag('''
<section id="rail-recent" class="rail-box"><div class="rail-heading"><strong>최근 변경</strong><a href="#toc" aria-label="문서 목차 열기">더 보기 ›</a></div><div class="rail-events">
<a href="#s0"><span class="rail-entry-title">지니TV 외부 앱 설치 및 홈 화면 변경</span><span class="rail-entry-sub">문서 안내 · 0. 개요</span></a>
<a href="#s2-a"><span class="rail-entry-title">Android 원격 설치</span><span class="rail-entry-sub">문서 항목 · 2-A</span></a>
<a href="#s2-b"><span class="rail-entry-title">iOS 원격 설치</span><span class="rail-entry-sub">문서 항목 · 2-B</span></a>
<a href="#s3"><span class="rail-entry-title">두 번째 초기화</span><span class="rail-entry-sub">문서 항목 · 3</span></a>
<a href="#s4"><span class="rail-entry-title">홈 화면 변경</span><span class="rail-entry-sub">문서 항목 · 4</span></a>
</div></section>
<section id="rail-discuss" class="rail-box"><div class="rail-heading"><strong>최근 토론</strong><a href="#s5">전체 ›</a></div><div class="rail-events rail-compact"><a href="#s5">설치 문제 해결 및 자주 묻는 질문</a><a href="#faq-1">관리자 모드에 진입하지 못할 때</a><a href="#faq-2">Google Play에 TV가 표시되지 않을 때</a></div></section>
<section class="rail-box rail-toc-box"><div class="rail-heading"><strong>문서 목차</strong><a href="#toc">펼치기 ›</a></div><ol class="rail-toc"></ol></section>
''')
for ch in rail_frag.contents[:]:rail.append(ch)
rail_list=rail.select_one('.rail-toc')
for link in soup.select('.toc-list > li.toc-depth-1 > a'):
 li=soup.new_tag('li');a=soup.new_tag('a',href=link.get('href',''));a.string=link.get_text(' ',strip=True);li.append(a);rail_list.append(li)
# Rename other navigation and action semantics.
soup.select_one('#openMenu')['title']='문서 목차'
soup.select_one('.nav-search input')['placeholder']='여기에서 검색'
soup.select_one('.article-index .toc-header strong').string='목차'
# Footer should not show technical implementation details inside the wiki document.
footer=soup.select_one('.article-footer')
footer.clear()
for ch in frag('''<div>본 문서의 내용은 지니TV 외부 앱 설치 안내를 정리한 것입니다.</div><div class="footer-small"><a href="#top">위로</a> · <a href="#toc">목차</a> · <a href="#s5">질문 및 문제 해결</a></div>''').contents[:]:footer.append(ch)
# add code for favorite functionality (actually changes the favorite state locally)
script=soup.new_tag('script')
script.string='''
document.addEventListener('DOMContentLoaded', () => {
 const btn=document.getElementById('favoriteButton');
 let isSaved=false;
 try{isSaved=localStorage.getItem('genietv-wiki-favorite')==='yes'}catch(e){}
 const render=()=>{btn.textContent=isSaved?'★':'☆';btn.setAttribute('aria-pressed',String(isSaved));btn.title=isSaved?'즐겨찾기 해제':'즐겨찾기 등록'};
 btn.addEventListener('click',()=>{isSaved=!isSaved;try{localStorage.setItem('genietv-wiki-favorite',isSaved?'yes':'no')}catch(e){}render()});render();
});
'''
soup.body.append(script)
p.write_text(str(soup),encoding='utf8')
print('Refined',p)
