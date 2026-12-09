# 검증 기준 — bakerydemo를 현행 판으로 올린다

판을 올리기 전에 적는 한 장이다. 「됐다」는 이 문서의 「완료 기준」으로만 말한다.

- 요청: `notes/request.md` · 체크리스트: `notes/keep.md` · 차이 분석: `notes/gap.md` · 풀 문제: `notes/problems.md`
- 규칙: `CLAUDE.md` · 권한: `.claude/settings.json`

## 목표

올리기가 끝나면 아래가 참이다.

| 구성 | 원본(`.venv`) | 목표(`.venv312`) |
|---|---|---|
| Python | 3.10.22 | 3.12.x |
| Django | 4.0.10 | 6.x — 6.0과 6.1 가운데 어느 쪽인지는 내가 정해 `notes/decisions.md`에 적는다 |
| Wagtail | 2.16.3 | 8.1.x |

- 유저가 쓰는 기능, 외부 연동 API의 응답, DB의 페이지 31 · 이미지 37이 원본과 같다.
- 기준점과 올린 결과가 커밋되어 있다.

## 유지할 기능

`notes/keep.md`의 줄 그대로다. 기대값은 원본이 실제로 낸 출력이다.

- 테스트는 `tests/test_features.py`에 줄마다 하나씩, 모두 29개다. 이름이 이 표의 번호로 시작한다(A4 → `test_a4_…`). 그래서 「테스트」 칸은 비워 둔다.
- 기대값은 `tests/expected/<번호>_….json`이다. 원본 판(`.venv`)에서 꺼냈다.
- 기준점 때의 결과: `Ran 29 tests` · `OK` · 건너뛴 것 없음.
- 일부러 넣은 버그 18개를 모두 잡았다(`notes/decisions.md`).

| 번호 | 지킬 기능 | 테스트 | 테스트 밖에서 볼 것 |
|---|---|---|---|
| A1 | 홈과 위 메뉴 여섯 개로 모든 화면에 간다 | | |
| A2 | 좁은 화면에서 ☰ 단추로 메뉴가 열린다 | | 브라우저에서 직접 누른다 |
| A3 | 블로그 글 목록이 발행일 최신순이다 | | |
| A4 | 태그를 누르면 그 태그의 글만 남는다 | | |
| A5 | 빵마다 원산지와 종류가 보인다 | | |
| A6 | 매장의 영업시간과 영업 상태 문구가 보인다 | | 시각을 고정해 테스트한다 |
| A7 | 검색하면 맞는 글 · 빵 · 매장이 나온다 | | |
| A8 | 문의를 보내면 감사 화면이 뜬다 | | |
| A9 | `/api/v2/pages/` 응답의 항목 이름과 값이 그대로다 | | |
| A10 | DB의 페이지와 이미지가 그대로다 | | 실제 DB의 수를 올리기 전후로 센다 |
| B1 | 홈의 추천 구역 셋에 하위 페이지가 보인다 | | |
| B2 | 바닥글 문구와 아이콘 링크 셋이 보인다 | | 아이콘 모양은 브라우저에서 본다 |
| B3 | 경로 표시(Home › 구역 › 제목)가 보인다 | | 집 아이콘은 브라우저에서 본다 |
| B4 | 블로그 글에 글쓴이 · 발행일 · 본문 · 태그가 보인다 | | |
| B5 | 없는 태그는 블로그 목록으로 돌아가 알림을 보인다 | | |
| B6 | 빵 상세에 원산지 · 종류 · 재료가 보인다 | | |
| B7 | 빵 목록의 쪽 나눔이 보이고, 범위를 넘으면 마지막 쪽을 보인다 | | |
| B8 | 매장 목록이 이름순이고 주소와 Map 단추가 있다 | | |
| B9 | 매장 상세에 주소와 지도가 보인다 | | 지도 그림은 브라우저에서 본다(외부 서비스) |
| B10 | 없는 말 · 빈 칸 검색에 맞는 안내가 뜬다 | | |
| B11 | 필수 칸을 비운 문의는 감사 화면 없이 폼을 다시 보인다 | | |
| B12 | 보낸 문의가 DB에 쌓인다 | | |
| B13 | 갤러리에 그림 11장이 제목과 함께 보인다 | | |
| B14 | 소개 화면에 제목과 본문이 보인다 | | |
| B15 | 없는 주소는 404다 | | |
| B16 | 사이트맵에 주소 30개가 실린다 | | |
| B17 | API 한 건의 응답 항목이 그대로다 | | |
| B18 | API 그림 목록이 37건이다 | | |
| B19 | API를 종류 · 검색어로 걸러 읽을 수 있고, 한도를 넘으면 400이다 | | |

## 완료 기준

내가 명령 창에서 직접 돌린다. `modernize\bakerydemo`에서, PowerShell.

