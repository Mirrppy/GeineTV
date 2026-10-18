from pathlib import Path
import html,re,json
ROOT=Path(__file__).parent
raw=(ROOT/'지니티비뚫기.txt').read_text(encoding='utf-8-sig')
lines=raw.splitlines()
sections=[]
active_section=None
main_names={}
main_id={'0':'s0','1':'s1','2':'s2','2-A':'s2-a','2-B':'s2-b','3':'s3','4':'s4','5':'s5','6':'s6'}
seen_sub={}
parts=[]; stack=[]; inside_faq=False; faq_count=0

def esc(s):return html.escape(s,quote=True)
def inline(s):
    s=esc(s)
    url_re=r'(https?://[^\s]+)'
    s=re.sub(url_re, lambda m: f'<a class="ext-link" href="{m.group(1)}" target="_blank" rel="noopener noreferrer">{m.group(1)}</a><span class="external-icon" aria-label="외부 링크">↗</span>',s)
    s=s.replace('Android → 2-A','<a href="#s2-a">Android → 2-A</a>')
    s=s.replace('iOS → 2-B','<a href="#s2-b">iOS → 2-B</a>')
    s=s.replace('【 3. 공통 — 두 번째 초기화 】','<a href="#s3">【 3. 공통 — 두 번째 초기화 】</a>')
    return s

def close_faq():
    global inside_faq
    if inside_faq:
        parts.append('</div></details>')
        inside_faq=False

def section(title):
 global active_section
 close_faq()
 m=re.match(r'^(0|1|2|2-A|2-B|3|4|5|6)\.\s*(.*)$',title)
 if m:
  no,label=m.groups();key=main_id[no];disp=label
  if no in ['2-A','2-B']:level=2
  else:level=1
  num=no+'.'
 else:
  key='repeat';label=title;num='';level=2
 active_section=key
 sections.append(dict(id=key,num=num,title=label,level=level))
 parts.append(f'<section class="article-section" data-section="{key}"><h2 id="{key}" class="wiki-heading"><a class="heading-anchor" href="#{key}" aria-label="이 문단 링크 복사">{esc(num)}</a> {esc(label)}<a class="heading-jump" href="#{key}" aria-label="이 문단으로 연결">#</a></h2></section>')

def subhead(text):
 close_faq()
 m=re.match(r'^([\d]+(?:-[AB])?(?:-\d+)?)\.\s*(.*)',text)
 if m:
  no,label=m.groups();key='sub-'+no.lower().replace('-','-');num=no+'.'
 else:
  label=text;num='';slug={'준비물':'prep','전체 진행 순서':'flow','Android 원격 설치 준비 완료':'android-ready','iOS 원격 설치 준비 완료':'ios-ready','확인 사항':'check','항상':'always','한 번만':'once'}.get(label, 'h'+str(len(sections)))
  key=(active_section or 'root')+'-'+slug
 if key in seen_sub:
  seen_sub[key]+=1;key+='-'+str(seen_sub[key])
 else:seen_sub[key]=1
 sections.append(dict(id=key,num=num,title=label,level=3,parent=active_section))
 parts.append(f'<h3 id="{key}" class="wiki-subheading"><a href="#{key}" class="heading-anchor">{esc(num)}</a> {esc(label)} <a href="#{key}" class="heading-jump" aria-label="이 문단으로 연결">#</a></h3>')

def line_to_html(line):
 s=line.strip()
 if not s:return
 if re.match(r'^[①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮]',s):
  return f'<div class="wiki-step"><span class="step-num">{s[0]}</span><span>{inline(s[1:].strip())}</span></div>'
 if s.startswith('•') or s.startswith('・'):
  return f'<div class="wiki-bullet"><span class="bullet-dot">•</span><span>{inline(s[1:].strip())}</span></div>'
 if s.startswith('※'):
  return f'<div class="wiki-notice"><span class="notice-icon">※</span><div>{inline(s[1:].strip())}</div></div>'
 if s=='↓':
  return '<div class="flow-arrow">↓</div>'
 if s.startswith('Q.'):
  return ''
 if s.startswith('A.'):
  return f'<p class="faq-answer-lead">{inline(s)}</p>'
 if s.startswith('http'):
  return f'<p class="direct-url">{inline(s)}</p>'
 if '→' in s and ('Android' in s or 'iOS' in s):
  return f'<p class="route-link">{inline(s)}</p>'
 if s in ['1차 초기화','2차 초기화','Google 계정 로그인','스마트폰으로 앱 원격 설치 요청','추가 앱 설치 및 홈 화면 변경']:
  return f'<div class="flow-step">{inline(s)}</div>'
 if s.startswith('　') or line.startswith('　'):
  return f'<p class="indented">{inline(s)}</p>'
 return f'<p>{inline(s)}</p>'

