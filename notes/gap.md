# 차이 분석 — 지금 판에서 Wagtail 8.1 · Django 6 · Python 3.12까지

찾기만 했다. 코드는 고치지 않았고, 아무것도 설치하지 않았다(2026-12-09).

## 지금 판과 목표 판

| 구성 | 지금(설치된 판) | 목표 | 목표 판이 요구하는 것 |
|---|---|---|---|
| Python | 3.10.22 | 3.12 | Wagtail 8.1은 Python 3.11 이상, Django 6.0은 3.12 이상 |
| Django | 4.0.10 | 6 | Wagtail 8.1은 Django 5.2 · 6.0 · 6.1과 함께 쓴다. 최신은 6.0.11 · 6.1.4 |
| Wagtail | 2.16.3 | 8.1 | 최신 8.1.1 |

근거의 출처:

- **설치된 판** — `.venv\Lib\site-packages`의 설치 기록, `..\setup\lock-2022.txt`
- **요구 범위** — PyPI의 패키지 정보(`requires_python` · `requires_dist`)를 2026-12-09에 읽었다
- **지원 표 · 릴리스 노트** — Wagtail 저장소의 `docs/releases/upgrading.md`와 판마다의 릴리스 노트(「Upgrade considerations」 절)
- **화면** — 켜 둔 원본 서버(`http://127.0.0.1:8040`)의 응답

「확인」 칸: **확인** = 위 출처에서 직접 읽었다. **추측** = 올려 보지 않아 실제로 깨지는지는 모른다.
「기능」 칸의 번호는 `notes/keep.md`의 줄 번호다.

## 표

