# 문제 기록 — 무엇을 풀어야 올라가나

`notes/gap.md`의 줄 가운데 **올리기를 막는 줄**과 **`notes/keep.md`의 기능을 깨뜨릴 수 있는 줄**만 문제로 올렸다.
Claude가 쓴 초안이다. 무엇을 풀지는 내가 고른다 — 풀 문제 앞의 `[ ]`를 `[x]`로 바꾼다.

명령은 PowerShell, `modernize\bakerydemo`에서 친다. `.venv312`는 4부에서 새로 만들 가상환경이다.

## 먼저 정할 것

- **Django 6의 어느 판으로 가나.** Wagtail 8.1은 Django 6.0과 6.1을 모두 받는다(최신 6.0.11 · 6.1.4). 요청은 「Django 6」까지만 정했다.

## 서로 얽힌 문제

- **문제 1 · 2 · 3 · 4 · 5는 함께 풀어야 한다.** 하나라도 남으면 서버가 뜨지 않아 나머지를 확인할 수 없다.
- **문제 6은 문제 2 다음이다.** 코드가 불러와져야 마이그레이션을 만들 수 있다.
- **문제 7 · 8은 문제 6 다음이다.** DB가 올라가야 검색과 API를 볼 수 있다.
- **문제 10은 가장 먼저다.** 테스트가 있어야 나머지가 풀렸는지 알 수 있다.

## 문제

### [ ] 문제 1 — 판이 서로 묶여 하나씩 올릴 수 없다

- **문제**: Wagtail · Django · Python을 따로 올릴 수 없다. 설치 목록도 옛 범위에 묶여 있다. 올리기를 막는다.
- **근거**: gap P1 · P2 · P3. `requirements/base.txt:1,3,5`. Wagtail 2.16.3은 `Django<4.1`, Wagtail 8.1은 `Django>=5.2` · Python `>=3.11`, Django 6.0은 Python `>=3.12`.
- **완료 상태**: 새 가상환경에 Python 3.12 · Django 6.x · Wagtail 8.1.x가 설치돼 있고 충돌이 없다.
- **확인 방법**:
  - `.\.venv312\Scripts\python.exe -V` → `Python 3.12.x`
  - `.\.venv312\Scripts\python.exe -m pip show wagtail django` → 판 번호
  - `.\.venv312\Scripts\python.exe -m pip check` → `No broken requirements found.`

### [ ] 문제 2 — 없어진 Wagtail 경로와 패널을 불러와 서버가 뜨지 않는다

- **문제**: `wagtail.core.*` · `wagtail.admin.edit_handlers` · 전용 패널 셋(`StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel`)이 Wagtail 5.0에서 없어졌다. 옛 마이그레이션 여덟 파일도 `wagtail.core`를 불러온다. 올리기를 막는다 — 모든 기능이 깨진다.
- **근거**: gap C1 · C2 · C3. `bakerydemo/base/models.py:8-19`, `blog/models.py:13-18`, `breads/models.py:7-14`, `locations/models.py:9-13`, `base/blocks.py:3`, `search/views.py:5`, `urls.py:9`, `settings/base.py:60`, `base/migrations/0001_initial.py:8-9`.
- **완료 상태**: 저장소 어디에도 옛 경로와 옛 패널 이름이 없고, Django 점검이 통과한다.
- **확인 방법**:
  - `git grep -n "wagtail\.core\|edit_handlers\|StreamFieldPanel\|ImageChooserPanel\|SnippetChooserPanel" -- "*.py"` → 결과 없음
  - `.\.venv312\Scripts\python.exe manage.py check` → `System check identified no issues`

### [ ] 문제 3 — 관리 화면 메뉴 모듈(ModelAdmin)이 Wagtail에서 빠졌다

- **문제**: `wagtail.contrib.modeladmin`이 6.0에서 없어졌다. 올리기를 막는다 — 서버가 뜨지 않는다. 쓰는 곳은 관리 화면 메뉴뿐이라, 바깥 패키지 `wagtail-modeladmin`으로 옮길지 Wagtail의 새 방식으로 바꿀지 정해야 한다.
- **근거**: gap C5. `bakerydemo/base/wagtail_hooks.py:1-2,71-72`, `settings/base.py:57`.
- **완료 상태**: `wagtail.contrib.modeladmin`을 불러오는 줄이 없고 서버가 뜬다.
- **확인 방법**:
  - `git grep -n "contrib.modeladmin"` → 결과 없음
  - `.\.venv312\Scripts\python.exe manage.py check` → 통과

