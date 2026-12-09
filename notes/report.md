# 올리기 보고 (4부)

상태: **끝.** 테스트 29개가 모두 통과하고 실제 DB(`bakerydemodb`)도 올렸다. 아래 「남은 실패 2개」는 사람이 기대값을 바꾸기로 정해 풀었다(`notes/decisions.md` 7번).

## 전과 후

| 항목 | 전(`.venv`) | 후(`.venv312`) |
|---|---|---|
| Python | 3.10.22 | 3.12.16 |
| Django | 4.0.10 | 6.1.4 |
| Wagtail | 2.16.3 | 8.1.1 |
| 관리 메뉴 | `wagtail.contrib.modeladmin` | `wagtail-modeladmin` 2.5.0 |
| 아이콘 | `wagtailfontawesome` 1.1.4 | 저장소의 `bakerydemo/static/fontawesome/`(같은 Font Awesome 4.7.0 파일) |
| 디버그 도구 | `django-debug-toolbar` 3.8.1 | 9.0.0 |
| 테스트 | `Ran 29 tests` · `OK` | `Ran 29 tests` · `OK`(기대값 두 파일을 바꾼 뒤. 바꾸기 전에는 `FAILED (failures=2)`) |

## 고친 것

| 무엇 | 어디 |
|---|---|
| `wagtail.core.*` → `wagtail.*`, `edit_handlers` → `panels` (공식 도구 `wagtail updatemodulepaths`) | 파일 18개(모델 · 옛 마이그레이션 8개 · 설정 · urls) |
| `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel` · `PageChooserPanel` → `FieldPanel` | `base` · `blog` · `breads` · `locations`의 `models.py` |
| 검색어 집계 `Query`의 자리 | `bakerydemo/search/views.py:6` |
| 관리 메뉴 모듈과 아이콘 이름 | `bakerydemo/base/wagtail_hooks.py`, `bakerydemo/base/blocks.py`, `bakerydemo/settings/base.py` |
| 아이콘 CSS를 저장소의 파일로 | `bakerydemo/templates/includes/head.html:30`, `bakerydemo/static/fontawesome/` |
| `BASE_URL` → `WAGTAILADMIN_BASE_URL` | `bakerydemo/settings/dev.py:8` |
| 새 마이그레이션 4개(본문 필드를 JSON 꼴로 등) | `base/0007`, `blog/0004`, `breads/0004`, `locations/0005` |
| 설치 목록 | `requirements/base.txt` |

## 남은 실패 2개 — 원인은 하나

- 실패: 「검색하면 맞는 글 · 빵 · 매장이 나온다」(A7), 「API를 종류 · 검색어로 걸러 읽을 수 있다」(B19).
- 차이: `bread`를 찾으면 원본은 빵 **Bagel**(페이지 39번)도 내놓는데, 새 판은 내놓지 않는다. 그 밖의 결과는 모두 같다.
- 원인: Bagel의 제목 · 본문 어디에도 `bread`라는 말이 없다. 원본의 검색 색인에서 `bread`에 맞는 39번은 페이지가 아니라 **그림 39번 「Rye Bread」**다(`..\bakerydemodb.before`의 `wagtailsearch_indexentry`를 읽어 확인). 원본 Wagtail 2.16의 SQLite 검색이 번호만 보고 종류를 가리지 않아 그림의 번호가 같은 번호의 페이지로 새어 나온 것으로 보인다(이 부분은 추측 — Wagtail 안쪽 코드는 읽지 않았다).
- 곧 원본의 버그가 새 판에서 고쳐져 결과가 바뀌었다. 앱 코드로 되살리려면 「그림 번호와 같은 번호의 페이지를 끼워 넣는」 코드를 일부러 써야 한다.
- 처음에는 규칙대로 테스트와 기대값을 두고 멈췄다. 그 뒤 사람이 기대값을 새 판의 결과로 바꾸기로 정했다.

## 실제 DB 예행(복사본으로)

`..\bakerydemodb.before`를 임시 폴더에 다시 복사해 올려 보았다. 실제 DB는 그대로다(`cmp`로 복사본과 같음을 확인).

- 마이그레이션 64개는 모두 적용됐다. 다만 **첫 `migrate`가 끝에서 오류로 끝났다**: `RuntimeError: 4 permission rename conflict(s) detected` — 옛 권한 `add/change/delete/view_pagerevision`(145~148번)과 새 권한 `…_revision`이 겹친다. 다시 실행하면 `No migrations to apply`로 끝난다. 옛 권한 넷은 남는다(관리 화면의 권한이라 유저 화면과는 관계없다).
- 올린 뒤: 페이지 31 · 그림 37 · 문의 2건 — 전과 같다. 검색 색인 다시 만들기 `indexed 72 objects`.
- 올린 복사본으로 서버를 켜 화면을 돌아보았다: 홈 · 메뉴 6개 · 블로그 순서 · 태그 · 빵 · 매장 · 갤러리 11장 · 문의 폼 · 사이트맵 · API 30건 · 아이콘 CSS와 글꼴 200.

## 완료 기준

| # | 기준 | 결과 |
|---|---|---|
| 판 | Wagtail 8.1 · Django 6 · Python 3.12 | 맞음(8.1.1 · 6.1.4 · 3.12.16), `pip check` 충돌 없음 |
| 점검 | `manage.py check` | `System check identified no issues (0 silenced)` |
| 마이그레이션 | `makemigrations --check --dry-run` | `No changes detected` |
| 테스트 | 29개 모두 통과 | `Ran 29 tests` · `OK`, 건너뛴 것 없음 |
| 테스트 그대로 | `git diff baseline-tests --stat -- tests` | 사람이 정한 기대값 두 파일 6줄만 |
| 실제 DB | 페이지 31 · 그림 37 | 올렸다. 페이지 31 · 그림 37 · 문의 2건 — 전과 같다. 되돌릴 복사본은 `..akerydemodb.before` |

## 남은 경고

- `RemovedInDjango2028Warning: The EMAIL_BACKEND setting is deprecated`(`settings/dev.py:5`) — 지금은 동작한다.
- `ResourceWarning: Unclosed file`(Wagtail의 `images/models.py:602`) — 앱 코드가 아니다.

## 눈으로 볼 것(테스트가 지키지 않는다)

☰ 단추를 눌렀을 때 메뉴, 바닥글 · 경로 표시의 아이콘 모양, 매장 지도, 관리 화면의 메뉴 아이콘.