| # | 무엇을 | 명령 | 기대하는 결과 |
|---|---|---|---|
| 1 | 판 | `.\.venv312\Scripts\python.exe --version` | `Python 3.12.x` |
| 2 | 판 | `.\.venv312\Scripts\python.exe -m pip show wagtail django` | Wagtail `8.1.x` · Django `6.x` |
| 3 | 의존성 | `.\.venv312\Scripts\python.exe -m pip check` | `No broken requirements found.` |
| 4 | 점검 | `.\.venv312\Scripts\python.exe manage.py check` | `System check identified no issues` |
| 5 | 마이그레이션 | `.\.venv312\Scripts\python.exe manage.py makemigrations --check --dry-run` | `No changes detected` |
| 6 | 기능 | `.\.venv312\Scripts\python.exe manage.py test` | `OK`. 테스트 수가 기준점 때와 같고, 건너뛴 것이 없다 |
| 7 | 테스트 그대로 | `git diff <기준점 태그> --stat -- tests` | 출력 없음 |
| 8 | 데이터 | `.\.venv312\Scripts\python.exe manage.py shell -c "from wagtail.models import Page; from wagtail.images.models import Image; print(Page.objects.count(), Image.objects.count())"` | `31 37` |
| 9 | 화면 | 새 서버(`.\.venv312\Scripts\python.exe manage.py runserver 8040`)에서 「테스트 밖에서 볼 것」의 줄을 원본과 나란히 본다 | 원본과 같다 |
| 10 | 커밋 | `git status` · `git log --oneline` · `git tag` | 남은 변경이 없고, 기준점 태그와 올린 커밋이 있다 |

- 기준점 때의 테스트 수는 4부에서 기준점 태그를 달 때 `notes/decisions.md`에 적어 둔다. 6번은 그 수와 견준다.
- 6번이 통과해도 7번이 비어 있지 않으면 완료가 아니다. 테스트를 고쳐서 통과시킨 것은 기능을 지킨 것이 아니다.
- Claude의 「통과했다」는 보고는 근거가 아니다. 위 명령을 내가 돌린 출력이 근거다.

## 변경 범위

### 고칠 파일

| 파일 · 폴더 | 무엇 때문에 |
|---|---|
| `bakerydemo/**/*.py`(모델 · 뷰 · 블록 · 템플릿 태그 · `urls.py` · `api.py` · `wagtail_hooks.py`) | 없어진 경로와 패널, 자리를 옮긴 모듈(gap C1 · C2 · C4 · C5) |
| `bakerydemo/*/migrations/` | 옛 마이그레이션의 경로(gap C3), 새로 만드는 마이그레이션(gap C6) |
| `bakerydemo/settings/base.py` · `dev.py` | 설치 앱 목록과 이름이 바뀐 설정(gap C1 · C5 · C7 · P4 · P5) |
| `bakerydemo/templates/` | 아이콘 패키지를 바꿀 때 걸리는 줄(gap P4 · F3). 그 밖에는 테스트가 깨질 때만 |
| `bakerydemo/static/` | 아이콘 글꼴을 저장소로 옮길 때만(gap F3) |
| `manage.py` · `bakerydemo/wsgi.py` | 시작 때 불러오는 패키지가 막을 때만(gap P7) |
| `requirements/base.txt` | 목표 판의 범위(gap P1~P5). 묻고 고친다 |
| `CLAUDE.md` | 올린 뒤 「실행 명령」의 가상환경 이름 |
| `notes/` | 기록 |

### 고치지 않을 파일

| 파일 · 폴더 | 까닭 |
|---|---|
| `tests/` · `tests/expected/` | 기준점 태그 뒤에는 고치지 않는다. 기능이 그대로인지를 재는 자다 |
| `.venv/` | 원본. 기대값이 여기서 나오고, 화면을 나란히 볼 때 쓴다 |
| 태그 `legacy-start` | 돌아갈 원본 |
| `bakerydemodb` | 테스트가 모두 통과한 뒤, 내가 시킬 때, 저장소 밖에 복사한 뒤에만 올린다 |
| `bakerydemo/base/fixtures/` | 테스트 DB에 넣는 원본 데이터다. 고쳐야 하면 먼저 묻는다 |
| `requirements/production.txt` · `settings/production.py` · `Dockerfile` · `docker-compose.yml` · `Procfile` · `app.json` · `runtime.txt` · `.travis.yml` · `Vagrantfile` · `vagrant/` | 배포는 이번 범위 밖이다 |
| 저장소 밖(`..\setup` · `..\optional-skills` · `..\.tools`) | 키트다. 읽기만 한다 |

- 모바일 메뉴의 JS(jQuery · bootstrap.js)를 바꿀지는 `notes/problems.md` 문제 9에서 내가 정한다. 정하기 전에는 `bakerydemo/static/js/`와 `templates/includes/header.html`을 고치지 않는다.

## 기준점과 태그

| 태그 | 언제 | 뜻 |
|---|---|---|
| `legacy-start` | 처음부터 있다 | 2022년 원본 |
| 하네스 태그(이름은 내가 정한다) | 3부 끝 | CLAUDE.md · 권한 · 스킬 · 이 문서 |
| 기준점 태그(이름은 내가 정한다) | 4부, 테스트가 원본에서 모두 통과한 뒤 | 돌아올 곳. 이 뒤로 테스트와 기대값을 고치지 않는다 |

- 기준점 태그를 달 때 `.claude/settings.json`에서 `tests/` · `tests/expected/`의 쓰기 규칙을 「묻는다」에서 「막는다」로 옮긴다.