### [ ] 문제 4 — 아이콘 패키지가 새 Wagtail에서 뜨지 않는다

- **문제**: `wagtailfontawesome`(마지막 판 2020년)이 없어진 `wagtail.core`와 `pkg_resources`를 불러온다. 올리기를 막을 수 있고, 빼면 바닥글 아이콘(B2)과 경로 표시의 집 아이콘(B3)이 사라진다.
- **근거**: gap P4 · F3. `requirements/base.txt:4`, `settings/base.py:65`, `templates/includes/head.html:30-31`, `templates/includes/footer.html:9-28`, `templates/tags/breadcrumbs.html:11`.
- **완료 상태**: 서버가 뜨고, 바닥글의 아이콘 셋과 경로 표시의 집 아이콘이 원본과 같게 보인다.
- **확인 방법**: 서버를 켜고 `http://127.0.0.1:8040/blog/icelandic-baking/`을 연다 → 위의 집 아이콘과 바닥의 둥근 아이콘 셋이 보인다(빈 네모가 아니다). 원본 서버의 같은 화면과 나란히 놓고 본다.

### [ ] 문제 5 — 서버 시작 때 불러오는 보조 패키지 둘

- **문제**: `django-debug-toolbar` 3.8.1은 조건 없이 불러오는데 최신 판이 `django>=5.2`를 요구한다. `django-dotenv`(마지막 판 2017년)는 `manage.py`가 맨 먼저 불러온다. 둘 중 하나라도 실패하면 서버가 뜨지 않는다. 실제로 실패하는지는 올려 봐야 안다(추측).
- **근거**: gap P5 · P7. `requirements/base.txt:2,5`, `bakerydemo/urls.py:5,23`, `settings/base.py:66,78`, `manage.py:5,9`.
- **완료 상태**: 새 가상환경에서 서버가 경고 없이 뜬다.
- **확인 방법**: `.\.venv312\Scripts\python.exe -Wa manage.py runserver 8040` → 시작 줄이 나오고, 이 두 패키지 이름이 든 에러 · 경고가 없다.

### [ ] 문제 6 — 본문과 DB를 2.16에서 8.1로 넘겨야 한다

- **문제**: 본문 필드(StreamField)의 저장 꼴이 글에서 JSON으로 바뀌어 새 마이그레이션이 필요하다. Wagtail 자체의 DB 구조도 여섯 판을 한 번에 건넌다. 페이지 31 · 이미지 37(A10)과 본문이 있는 모든 화면이 걸려 있다.
- **근거**: gap C6 · D1 · D2. `base/models.py:124,174,306,350`, `blog/models.py:71`, `breads/models.py:101`, `locations/models.py:142`.
- **완료 상태**: 빠진 마이그레이션이 없고, 올린 DB의 페이지가 31 · 이미지가 37이며, 블로그 글의 본문이 원본과 같다.
- **확인 방법**:
  - 먼저 `Copy-Item bakerydemodb ..\bakerydemodb.before`로 DB를 복사해 둔다
  - `.\.venv312\Scripts\python.exe manage.py makemigrations --check --dry-run` → `No changes detected`
  - `.\.venv312\Scripts\python.exe manage.py shell -c "from wagtail.models import Page; from wagtail.images.models import Image; print(Page.objects.count(), Image.objects.count())"` → `31 37`
  - `http://127.0.0.1:8040/blog/icelandic-baking/`의 본문을 원본과 견준다

### [ ] 문제 7 — 검색이 깨질 수 있다

- **문제**: 검색어 집계 `Query`가 자리를 옮겨 검색 화면이 불러오지 못한다(확인). 검색 기능이 바깥 라이브러리로 옮겨 가 색인을 다시 만들어야 할 수 있다(추측). 검색(A7 · B10)과 API의 `?search=`(B19)가 걸려 있다.
- **근거**: gap C4 · D3 · D4. `bakerydemo/search/views.py:6,38-41`, `settings/base.py:179-184`.
- **완료 상태**: `bread`를 검색하면 원본과 같은 6개가 나온다.
- **확인 방법**: `http://127.0.0.1:8040/search/?q=bread` → `Bread Bagel` · `Bread Black bread` · `Blog post:` 4개. `?q=reykjavik` → `Location: Reykjavik`. `?q=zzzzqq` → `No results found`.