for i,line in enumerate(lines):
 s=line.strip()
 if not s or s.startswith('━━━━'):continue
 if i==0:
  parts.append('<div class="supported-line">'+inline(s)+'</div>')
  continue
 m=re.match(r'^【\s*(.*?)\s*】$',s)
 if m:
  section(m.group(1));continue
 if s.startswith('■ '):
  subhead(s[2:].strip());continue
 if s.startswith('Q.'):
  close_faq();faq_count+=1
  title=s[2:].strip();key=f'faq-{faq_count}'
  sections.append(dict(id=key,num='',title=title,level=4,parent='s5'))
  parts.append(f'<details class="faq-item" open id="{key}"><summary><span class="faq-q">Q.</span><span>{inline(title)}</span><span class="faq-caret" aria-hidden="true">▾</span></summary><div class="faq-body">')
  inside_faq=True;continue
 result=line_to_html(line)
 if result:parts.append(result)
close_faq()

# Non-nested top-level section open/close in fragment is visually harmless, but simplify to all div flow.
body='\n'.join(parts)
body=body.replace('</section>','') # opening tags remain wrappers; headings nested, does not affect layout
body=body.replace('<section class="article-section"','<div class="article-section"')
# fix implicit div wrappers by removing wrappers, retain h2 marker parent on heading
body=re.sub(r'<div class="article-section" data-section="([^"]+)">','',body)

# Index built manually to keep exact name text.
headings=[x for x in sections if x['level']<=3]
toc_items=[]
for x in headings:
 level=x['level']
 if level==3 and not x['num'] and x['title'] in ['항상','한 번만']:continue
 toc_items.append(f'<li class="toc-depth-{level}"><a href="#{x["id"]}"><span class="toc-num">{esc(x["num"])}</span>{esc(x["title"])}</a></li>')
toc='\n'.join(toc_items)
search_items=[dict(id=x['id'],title=x['title'],num=x['num'],level=x['level']) for x in sections]

# logo asset made as geometric node motif, no external download
logo_svg='''<svg class="logo-mark" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 42 42" fill="none" stroke="currentColor" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20.5 10.5V23m0 0L9 13m11.5 10L34 13m-13.5 10L8 31m12.5-8L34 31"/><circle cx="20.5" cy="7" r="3.5"/><circle cx="6.5" cy="11" r="3.5"/><circle cx="35" cy="11" r="3.5"/><circle cx="6" cy="33" r="3.5"/><circle cx="35" cy="33" r="3.5"/><circle cx="20.5" cy="24" r="4"/></svg>'''

