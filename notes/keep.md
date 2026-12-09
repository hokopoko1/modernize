# 지킬 기능 체크리스트

기준: 2022년 원본(태그 `legacy-start`, Wagtail 2.16.3 · Django 4.0.10 · Python 3.10.22)이 2026-12-09에 실제로 낸 결과.
범위: 유저가 쓰는 화면과 외부 연동 API. 관리 화면(`/admin/`)은 넣지 않는다.

한 줄은 「유저가 하는 일 → 보이는 결과」다. 「확인」 칸의 뜻:

- **응답** — 켜 둔 서버(`http://127.0.0.1:8040`)에 요청을 보내 응답 내용으로 확인했다
- **눈으로** — 응답의 HTML만 봤다. 브라우저에서 직접 눌러 보거나 눈으로 봐야 끝난다

## A. 요청의 여덟 줄

| # | 기능 | 유저가 하는 일 → 보이는 결과 | 확인 |
|---|---|---|---|
| A1 | 메뉴 | 홈 `/`을 연다 → 제목 `Welcome to the Wagtail Bakery!`, 위 메뉴에 Breads · Locations · Blog · Gallery · Contact Us · About 여섯 개가 이 순서로 보이고, 여섯 링크가 모두 열린다(200) | 응답 |
| A2 | 메뉴(좁은 화면) | 창 폭을 좁히고 ☰ 단추를 누른다 → 접혀 있던 메뉴 여섯 개가 펼쳐진다 | **눈으로** — 단추(`data-toggle="collapse"` · `data-target="#main-navigation"`)와 jquery-1.12.4 · bootstrap.js가 응답에 있는 것까지만 봤다 |
| A3 | 블로그 순서 | `/blog/`를 연다 → 글 6개가 발행일 최신순: The Great Icelandic Baking Show(March 21, 2019) → Desserts with Benefits(Feb. 24) → Bread and Circuses(Feb. 14) → The Joy of (Baking) Soda(Feb. 8) → The Greatest Thing Since Sliced Bread(Feb. 2) → Tracking Wild Yeast(Jan. 12) | 응답 |
| A4 | 블로그 태그 | `/blog/`에서 태그 `yeast`를 누른다 → `Viewing all blog posts by yeast`와 함께 그 태그의 글 3개(Tracking Wild Yeast · Bread and Circuses · The Joy of (Baking) Soda)만 남는다. 태그 단추는 baking · dessert · fermentation · fire · grain · sandwich · soda · yeast 여덟 개(가나다순) | 응답(여덟 태그 모두) |
| A5 | 빵 | `/breads/`를 연다 → 빵 11개마다 Origin(원산지)과 Type(종류)이 보인다. 예: Bolani — Origin Afghanistan · Type Flatbread, Anpan — Origin Japan · Type Sweet bun. 순서는 Bolani가 처음, Anadama가 끝 | 응답 |
| A6 | 매장 | `/locations/reykjavik/`를 연다 → Opening hours에 요일 일곱 줄(예: `MON : 9 a.m. - 6 p.m.`, `SUN : Closed`)과, 제목 아래에 영업 상태 문구(`This location is currently open` 또는 `Sorry, this location is currently closed`)가 보인다 | 응답(매장 6곳 모두). 문구는 **서버의 현재 요일 · 시각**에 따라 바뀐다 — 확인한 때(수요일 오후)에는 6곳 모두 open |
| A7 | 검색 | 위 검색 칸에 `bread`를 넣는다 → 결과 6개: `Bread Bagel` · `Bread Black bread` · `Blog post:` 4개. `reykjavik` → `Location: Reykjavik` 1개 | 응답 |
| A8 | 문의 | `/contact-us/`에서 Subject · Your Name · Your Email · Purpose · Body를 채워 보낸다 → `Thanks! We've received your message and will get back to you shortly.` | 응답 |
| A9 | 외부 연동 API | `/api/v2/pages/`를 읽는다 → `meta.total_count` 30, 한 번에 20개. 항목마다 `id` · `title` · `meta`(`type` · `detail_url` · `html_url` · `slug` · `first_published_at` · `locale`) | 응답 |
| A10 | 데이터 | DB를 센다 → 페이지 31(루트 1 + API에 보이는 30) · 이미지 37 | 명령(`manage.py shell`) |

## B. 둘러보며 더한 기능

