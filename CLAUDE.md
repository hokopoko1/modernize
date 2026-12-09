# bakerydemo — 2022년 원본을 현행 판으로 올린다

Wagtail 공식 예제 빵집 사이트(64a1021, 2022-04-11)다. 앱 코드는 안쪽 `bakerydemo/`에 있다.

## 목표

- **어디까지**: Wagtail 8.1 · Django 6 · Python 3.12.
- **그대로 둘 것**: 유저가 쓰는 화면과 외부 연동 API(`/api/v2/`), DB의 페이지와 이미지. 기준은 `notes/request.md`의 「유지할 기능」과 `notes/keep.md`의 줄이다.
- **범위 밖**: 관리 화면(`/admin/`)의 모양, 배포 설정(`requirements/production.txt` · `settings/production.py` · Docker · Heroku).
- 완료 기준과 변경 범위는 `harness/CONTRACT.md`에 있다. 풀 문제는 `notes/problems.md`, 근거는 `notes/gap.md`다.

## 실행 명령

가상환경을 활성화하지 않고 그 Python을 경로로 부른다. 명령은 이 폴더(`modernize\bakerydemo`)에서 실행한다. 표기는 Windows PowerShell이고, Git Bash에서는 `.venv/Scripts/python.exe`처럼 `/`로 쓴다.

| 가상환경 | 무엇 | 쓰는 때 |
|---|---|---|
| `.venv` | 원본: Python 3.10.22 · Wagtail 2.16.3 · Django 4.0.10 | 올리기 전. 기대값은 여기서만 나온다 |
| `.venv312` | 목표 판: Python 3.12.16 · Wagtail 8.1.1 · Django 6.1.4 | 올리는 동안과 올린 뒤. 지금 앱 코드는 이 판에서만 돈다 |

| 하는 일 | 명령 |
|---|---|
| 서버 | `.\.venv312\Scripts\python.exe manage.py runserver 8040` |
| 테스트 | `.\.venv312\Scripts\python.exe manage.py test` |
| 경고까지 보며 테스트 | `.\.venv312\Scripts\python.exe -Wa manage.py test` |
| Django 점검 | `.\.venv312\Scripts\python.exe manage.py check` |
| 빠진 마이그레이션 | `.\.venv312\Scripts\python.exe manage.py makemigrations --check --dry-run` |
| 설치된 판(`.venv`) | `py -3.12 ..\setup\kituv.py pip list -p .venv` |
| 설치된 판(`.venv312`) | `.\.venv312\Scripts\python.exe -m pip show wagtail django` |

- 명령은 한 줄에 하나씩 실행한다. `;` · `&&`로 잇거나 앞에 `cd`를 붙이면 권한 규칙과 맞지 않아 확인 창이 뜬다.
- 테스트는 별도 테스트 DB를 쓴다. 실제 DB(`bakerydemodb`)는 테스트가 바꾸지 않는다.
- 설치하기 전에는 그 가상환경으로 켠 서버를 끈다(Windows는 쓰는 파일이 잠긴다).
- 답과 보고는 한국어로 쓴다.

## 폴더 규칙

| 폴더 · 파일 | 역할 | Claude가 해도 되는 일 |
|---|---|---|
| `notes/` | 기록: 요청 · 체크리스트 · 차이 분석 · 문제 · 판단 | 묻지 않고 쓴다. `request.md`와 `decisions.md`는 사람의 것이라 고치지 않는다 |
| `tests/` | 기능 중심 테스트 | 기준점 태그 전에만 쓴다. 그 뒤에는 고치지 않는다 |
| `tests/expected/` | 기대값: 원본이 실제로 낸 출력 | 기준점 태그 전에 한 번만, 쓸 때마다 묻고 쓴다. 그 뒤에는 고치지 않는다 |
| `harness/` | 검증 기준(`CONTRACT.md`) | 묻고 고친다 |
| `requirements/` · `requirements.txt` | 설치 목록 | 묻고 고친다 |
| `.claude/` | 스킬 · 권한 | 묻고 고친다 |
| `bakerydemo/` · `manage.py` | 앱 코드 · 템플릿 · 마이그레이션 | 올리는 동안 `harness/CONTRACT.md` 「변경 범위」 안에서 고친다 |
| `bakerydemo/base/fixtures/` | 예제 데이터(테스트 DB에 넣는 원본 데이터) | 묻고 고친다 |
| `.venv/` | 원본 가상환경 | 바꾸지 않는다(설치 · 삭제 · 파일 수정 모두) |
| `bakerydemodb` | 실제 DB | 사람이 시킬 때만, 저장소 밖에 복사한 뒤에 바꾼다 |
| 저장소 밖(`..\`) | 키트: 셋업 · 선택 스킬 · 도구 | 읽기만 한다. DB 복사본만 `..\`에 둔다 |

## 공통 규칙

- **목표 판으로 한 번에 올린다.** 새 가상환경 `.venv312`에 목표 판을 설치하고, 테스트가 모두 통과할 때까지 앱 코드를 고친다. 판을 나눠 올릴지는 사람이 정한다.
- **테스트와 기대값은 고치지 않는다.** 테스트가 실패하면 테스트도 기대값도 두고, 무엇이 깨졌는지 원인부터 알린다. 같은 실패를 한 번 고쳐 보고도 깨지면 멈춘다.
- **지키는 것은 「옳은 동작」이 아니라 「지금 동작」이다.** 기대값은 원본(태그 `legacy-start`와 `.venv`)이 실제로 낸 출력에서만 꺼낸다. 원본의 버그도 지키고 표시만 한다. 새 판이 결과를 바꾸면 원본 동작을 재현할지 기대값을 바꿀지는 사람이 정해 `notes/decisions.md`에 적는다.
- **테스트를 속이지 않는다.** 테스트 데이터의 값에 맞춘 분기나 상수를 넣지 않는다. 테스트를 건너뛰게 하거나 지우지 않는다.
- **고칠 때는 올리기에 필요한 것만 고친다.** 관련 없는 정리 · 모양 바꾸기는 하지 않는다.
- **원본 가상환경 `.venv`와 태그 `legacy-start`는 건드리지 않는다.**
- **실제 DB는 사람이 시킬 때만 올린다.** 올리기 전에 `Copy-Item bakerydemodb ..\bakerydemodb.before`로 복사한다. git은 가상환경과 DB를 되돌리지 않는다.
- **설치는 묻고 한다.** 패키지 설치와 가상환경 만들기는 실행 전에 무엇을 설치하는지 알린다.
- **커밋 · 태그 · 푸시는 사람이 한다.** 요청받지 않으면 `git commit` · `git tag` · `git push`를 하지 않는다. `git reset --hard` · `git clean`은 하지 않는다.
- 직접 확인하지 못한 것은 「추측」이라고 쓴다.

## 보고 형식

1. 결론 한 줄
2. 표 하나: 구분 | 항목 | 결과 | 근거(파일:줄 또는 명령 출력)
3. 읽을 곳: 이번에 바꾼 파일과 그 안의 절
4. 내가 판단할 것: 사람이 정하거나 직접 확인할 것 1~3줄

- 테스트 결과는 명령 출력의 요약 줄(`Ran N tests` · `OK` · `FAILED (…)`)을 그대로 붙인다. 건너뛴 테스트가 있으면 수를 적는다.
- 기능은 번호만이 아니라 `notes/keep.md`의 기능 이름으로 말한다.
- 직접 확인하지 못한 것은 「추측」이라고 쓴다.