### [ ] 문제 8 — API 응답이 달라질 수 있다

- **문제**: v2 API는 8.1에 남아 있지만, 여섯 판을 건너므로 항목 이름과 값이 그대로인지 올려 봐야 안다(추측). A9 · B17~B19가 걸려 있다.
- **근거**: gap D5. `bakerydemo/api.py:1-15`.
- **완료 상태**: `/api/v2/pages/`의 `total_count`가 30이고, 항목의 이름과 값이 원본 응답과 같다.
- **확인 방법**: 올리기 전에 원본 응답을 파일로 남긴다 — `curl.exe -s http://127.0.0.1:8040/api/v2/pages/ -o ..\api-pages.before.json`. 올린 뒤 같은 명령으로 `..\api-pages.after.json`을 받아 `Compare-Object (Get-Content ..\api-pages.before.json) (Get-Content ..\api-pages.after.json)` → 차이 없음.

### [ ] 문제 9 — 모바일 메뉴(☰)가 지원 끝난 JS에 기댄다

- **문제**: ☰ 단추가 jQuery 1.12.4와 bootstrap.js 3.3.7에 기댄다. 판 올리기는 막지 않지만 요청의 「지원 끝난 프런트」에 해당하고, JS를 바꾸면 A2가 깨질 수 있다. 이번에 바꿀지, 그대로 둘지 정해야 한다.
- **근거**: gap F1. `templates/includes/header.html:8`, `templates/base.html:42-43`.
- **완료 상태**: 좁은 창에서 ☰를 누르면 메뉴 여섯 개가 펼쳐지고, 다시 누르면 접힌다.
- **확인 방법**: 브라우저 창 폭을 좁히고(약 760px 아래) ☰를 누른다. 이 줄은 원본에서도 아직 직접 눌러 보지 않았다 — 원본부터 먼저 눌러 본다.

### [ ] 문제 10 — 테스트가 하나도 없다

- **문제**: 올리다 깨져도 무엇이 깨졌는지 알려 줄 것이 없다. 예제 데이터 파일을 테스트에 쓰려면 새 판에서는 페이지마다 언어 값이 있어야 하는데 이 파일에는 없다. 영업 상태 문구(A6)는 현재 시각에 따라 바뀌어 기대값이 흔들린다.
- **근거**: gap D7 · C10. 저장소에 테스트 파일 없음, `bakerydemo/base/fixtures/bakerydemo.json`, `bakerydemo/locations/models.py:185-197`.
- **완료 상태**: `notes/keep.md`의 줄마다 테스트가 있고, 올리기 **전** 원본에서 모두 통과한다.
- **확인 방법**: `.\.venv\Scripts\python.exe manage.py test` → 모두 통과. 올린 뒤 `.\.venv312\Scripts\python.exe manage.py test` → 같은 테스트가 고치지 않은 채로 모두 통과.

## 올리지 않은 줄

| gap 줄 | 올리지 않은 이유 |
|---|---|
| P6 Pillow | 올리기를 막지 않는다. Wagtail 8.1이 `Pillow>=9.1.0`만 요구해 새 가상환경에서 최신 판이 함께 깔린다 |
| P8 배포용 설치 목록 | 개발 환경 올리기와 유저 기능에 영향이 없다. 배포는 이 챌린지의 완료 조건에 없다 |
| C7 `BASE_URL` | 유저 기능이 아니다(관리자 알림 메일의 주소). 문제 2를 풀 때 이름만 바꾸면 된다 |
| C8 `USE_L10N` | 깨진다는 근거가 없다. 날짜 · 시각 표기는 문제 10의 테스트가 지켜 준다 |
| C9 배포 설정 | P8과 같다 |
| C11 태그 정렬 | 새 django-taggit에도 비교 기능이 있는 것을 확인했다 |
| T1 userbar · T2 템플릿 태그 · T4 문의 폼 | 깨진다는 근거를 찾지 못했다. 테스트가 지켜 준다 |
| T3 그림 품질 | 기능이 아니라 그림의 미세한 차이다. 완료 확인 때 화면을 원본과 견주며 본다 |
| F2 IE8용 JS | 지금 브라우저에서 실행되지 않는 줄이다 |
| F4 구글 지도 | 판 올리기와 무관한 외부 서비스다 |
| D6 사이트맵 | DB의 언어가 하나라 그대로일 것이다. 테스트가 지켜 준다 |
