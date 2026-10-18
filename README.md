# 지니TV 안내 — 나무위키 espejo 레이아웃 재현 v2

원본 `지니티비뚫기.txt` 내용을 위키식 문서로 렌더링하는 독립적인 정적 웹사이트입니다. 공식 나무위키 페이지나 공식 지니TV 사이트가 아닙니다.

## 실행

- **단일 파일:** `standalone.html`을 브라우저에서 열기
- **소스 버전:** `index.html`을 브라우저에서 열기 (`styles.css`, `app.js`와 같은 폴더 필요)
- **로컬 서버:** `python -m http.server 8000`

## 소스 수정

내용을 수정할 때는 `지니티비뚫기.txt`를 편집한 뒤 아래 두 명령을 순서대로 실행합니다.

```bash
python build.py
python refine_espejo.py
```

이후 독립 실행형 파일도 갱신하려면 아래를 실행합니다.

```python
from pathlib import Path
import re
root=Path('.')
s=(root/'index.html').read_text(encoding='utf-8')
s=re.sub(r'<link\b[^>]*\bhref="styles\.css"[^>]*>', lambda m:'<style>\n'+(root/'styles.css').read_text(encoding='utf-8')+'\n</style>',s,count=1)
s=re.sub(r'<script\b[^>]*\bsrc="app\.js"[^>]*>\s*</script>',lambda m:'<script>\n'+(root/'app.js').read_text(encoding='utf-8')+'\n</script>',s,count=1)
(root/'standalone.html').write_text(s,encoding='utf-8')
```

## 동작

- 문단 목차 및 이동, 모바일 메뉴
- 문서 내 검색 (Ctrl/⌘+K)
- 즐겨찾기(브라우저 저장), 링크 복사, 다크 모드
- FAQ 일괄 접기/펼치기
- Android/iOS 앱 설치 링크

`python check_release.py`로 검색/목차/FAQ/모바일 넘침 등의 회귀 테스트를 수행할 수 있습니다.