| # | 기능 | 유저가 하는 일 → 보이는 결과 | 근거(코드) | 확인 |
|---|---|---|---|---|
| B1 | 홈 추천 구역 | 홈을 연다 → Breads · Locations · Blog 세 구역에 하위 페이지가 그림과 함께 보인다 | `bakerydemo/templates/base/home_page.html:40-112` | 응답 |
| B2 | 바닥글 | 아무 화면이나 연다 → 바닥에 `Copyright The Wagtail Bakery, 2019…` 문구와 아이콘 링크 셋(GitHub · Twitter · 링크) | `bakerydemo/templates/includes/footer.html:9-32` | 문구는 응답, 아이콘은 **눈으로** |
| B3 | 경로 표시 | 블로그 글을 연다 → 위에 `Home(집 아이콘) › Blog › 글 제목` | `bakerydemo/base/templatetags/navigation_tags.py:79-91` | 응답, 아이콘은 **눈으로** |
| B4 | 블로그 글 | `/blog/icelandic-baking/`을 연다 → 글쓴이(Lightnin' Hopkins) · 발행일(March 21, 2019) · 본문 · `Tagged with:` 태그 단추(grain · fermentation) | `bakerydemo/templates/blog/blog_page.html:17-39` | 응답 |
| B5 | 없는 태그 | `/blog/tags/nosuchtag/`를 연다 → `/blog/`로 돌아가고 `There are no blog posts tagged with "nosuchtag"` 알림 | `bakerydemo/blog/models.py:185-191` | 응답 |
| B6 | 빵 상세 | `/breads/bolani/`를 연다 → Origin · Type(재료가 있으면 Ingredients도)이 보인다 | `bakerydemo/templates/breads/bread_page.html:31-57` | 응답 |
| B7 | 빵 쪽 나눔 | `/breads/` 아래 → `previous 1 next`. 범위를 넘는 `?page=2`는 마지막 쪽(11개)을 보인다 | `bakerydemo/breads/models.py:195-204` | 응답 |
| B8 | 매장 목록 | `/locations/`를 연다 → 6곳이 이름순(Akranes · Hof · Höfn · Reykjavik · Selfoss · Vik), 곳마다 주소와 `Map` 단추(google.com/maps 링크) | `bakerydemo/locations/models.py:114-119` | 응답 |
| B9 | 매장 지도 · 주소 | 매장 상세를 연다 → 주소와 구글 지도(매장 좌표가 가운데) | `bakerydemo/templates/locations/location_page.html:88-109` | 좌표 · 스크립트는 응답, 지도 그림은 **눈으로**(외부 서비스) |
| B10 | 검색(없는 말 · 빈 칸) | `zzzzqq`를 검색 → `No results found`. 빈 칸으로 검색 → `You didn’t search for anything!` | `bakerydemo/templates/search/search_results.html:33-36` | 응답 |
| B11 | 문의(빠뜨림) | 필수 칸을 비우고 보낸다 → 감사 화면이 뜨지 않고 폼이 다시 보인다 | `bakerydemo/templates/base/form_page.html:27-51` | 응답 |
| B12 | 문의 저장 | 문의를 보낸다 → DB에 접수 한 건이 쌓인다(화면에는 안 보이는 결과) | `bakerydemo/base/models.py:342` (`AbstractEmailForm`) | 명령 — 접수 건수가 늘었다 |
| B13 | 갤러리 | `/gallery/`를 연다 → 그림 11장이 제목과 함께 보인다 | `bakerydemo/base/templatetags/gallery_tags.py:9-16` | 응답 |
| B14 | 소개 | `/about/`를 연다 → 제목 About과 본문(그림 1장) | `bakerydemo/base/models.py:106` | 응답 |
| B15 | 없는 주소 | `/nosuchpage/`를 연다 → 404 | `bakerydemo/templates/404.html` | 응답 |
| B16 | 사이트맵 | `/sitemap.xml`을 읽는다 → 주소 30개 | `bakerydemo/urls.py:22` | 응답 |
| B17 | API 한 건 | `/api/v2/pages/62/`를 읽는다 → `id` · `title` · `meta`(목록의 여섯에 `show_in_menus` · `seo_title` · `search_description` · `alias_of` · `parent`가 더해진다) | `bakerydemo/api.py:13` | 응답 |
| B18 | API 그림 | `/api/v2/images/`를 읽는다 → `meta.total_count` 37 | `bakerydemo/api.py:14` | 응답 |
| B19 | API 걸러 읽기 | `/api/v2/pages/?type=blog.BlogPage` → 6건. `?search=bread` → 6건. `?limit=100` → 400 `limit cannot be higher than 20` | `bakerydemo/api.py:13` | 응답 |

## 테스트로 옮길 때 알아 둘 것

- **A6 영업 상태 문구는 시각에 따라 바뀐다.** `is_open`이 서버의 현재 시각을 쓴다(`bakerydemo/locations/models.py:185-197`). 테스트에서는 시각을 고정해야 기대값이 흔들리지 않는다.
- **API의 주소 값은 포트 8000이다.** `detail_url` · `html_url`과 사이트맵 주소가 `http://127.0.0.1:8000/…`으로 나온다. 요청한 포트(8040)가 아니라 DB의 사이트 설정(호스트 `127.0.0.1` · 포트 `8000`)에서 온다. 기대값은 지금 나오는 값 그대로 적는다.
- **검색은 DB에 흔적을 남긴다.** 검색할 때마다 검색어 집계가 쌓인다(`bakerydemo/search/views.py:38-41`).
- **A2 · 아이콘 · 지도는 응답만으로 끝나지 않는다.** 브라우저에서 직접 봐야 한다.

## 이 문서를 만들며 DB에 생긴 변화

화면 확인 과정에서 원본 DB(`bakerydemodb`, git이 무시하는 파일)에 아래가 쌓였다. 페이지 · 이미지 수는 그대로다.

- 문의 접수 1건(제목 `probe`) — 지금 접수는 모두 2건
- 검색어 집계: `bread` · `tokyo` · `reykjavik` · `zzzzqq`