| # | 구분 | 무엇이 | 올리기를 막나 · 깨질 수 있는 기능 | 근거 | 확인 |
|---|---|---|---|---|---|
| P1 | 패키지 | Wagtail · Django · Python이 서로 묶여 있다 | **막는다.** 셋 가운데 하나만 먼저 올릴 수 없다. Wagtail 2.16.3은 `Django<4.1,>=3.2`, Wagtail 8.1은 `Django>=5.2` · Python `>=3.11`, Django 6.0은 Python `>=3.12` | PyPI `wagtail 2.16.3` · `wagtail 8.1` · `Django 6.0`의 요구 범위. 지원 표: 2.16 → Django 3.2 · 4.0 / Python 3.7~3.10, 8.1 → Django 5.2 · 6.0 · 6.1 / Python 3.11~3.15 | 확인 |
| P2 | 패키지 | 설치 목록이 2.16에 묶여 있다 | **막는다.** `Django>=4.0,<4.1` · `wagtail>=2.16,<2.17` · `django-debug-toolbar>=3.2,<4` | `requirements/base.txt:1,3,5` | 확인 |
| P3 | 패키지 | Wagtail이 끌고 오는 패키지 여덟이 8.1의 요구보다 낮다 | **막는다**(Wagtail과 함께 올라간다). 설치 → 8.1 요구: django-modelcluster 5.3 → `>=6.5`, django-taggit 2.1.0 → `>=5.0`, django-treebeard 4.7.1 → `>=4.8`, djangorestframework 3.15.1 → `>=3.18.0`, django-filter 21.1 → `>=23.3`, draftjs_exporter 2.1.7 → `>=7.3.0`, beautifulsoup4 4.9.3 → `>=4.13.3`, Willow 1.4.1 → `>=1.11.0` | `..\setup\lock-2022.txt`, PyPI `wagtail 8.1`의 `requires_dist` | 확인 |
| P4 | 패키지 | 아이콘 패키지 `wagtailfontawesome`이 새 Wagtail에서 뜨지 않는다 | **막는다.** `wagtail.core`와 `pkg_resources`를 불러온다. `wagtail.core`는 Wagtail 5.0에서 없어졌다. 마지막 판 1.2.1(2020-01-20)도 같다. 서버가 뜨지 않으면 모든 화면이 깨진다. 유저 화면에서는 바닥글 아이콘(B2) · 경로 표시의 집 아이콘(B3)이 이 패키지의 CSS에 기댄다 | `requirements/base.txt:4`, `bakerydemo/settings/base.py:65`, `bakerydemo/templates/includes/head.html:30-31`, `.venv\Lib\site-packages\wagtailfontawesome\wagtail_hooks.py:2,11`, 1.2.1 소스의 `wagtail_hooks.py:2,11` · `blocks.py:1`, 릴리스 노트 5.0 「Removal of deprecated features」 | 불러오는 줄은 확인. 8.1에서 실제로 실패하는지는 **추측** |
| P5 | 패키지 | 디버그 도구 `django-debug-toolbar` 3.8.1 | **막을 수 있다.** 최신 9.0.0이 `django>=5.2`를 요구한다. 조건 없이 불러오므로 실패하면 서버가 뜨지 않는다 | `requirements/base.txt:5`, `bakerydemo/urls.py:5,23`, `bakerydemo/settings/base.py:66,78`, PyPI `django-debug-toolbar 9.0.0` | 요구 범위는 확인. 3.8.1이 Django 6에서 실패하는지는 **추측** |
| P6 | 패키지 | Pillow 9.5.0 | 막지 않는다. Wagtail 8.1은 `Pillow>=9.1.0`만 요구한다. 다만 9.5.0은 2023년 판이고 최신은 13.0.0(Python `>=3.11`)이다 — 보안 때문에 올릴 대상이다. PyPI에는 9.5.0의 Python 3.12용 Windows 설치 파일이 있었다(교안 7쪽의 설명과 다르다) | PyPI `pillow 9.5.0`의 파일 목록(`Pillow-9.5.0-cp312-cp312-win_amd64.whl`), `wagtail 8.1`의 `requires_dist` | 확인 |
| P7 | 패키지 | `django-dotenv` 1.4.1(마지막 판 1.4.2, 2017) | 서버 시작 때 불러온다. Python 3.12에서 안 되면 `manage.py`가 뜨지 않는다 | `requirements/base.txt:2`, `manage.py:5,9`, `bakerydemo/wsgi.py:12,16` | **추측** |
| P8 | 패키지 | 배포용 설치 목록이 옛 판에 묶여 있다 | 개발 환경 올리기는 막지 않는다. `elasticsearch==5.5.3`(Wagtail 6.0에서 Elasticsearch 5 · 6 지원이 없어졌다) · `boto3==1.9.189` 등. `requirements.txt`가 이 파일을 가리킨다 | `requirements/production.txt:2-15`, `requirements.txt:1`, 릴리스 노트 6.0 「Support for Elasticsearch 5 and 6 dropped」 | 확인 |
| C1 | 코드 | `wagtail.core.*` 경로가 없어졌다 | **막는다.** 서버가 뜨지 않는다 → 모든 기능. `wagtail.core`는 3.0에서 `wagtail`로 옮겼고 5.0에서 없어졌다 | `bakerydemo/base/models.py:16-17`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `base/blocks.py:3`, `base/templatetags/navigation_tags.py:3`, `search/views.py:5`, `urls.py:9`, `base/management/commands/load_initial_data.py:8`, `settings/base.py:60`(`'wagtail.core'` 앱). 릴리스 노트 3.0 「Changes to module paths」 · 5.0 | 확인 |
| C2 | 코드 | `wagtail.admin.edit_handlers`와 전용 패널이 없어졌다 | **막는다.** 서버가 뜨지 않는다. `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel`은 5.0에서 없어졌다(`FieldPanel`로 바꾼다) | `base/models.py:8-15,19`, `blog/models.py:13,16,18`, `breads/models.py:7-9,14`, `locations/models.py:10,13`. 릴리스 노트 3.0 「Removal of special-purpose field panel types」 · 5.0 | 확인 |
| C3 | 코드 | 옛 마이그레이션 파일도 `wagtail.core`를 불러온다 | **막는다.** `migrate`도 테스트 DB 만들기도 실패한다 | 여덟 파일, 불러오는 줄 16개. 예: `bakerydemo/base/migrations/0001_initial.py:8-9`, `blog/migrations/0001_initial.py:10-11` | 확인 |
| C4 | 코드 | 검색어 집계 `Query`가 자리를 옮겼다 | **막는다.** 검색(A7 · B10)이 깨진다. `wagtail.search.models.Query`는 `wagtail.contrib.search_promotions`로 옮겼다(6.0에서 옛 자리 없어짐). 새 자리의 앱은 이미 설치 목록에 있다 | `bakerydemo/search/views.py:6,38-41`, `settings/base.py:44`. 릴리스 노트 5.0 · 6.0 「Query model moved」 | 확인 |
| C5 | 코드 | `wagtail.contrib.modeladmin`이 없어졌다 | **막는다.** 서버가 뜨지 않는다. 6.0에서 본체에서 빠져 따로 나온 패키지 `wagtail-modeladmin`(2.5.0, `Wagtail>=7.0`)이 됐다. 쓰는 곳은 관리 화면 메뉴뿐이다 | `bakerydemo/base/wagtail_hooks.py:1-2,71-72`, `settings/base.py:57`. 릴리스 노트 6.0 「Removal of ModelAdmin app」, PyPI `wagtail-modeladmin` | 확인 |
| C6 | 코드 | 본문 필드 `StreamField`의 저장 꼴이 바뀐다 | **막는다.** 본문이 있는 모든 화면(B1 · B4 · B6 · B9 · B14 · A8)과 데이터(A10). 지금은 글 꼴(`TextField`)로 저장하는데 5.0부터 JSON 꼴이 필수다. 새 마이그레이션을 만들어 실제 DB에 돌려야 한다 | `base/models.py:124,174,306,350`, `blog/models.py:71`, `breads/models.py:101`, `locations/models.py:142`. `manage.py shell`에서 `BlogPage`의 `body` 내부 꼴이 `TextField`. 릴리스 노트 3.0 「use_json_field」 · 5.0 · 6.0 | 지금 꼴은 확인. 돌린 뒤 본문이 그대로인지는 **추측** |
| C7 | 코드 | 설정 `BASE_URL`을 더 읽지 않는다 | 유저 기능은 깨지지 않는다(알림 메일의 주소에 쓴다). 3.0에서 `WAGTAILADMIN_BASE_URL`로 이름이 바뀌었고 5.0부터 옛 이름을 읽지 않는다 | `bakerydemo/settings/dev.py:8`, `settings/production.py:34`. 릴리스 노트 3.0 · 5.0 | 확인 |
| C8 | 코드 | 설정 `USE_L10N` | 깨지지 않는다고 본다. Django 5.0에서 없어진 설정이다(늘 켜진 것으로 동작). 블로그 날짜(A3) · 영업시간(A6)의 표기가 이 동작에 기댄다 | `bakerydemo/settings/base.py:152` | **추측** |
| C9 | 코드 | 배포 설정의 저장소 설정 이름 | 개발 환경은 영향 없다. `STATICFILES_STORAGE` · `DEFAULT_FILE_STORAGE`는 새 Django에서 `STORAGES`로 바뀌었다. `elasticsearch5` 검색 백엔드도 없어졌다 | `bakerydemo/settings/production.py:54,92,101,110` | **추측** |
| C10 | 코드 | 영업 상태 판정 `is_open` | 올려도 깨지지 않는다. 다만 서버의 현재 시각을 써서 테스트 기대값이 시각마다 달라진다(A6) | `bakerydemo/locations/models.py:185-197` | 확인 |
| C11 | 코드 | 태그 정렬 | 깨지지 않는다고 본다. 태그 단추의 순서(A4)는 `sorted(set(tags))`에 기대고, 이는 django-taggit의 `Tag` 비교 기능에 기댄다. 2.1.0 → 5.0 이상으로 올라가는데 5.0.1 · 6.1.0 소스에도 비교 기능이 있다 | `bakerydemo/blog/models.py:218`, `.venv\Lib\site-packages\taggit\models.py:28,31`, django-taggit 5.0.1 · 6.1.0의 `taggit/models.py` | 확인 |
| T1 | 템플릿 | 유저 화면의 `{% wagtailuserbar %}` | 모든 화면에 들어 있다. 4.2에서 웹 컴포넌트로 바뀌었다. 로그인하지 않은 유저에게는 아무것도 그리지 않으므로 유저 화면은 그대로일 것이다 | `bakerydemo/templates/base.html:1,8`. 릴리스 노트 4.2 「Wagtail userbar as a web component」 | **추측** |
| T2 | 템플릿 | 템플릿 태그 `pageurl` · `image` · `richtext`와 변수 `self` | 깨진다는 근거를 찾지 못했다. 릴리스 노트의 「Upgrade considerations」에 이 태그들을 없앤다는 항목이 없다 | `bakerydemo/templates/blog/blog_index_page.html:28,30`, `base/form_page_landing.html:10`, `includes/head.html:16-19` | **추측** |
| T3 | 템플릿 | 그림 크기 바꾸기(`{% image … fill-… %}`)의 결과 | 화면의 그림이 미세하게 달라질 수 있다(B1 · B13 등). 새로 만드는 그림의 JPEG 품질 기본값이 7.3에서 85 → 76으로 바뀌었다. 이미 만들어 둔 그림 파일 62개를 그대로 쓰는지는 모른다 | `bakerydemo/templates/tags/gallery.html:4` 등 `{% image %}` 18곳(템플릿 12개), `bakerydemo/media/images`의 파일 62개. 릴리스 노트 7.3 「New image quality defaults」 | 기본값 변경은 확인. 화면 차이는 **추측** |
| T4 | 템플릿 | 문의 폼을 손으로 그린다 | 깨지지 않는다고 본다. 칸을 하나씩 직접 그려서 Django의 폼 기본 모양 변경에 기대지 않는다(A8 · B11) | `bakerydemo/templates/base/form_page.html:37-48` | **추측** |
| F1 | 프런트 | 모바일 메뉴(☰)가 지원이 끝난 JS에 기댄다 | 판 올리기는 막지 않는다(저장소 안의 파일이라 Wagtail과 무관하다). JS를 바꾸면 A2가 깨질 수 있다. jQuery 1.12.4 · bootstrap.js 3.3.7 | `bakerydemo/templates/includes/header.html:8`, `templates/base.html:42-43`, `bakerydemo/static/js/jquery-1.12.4.min.js` · `bootstrap.min.js`(머리말의 판 번호) | 확인 |
| F2 | 프런트 | IE8용 `html5shiv` · `respond`와 IE 조건문 | 막지 않는다. 지금 브라우저에서는 실행되지 않는 줄이다 | `bakerydemo/templates/includes/head.html:4-7,45-48` | 확인 |
| F3 | 프런트 | FontAwesome 글꼴 아이콘 | P4와 같은 문제다. 패키지를 빼면 아이콘 CSS와 글꼴 파일을 다른 곳에서 가져와야 B2 · B3의 아이콘이 남는다 | `bakerydemo/templates/includes/footer.html:9-28`, `templates/tags/breadcrumbs.html:11`, `templates/includes/head.html:30-31` | 확인 |
| F4 | 프런트 | 매장 지도가 외부 구글 지도에 기댄다 | 판 올리기와 무관하다. 저장소에 들어 있는 공개 데모 키를 쓴다(B9) | `bakerydemo/templates/locations/location_page.html:109`, `settings/base.py:176` | 확인 |
| D1 | 데이터 | Wagtail 자체의 DB 구조가 2.16 → 8.1로 한 번에 넘어간다 | **깨질 수 있다.** 페이지 31 · 이미지 37(A10)을 지켜야 한다. 지금 DB에는 2.16까지의 마이그레이션 185건이 적용돼 있다. 판 수정 기록은 0건이라 그쪽 변환(4.0의 `PageRevision` → `Revision`)은 옮길 데이터가 없다 | `manage.py shell`의 집계(페이지 31 · 이미지 37 · 수정 기록 0 · 마이그레이션 185). 릴리스 노트 4.0 | 지금 수는 확인. 한 번에 넘어가는지는 **추측** |
| D2 | 데이터 | 본문 필드의 저장 꼴 변환 | C6과 같은 문제의 데이터 쪽이다. 본문이 있는 페이지는 홈 · 소개 · 갤러리 · 문의 · 블로그 글 6 · 빵 11 · 매장 6이다 | C6의 근거와 같다 | **추측** |
| D3 | 데이터 | 검색 색인 | **깨질 수 있다.** 검색(A7 · B10 · B19). 검색 기능이 7.2에서 바깥 라이브러리(Django Modelsearch)로 옮겼다. 릴리스 노트는 설정을 바꿀 필요가 없다고 하지만, 2.16의 색인 표를 그대로 읽는지는 모른다 — 색인을 다시 만들어야 할 수 있다 | `bakerydemo/settings/base.py:179-184`, DB의 `wagtailsearch_indexentry` 표. 릴리스 노트 7.2, PyPI `wagtail 8.1`의 `modelsearch<1.4,>=1.3.2` | **추측** |
| D4 | 데이터 | 검색어 집계와 문의 접수 | 검색어 집계는 새 표로 옮기는 명령이 따로 있다(`copy_daily_hits_from_wagtailsearch`). 문의 접수(B12, 지금 2건)의 저장 꼴은 3.0에서 JSON으로 바뀌었다 | 릴리스 노트 5.0 「Migration command」 · 3.0 「Replaced form_data TextField with JSONField」 | 노트는 확인. 결과는 **추측** |
| D5 | 데이터 | API 응답의 항목(A9 · B17~B19) | **깨질 수 있다.** v2 API는 8.1에 그대로 있다(8.2부터 지원 중단 경고, 9.0에서 없어진다). 여섯 판을 건너므로 `meta`의 항목이 늘거나 값의 꼴이 달라질 수 있다 | `bakerydemo/api.py:1-15`. 릴리스 노트 8.1 「Upcoming deprecation of the v2 API」 | v2가 남는 것은 확인. 응답이 같은지는 **추측** |
| D6 | 데이터 | 사이트맵(B16) | 깨지지 않는다고 본다. 8.1부터 다국어가 켜져 있으면 모든 언어의 페이지를 싣는다. 이 사이트는 다국어가 켜져 있지만 DB의 언어가 `en` 하나라 30개 그대로일 것이다 | `bakerydemo/settings/base.py:189-195`, DB의 언어 목록(`en`). 릴리스 노트 8.1 「Sitemaps include pages from all locales」 | **추측** |
| D7 | 데이터 | 테스트 0개 · 예제 데이터 파일 | 올리기는 막지 않지만, 깨져도 알려 줄 것이 없다. 예제 데이터 파일을 테스트에 쓰려면 7.3부터 페이지마다 언어 값이 있어야 하는데 이 파일에는 없다 | 저장소에 테스트 파일 없음(`git ls-files`), `bakerydemo/base/fixtures/bakerydemo.json`에 `locale` 0건. 릴리스 노트 7.3 「Loading of fixtures containing models referencing Locale」 | 확인 |