page='''<!doctype html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <meta name="color-scheme" content="light dark">
  <meta name="description" content="지니TV 셋톱박스에서 외부 브라우저 및 Projectivy Launcher를 설치하고 홈 화면을 변경하는 방법을 안내하는 위키형 문서">
  <title>지니TV 외부 앱 설치 및 홈 화면 변경 - 나무위키형 가이드</title>
  <link rel="stylesheet" href="styles.css">
</head>
<body id="top">
<header class="site-header">
  <div class="nav-inner">
    <button class="mobile-menu nav-icon-btn" id="openMenu" title="문서 메뉴" aria-label="문서 메뉴 열기" aria-expanded="false"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16"/></svg></button>
    <a href="#top" class="nav-logo" aria-label="문서 맨 위로">__LOGO__<span class="logo-word">나무위키</span></a>
    <nav class="nav-links" aria-label="사이트 메뉴"><a href="#toc"><svg viewBox="0 0 24 24"><path d="M4 5h16M4 12h16M4 19h16"/></svg> 목차</a><a href="#s2-a"><svg viewBox="0 0 24 24"><rect x="6" y="2" width="12" height="20" rx="2"/><path d="M10 19h4"/></svg> Android</a><a href="#s2-b"><svg viewBox="0 0 24 24"><rect x="6" y="2" width="12" height="20" rx="2"/><path d="M10 19h4"/></svg> iOS</a><button id="shareNav" title="문서 주소 복사"><svg viewBox="0 0 24 24"><path d="M15 8a3 3 0 1 0 0-6 3 3 0 0 0 0 6Zm-9 7a3 3 0 1 0 0-6 3 3 0 0 0 0 6Zm9 7a3 3 0 1 0 0-6 3 3 0 0 0 0 6ZM8.8 11.5l3.5-4.1M8.8 14l3.5 4"/></svg> 공유</button></nav>
    <div class="nav-search" id="searchRoot" role="search"><div class="search-input-wrap"><input type="search" id="siteSearch" placeholder="여기에서 검색" autocomplete="off" aria-label="문서 내 검색" aria-expanded="false" aria-controls="searchResults"><kbd class="shortcut">⌘ K</kbd><button id="searchButton" aria-label="검색 실행"><svg viewBox="0 0 24 24"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m15.5 15.5 5 5"/></svg></button></div><div id="searchResults" class="search-results" hidden role="listbox"></div></div>
    <button id="themeButton" class="nav-icon-btn theme-button" title="테마 전환" aria-label="다크 모드 전환"><svg viewBox="0 0 24 24"><path d="M20.3 15.3A8.5 8.5 0 0 1 8.7 3.7 8.5 8.5 0 1 0 20.3 15.3Z"/></svg></button>
  </div>
</header>
<div class="mobile-drawer-backdrop" id="drawerBackdrop" hidden></div>
<aside class="mobile-drawer" id="mobileDrawer" aria-label="모바일 목차" aria-hidden="true"><div class="drawer-header"><span>문서 목차</span><button id="closeMenu" aria-label="메뉴 닫기">✕</button></div><ol class="drawer-list">__TOC__</ol><div class="drawer-bottom"><button id="drawerTheme">테마 전환</button><button id="drawerShare">링크 복사</button></div></aside>

<div class="page-shell">
 <main class="article-panel" id="article">
  <div class="article-top">
    <div class="title-row"><h1>지니TV 외부 앱 설치 및 홈 화면 변경</h1></div>
    <div class="document-submeta"><span>지니TV 셋톱박스 외부 앱 설치 안내</span><span class="middle-dot">·</span><span>원본 안내문 기반</span></div>
    <div class="article-actions" aria-label="문서 도구"><span class="act-btn active" aria-current="page">문서</span><button class="act-btn" id="btnTocTop" type="button">목차</button><button class="act-btn" id="btnCopyLink" type="button">공유</button><button class="act-btn icon" id="btnAllFaq" type="button" title="FAQ 모두 접기">FAQ 접기</button></div>
  </div>
  <div class="article-body">
   <div class="category-line"><span>분류:</span> <a href="#s0">안내</a><span class="category-sep">·</span><a href="#s1">지니TV</a><span class="category-sep">·</span><a href="#s2">외부 앱 설치</a></div>
   <div class="wiki-infobox"><div class="infobox-label">안내</div><div class="infobox-message"><strong>공지 다 읽고 질문해라</strong><span>Android와 iOS는 각자 해당하는 원격 설치 항목을 확인.</span></div></div>
   <div class="article-index" id="toc"><div class="toc-header"><strong>목차</strong><button class="toc-toggle" id="tocToggle" aria-expanded="true" aria-controls="tocList">[접기]</button></div><ol id="tocList" class="toc-list">__TOC__</ol></div>
   <div class="wiki-document">__BODY__</div>
  </div>
  <footer class="article-footer"><div>본 문서는 제공된 <code>지니티비뚫기.txt</code>를 바탕으로 구성한 단일 안내 문서입니다.</div><div class="footer-small"><a href="#top">맨 위로</a> · <a href="#toc">목차로</a> · <a href="#s5">문제 해결</a></div></footer>
 </main>
 <aside class="right-rail" aria-label="문서 사이드바"><section class="rail-box"><div class="rail-heading"><strong>목차</strong><a href="#toc">[전체]</a></div><ol class="rail-toc">__RAIL__</ol></section><section class="rail-box quick-nav"><div class="rail-heading"><strong>바로가기</strong></div><div><a href="#s0">개요 및 준비물</a><a href="#s2-a">Android 설치</a><a href="#s2-b">iOS 설치</a><a href="#s3">2차 초기화</a><a href="#s5">문제 해결 FAQ</a></div></section><section class="rail-box rail-hint"><div class="rail-heading"><strong>이 문서</strong></div><p>총 __TOTAL__개 문단</p><p>OS별 설치 방법 · 2회 초기화 · 문제 해결</p></section></aside>
</div>
<div class="float-controls" aria-label="페이지 이동"><button id="floatToc" aria-label="목차로 이동" title="목차"><svg viewBox="0 0 24 24"><path d="M4 6h16M4 12h16M4 18h16"/></svg></button><button id="floatTop" aria-label="맨 위로" title="맨 위로"><svg viewBox="0 0 24 24"><path d="m5 14 7-7 7 7"/></svg></button><button id="floatBottom" aria-label="맨 아래로" title="맨 아래로"><svg viewBox="0 0 24 24"><path d="m5 10 7 7 7-7"/></svg></button></div>
<div id="toast" class="toast" aria-live="polite"></div>
<script>window.__SEARCH_INDEX__=/*SEARCH_DATA*/;</script>
<script src="app.js" defer></script>
</body></html>'''
rail='\n'.join(f'<li><a href="#{x["id"]}">{esc(x["num"])} {esc(x["title"])}</a></li>' for x in sections if x['level'] in (1,2) and x['id']!='repeat')
page=page.replace('__LOGO__',logo_svg).replace('__BODY__',body).replace('__TOC__',toc).replace('__RAIL__',rail).replace('__TOTAL__',str(len(sections))).replace('/*SEARCH_DATA*/',json.dumps(search_items,ensure_ascii=False))
(ROOT/'index.html').write_text(page,encoding='utf-8')
print('Built page:',len(sections),'headings;',faq_count,'FAQ; ',len(page),'chars, original',len(raw),'chars')