## 체크리스트의 기능마다 본 위험

| 기능(`notes/keep.md`) | 위험을 주는 줄 |
|---|---|
| A1 메뉴 · B15 없는 주소 | P1~P5 · C1~C3 · C5(서버가 뜨지 않음) |
| A2 좁은 화면 메뉴 | F1 |
| A3 블로그 순서 · B4 블로그 글 | C6 · D2(본문), C8(날짜 표기) |
| A4 블로그 태그 · B5 없는 태그 | P3(django-taggit · django-modelcluster), C11 |
| A5 빵 · B6 · B7 | C6 · D2(본문) |
| A6 매장 · B8 · B9 | C8(시각 표기), C10(시각 의존), F4 |
| A7 검색 · B10 | C4 · D3 · D4 |
| A8 문의 · B11 · B12 | C6 · D4 · T4 |
| A9 API · B17~B19 | D5 · D3(`?search=`) |
| A10 데이터 | D1 · D2 |
| B1 홈 · B13 갤러리 · B14 소개 | C6 · T3 |
| B2 바닥글 · B3 경로 표시 | P4 · F3 |
| B16 사이트맵 | D6 |

## 따로 적어 둘 것

- **Django 6의 어느 판인가.** Wagtail 8.1은 Django 6.0과 6.1을 모두 받는다. 요청은 「Django 6」까지만 정했다.
- **한 번에 올리는 길이 막히면.** 지원 표에서 Django 4.0을 받는 마지막 판은 Wagtail 4.2이고, Python 3.12를 받는 첫 판은 5.2다. 나눠 올린다면 이 두 판이 디딤돌 후보다.
