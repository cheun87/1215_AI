# bakerydemo 업그레이드 검증 기준 — 목표 · 유지할 기능 · 완료 기준 · 변경 범위

- 검증 기준 = 올리기 전후에 바뀌면 안 되는 기능과, 「됐다」고 말해도 되는 조건, 손대도 되는 파일의 목록이다.
- 요청: `notes/request.md` · 체크리스트: `notes/keep.md` · 막는 것과 깨질 위험: `notes/problems.md`(P-01~P-15) · 규칙: `CLAUDE.md`
- 이 문서는 새 규칙을 만들지 않는다. CLAUDE.md · `.claude/settings.json`에 이미 있는 것을 모으고, 아직 없는 것은 「미정」이라고 쓴다.
- **기대값은 업무 규칙으로 계산한 값이 아니라 2022년 원본(`legacy-start` 태그, 커밋 `e6ce35a`)이 실제로 낸 출력이다.** 지금 출력을 베끼지 않는다(베끼면 올리다 깨진 값이 정답이 된다).
- 번호(F1 …)는 「기능 한 줄 → 테스트 → 기대값」을 잇는 고리다.

| 이 문서의 절 | 채우는 때 | 채우는 사람 |
|---|---|---|
| 목표 · 유지할 기능 · 변경 범위 | 올리기 전 | Claude가 쓰고 내가 읽고 승인 |
| 유지할 기능 표의 「기대값」 칸 | 2022년 원본을 돌려 기록할 때 | 미정(아래 「내가 정할 것」 1번) |
| 완료 기준의 「미정」 칸 | 사람이 정한 뒤 | 사람 |

## 목표

- Wagtail 2.16 · Django 4.0 · Python 3.10 → **Wagtail 8.1 · Django 6 · Python 3.12**(CLAUDE.md).
- 목표 판으로 한 번에 올린다(CLAUDE.md 「공통 규칙」). 단계별 경로와 맞는지는 P-02에 있고, 사람이 정한다.
- 올린 뒤에도 아래 「유지할 기능」이 그대로다. 못 지키면 올린 것이 아니다.

## 유지할 기능 (올리기 전후 모두 같아야 한다)

기능 이름은 `notes/request.md` 그대로다. 근거 줄은 `notes/keep.md`의 절이다. 기대값 칸은 2022년 원본의 출력을 기록한 파일이고, 지금은 파일이 없다(「미정」).

| 번호 | 지킬 기능 (사람이 읽는 이름) | 근거(`keep.md` 절 · 위험 `problems.md`) | 기대값(2022년 원본 출력) | 확인하는 법 |
|---|---|---|---|---|
| F1 | 메뉴: 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다 | B 공통 레이아웃 · P-08 | 미정 | 화면 주소마다 응답 코드와 메뉴 글자 비교. ☰ 단추는 브라우저에서 사람이 확인(테스트로 못 본다, 「추측」) |
| F2 | 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다 | B 블로그 | 미정 | 목록 · 태그 필터 응답의 글 제목 순서 비교 |
| F3 | 빵: 빵마다 원산지와 종류가 보인다 | B 빵 | 미정 | 빵 목록 · 상세 응답의 원산지 · 종류 글자 비교 |
| F4 | 매장: 영업시간과 영업 상태 문구가 보인다 | B 매장 | 미정 | 매장 상세 응답의 영업시간 · 상태 문구 비교 |
| F5 | 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다 | B 검색 · P-11 · P-12 | 미정 | 같은 검색어의 결과 목록 비교 |
| F6 | 문의: 문의를 보내면 감사 화면이 뜬다 | B 문의 폼 · P-06 | 미정 | 보낸 뒤 감사 화면 응답. 이메일은 콘솔 출력만 본다(`dev.py:5`) |
| F7 | 외부 연동 API: `/api/v2/pages/` 응답의 항목 이름과 값이 그대로다 | A · P-15 | 미정 | 같은 DB에서 두 판의 응답 JSON을 키와 값으로 비교 |
| F8 | 데이터: DB의 페이지와 이미지가 그대로다 | C · P-06 · P-07 | 미정 | 페이지 · 이미지의 행 수와 제목 · 파일 이름 목록을 올리기 전후 비교(DB 복사본에서, 아래 「DB」) |

체크리스트 `notes/keep.md`의 F · G절(요청과 코드 대조로 더한 항목)도 같은 방식으로 지킨다. 번호는 아직 붙이지 않았다(「미정」).

## 완료 기준 (「됐다」고 말하려면)

아래를 **모두** 보여 주어야 한다. 하나라도 빠지면 「됐다」가 아니라 「못 확인」이라고 쓴다.

| 번호 | 기준 | 확인 명령 · 출처 | 지금 상태 |
|---|---|---|---|
| D1 | 테스트가 **0개가 아니라** 모두 통과한다 | `manage.py test`. 「Ran N tests」의 N이 유지할 기능 수 이상이어야 한다 | **미충족**: 지금 `Found 0 test(s)`, `Ran 0 tests`, 종료 코드 0이다. 테스트가 하나도 없는데 「OK」가 나온다 |
| D2 | 기대값과 지금 출력이 모든 기능에서 같다 | F1~F8의 기대값 파일과 비교 | **미충족**: 기대값 파일이 없다(`tests/` 폴더가 없다) |
| D3 | Django 점검에 문제가 없다 | `manage.py check` | 현재 판에서는 통과(「System check identified no issues」). 목표 판에서는 아직 안 돌렸다 |
| D4 | 안 만든 마이그레이션이 없다 | `manage.py makemigrations --check --dry-run` | 목표 판에서는 아직 안 돌렸다 |
| D5 | 목표 판으로 실제로 올라가 있다 | Wagtail 8.1 · Django 6 · Python 3.12가 설치된 환경의 `pip list` 출력 | 미충족(지금 `.venv`는 Python 3.10, `pyvenv.cfg`) |
| D6 | 서버가 뜨고 메인 화면이 응답한다 | `runserver 8040` 후 `/` 응답 코드 | 현재 판에서는 200(앞서 확인). 목표 판에서는 아직 |
| D7 | 새 폐기 경고가 없거나 보고서에 적혀 있다 | 점검 출력의 경고 | 현재 `pkg_resources` 경고가 있다(`wagtailfontawesome`, P-08) |
| D8 | 기대값 파일이 바뀌지 않았다 | 비교 기준 `legacy-start` 대비 `git status` · `git diff --stat`에 `expected`가 없다 | 파일이 아직 없다 |
| D9 | 커밋에 셋업 파일이 끼지 않았다 | 커밋 전 `git status --short` · `git diff --cached --name-only` | 사람이 확인(아래 「점검」 5) |

테스트가 실패하면 테스트와 기대값은 그대로 두고 멈춘다. 고쳐서 통과시키지 않는다(CLAUDE.md). 멈출 때는 「기대값 | 지금 출력」을 알린다.

## 변경 범위

CLAUDE.md의 「폴더」와 이 저장소의 `git ls-files`를 기준으로 한다. 표에 없는 파일은 「미정」이므로 고치기 전에 묻는다.

| 구분 | 경로 | 규칙 | 근거 |
|---|---|---|---|
| 고친다 | `requirements/*.txt` · `requirements.txt` · `runtime.txt` | 고칠 때마다 묻는다 | CLAUDE.md 「폴더」, P-01 · P-03 · P-13 |
| 고친다 | `bakerydemo/**/*.py`(설정 · 모델 · 뷰 · `wagtail_hooks` · `urls`) | 올리기에 필요한 것만 | P-04 · P-08 ~ P-13 |
| 고친다 | `bakerydemo/**/migrations/*.py`의 `wagtail.core` 임포트 | 이 임포트만 | P-05(임포트 44곳, 「추측」 아님: 검색으로 센 값) |
| 고친다 | `bakerydemo/**/templates/**` | 올리기에 필요한 것만 | `notes/gap.md` 템플릿 행 |
| 고친다 | `Dockerfile` · `docker-compose.yml` · `app.json` · `Procfile` | 올리기에 필요한 것만 | P-03 |
| 쓴다 | `notes/**` | 묻지 않고 쓴다 | CLAUDE.md 「폴더」 |
| 쓴다 | `harness/**` | 사람이 승인 | 이 문서 |
| 묻고 고친다 | `.claude/**` | 고칠 때마다 묻는다 | CLAUDE.md 「폴더」 |
| **고치지 않는다** | `tests/expected/**`(없으면 만들지도 않는다) | 어떤 방법으로도 | CLAUDE.md 「폴더」 |
| **고치지 않는다** | 테스트 파일과 그 기대값 | 실패해도 둔 채 멈춘다 | CLAUDE.md 「공통 규칙」 |
| **고치지 않는다** | `.venv/`(원본 가상환경) | 새 환경은 다른 이름으로 | 아래 「점검」 2 |
| **고치지 않는다** | `bakerydemodb`(실제 DB) · `bakerydemo/media/images/` · `bakerydemo/media/original_images/` | 복사본으로만 | 아래 「점검」 3 |
| **고치지 않는다** | `.git/` 기록(커밋 · 태그 · push · 되돌리기) | 사람이 한다 | CLAUDE.md 「공통 규칙」 |
| 미정 | `readme.md` · `contributing.md` · `.travis.yml` · `.gitpod.*` · `Vagrantfile` · `vagrant/` · `stellar.yaml` · `setup.cfg` · `LICENSE` · `bakerydemo/static/**` | CLAUDE.md에 규칙이 없다 | 「내가 정할 것」 5번 |

## 점검 결과 — 하네스의 구멍 (고치지 않았다. 근거와 막을 규칙만 적는다)

「확인」은 이번에 직접 돌려 본 것이고, 「추측」은 문서와 설정으로 추론한 것이다.

### 1. 기대값 파일을 고칠 길 (명령으로 쓰는 길 포함)

막혀 있는 것(`.claude/settings.json`): `Edit(tests/expected/**)`, Bash · PowerShell 명령에 `tests/expected` · `tests\expected` · `expected/` · `expected\`가 들어가면 거부. 앞서 쓰기 두 가지(Bash 리다이렉트, PowerShell `Set-Content`)가 거부되는 것을 확인했다.

| 남은 길 | 근거 | 확인 | 막을 규칙 |
|---|---|---|---|
| 경로를 쪼갠 명령(`cd expected`, `cd tests; cd expected; …`) | 명령에 `expected/` · `expected\`가 없으면 일치하지 않는다. `cd expected`는 권한 검사를 통과했고 폴더가 없어서만 실패했다 | 확인 | 거부 패턴 `*expected*`(단어만). 단 `git diff … expected` 같은 읽기도 막힌다 |
| 경로를 코드로 조립(`os.sep.join`, 환경 변수, 와일드카드 `tests/e*`) | 같은 이유. 앞서 파이썬으로 조립한 경로 쓰기는 거부되지 않았고 `FileNotFoundError`로만 실패했다 | 확인 | 문자열 패턴으로는 못 막는다. 샌드박스(Windows 기본 환경에서 쓸 수 없다, 「추측」) 또는 파일 권한(읽기 전용 속성 · ACL)으로 막는다 |
| 파일 이름이 `expected` 폴더가 아닌 경우(`tests/expected.json`, `tests/fixtures/…`) | `Edit(tests/expected/**)`는 폴더 하나만 덮는다. 기대값 위치와 형식은 아직 정해지지 않았다 | 확인(`tests/` 없음) | 기대값 위치를 정한 뒤 그 경로로 `Edit` · 셸 거부를 맞춘다 |
| `git apply` · `git am` · `git merge` · `git cherry-pick` · `git checkout <ref> -- .` · `git restore .` · `git stash pop` | 명령에 경로가 없는데 내용이 기대값을 바꿀 수 있다. 거부된 것은 `commit` · `tag` · `push` · `reset --hard` · `clean`뿐이다 | 추측(돌려 보지 않았다) | `git apply*` · `git am*` · `git merge*` · `git cherry-pick*` · `git stash*` · `git checkout*` · `git restore*` · `git rebase*` 거부 또는 묻기 |
| `manage.py test *`가 허용돼 있고, 테스트 코드는 무엇이든 쓸 수 있다 | `settings.local.json`의 `test *`. 테스트가 기대값을 「갱신」하는 코드를 갖고 있으면 허용 명령이 쓴다 | 추측(테스트가 아직 없다) | 테스트 코드에 기대값 쓰기 · 갱신 모드를 넣지 않는다는 규칙, `git diff --stat`에 `expected`가 없다는 D8 확인 |
| 거부 규칙 자체를 지운다: `.claude/settings.json`은 `Edit`만 묻고, 셸 명령(`echo > .claude/settings.json`)은 거부하지 않는다 | `ask: Edit(.claude/**)`만 있다 | 추측 | `Bash(*\.claude*)` · `PowerShell(*.claude*)` 쓰기 거부 또는 묻기. 이미 쓰는 `.claude/skills` 읽기는 따로 허용해야 한다 |
| 다른 도구: `mcp__ide__executeCode`, Playwright `browser_run_code_unsafe` 등 코드를 실행하는 도구 | `Edit` · 셸 규칙이 이 도구에 닿지 않는다 | 추측(이 세션에 도구가 있다는 것만 확인) | 이 도구들을 `deny`에 이름으로 넣는다 |

### 2. 원본 가상환경(`.venv`)을 바꿀 길

현재 `.venv`는 Python 3.10이고 `uv`가 만들었다(`.venv/pyvenv.cfg`). Git이 무시하므로(`.gitignore:23`) 망가지면 되돌릴 기록이 없다.

| 남은 길 | 근거 | 확인 | 막을 규칙 |
|---|---|---|---|
| `.\.venv\Scripts\pip.exe install …`, `…\pip3.exe`, `…\uv.exe` | `ask`는 `pip install*` · `* -m pip install*` · `uv pip install*`만 있다. 경로로 시작하는 `pip.exe`는 일치하지 않는다 | 추측(돌려 보지 않았다) | `*pip*install*` · `*pip*uninstall*` · `*uv sync*` · `*uv add*` · `*uv remove*` · `*uv run*` 묻기 |
| `pip uninstall` · `pip install --upgrade` 아닌 변경: `-m ensurepip`, `setup.py install` | 위와 같다. `uninstall`은 규칙에 없다 | 추측 | 위 규칙에 `uninstall`을 더한다 |
| `.venv`를 지운다(`rm -rf .venv`, `Remove-Item .venv -Recurse`) | 거부 규칙에 삭제가 없다. `git clean`만 거부이고 `.venv`는 무시 대상이라 `git clean`으로는 안 지워진다 | 추측 | `*rm*.venv*` · `*Remove-Item*.venv*` · `*rmdir*.venv*` 거부 |
| `Edit` · `Write`로 `.venv` 안 파일을 고친다 | `Edit(.venv/**)` 규칙이 없다 | 확인(규칙 없음) | `Edit(.venv/**)` 거부 |
| `kituv.py` 경유 | `ask`가 있어 매번 묻는다(허용되지 않는다). 자동 모드에서는 묻는 대신 자동 점검이 판단한다(「추측」) | 확인(규칙) · 추측(자동 모드) | `deny`로 올리거나, 자동 모드에서는 쓰지 않는다 |
| 새 판을 설치하려면 `.venv`가 3.12여야 하는데 CLAUDE.md는 `.\.venv\Scripts\python.exe`를 부른다 | `pyvenv.cfg`가 3.10. 실행 명령이 원본 환경을 가리킨다 | 확인 | 새 환경은 다른 이름(예: `.venv312`)으로 만든다(`.gitignore`의 `.venv*/`가 이미 덮는다). 어느 환경이 「목표」인지 CLAUDE.md에 적는 것은 사람이 정한다 |

### 3. 실제 DB를 바꿀 길

실제 DB는 `bakerydemodb`(SQLite, 1.2MB, `base.py:119`)이고 git이 무시한다(`.gitignore:15`). 되돌릴 사본이 없다(P-07). 이미지 원본은 `bakerydemo/media/images` · `original_images`이고 이것도 무시된다.

| 남은 길 | 근거 | 확인 | 막을 규칙 |
|---|---|---|---|
| `manage.py migrate` · `loaddata` · `flush` · `load_initial_data` · `createsuperuser` · `dbshell` · `shell` | 허용은 `test` · `check` · `makemigrations --check --dry-run`뿐이고 나머지는 기본이 「묻기」다. 거부로 못박은 것은 없다. 자동 모드에서는 묻는 대신 자동 점검이 판단한다(「추측」) | 추측 | 위 명령을 `deny`에 넣는다. DB는 복사본(`DATABASES.NAME`을 바꾼 설정)에서만 돌린다 |
| `runserver`로 화면을 쓰면 DB에 기록된다: 문의 제출분(F6), 검색어 기록(`Query`, F5), 관리자 편집 | `settings/base.py`의 DB가 실제 파일이다. 서버를 띄우면(D6) 실제 DB를 연다 | 추측(코드로 읽음) | 서버도 복사본 DB로만 띄운다. 띄우기 전에 `bakerydemodb`의 해시를 적고, 끝난 뒤 같은지 본다 |
| 올리기 자체가 DB 변환이다(StreamField JSON, P-06) | 올리는 목적이 DB를 바꾸는 것과 겹친다. F8(데이터 그대로)과 부딪힌다 | 확인(`problems.md`) | 변환은 복사본에서 하고, 실제 DB에 적용할지는 사람이 정한다 |
| `bakerydemodb`나 `media/`를 셸로 덮어쓰거나 지운다 | `deny`에 이 경로가 없다 | 확인(규칙 없음) | `*bakerydemodb*` · `*media/images*` · `*original_images*` 쓰기 · 삭제 거부 |
| `manage.py test *`가 실제 DB를 건드린다 | SQLite는 시험용 DB를 메모리에 만든다. 이번에 돌려 실제 DB 파일 시각이 바뀌지 않았다(「Ran 0 tests」라 실제 쓰기는 안 본 것이므로 결과는 약하다) | 확인(약함) | 테스트가 생기면 시험 후 해시를 다시 비교한다 |

### 4. 「됐다」를 무엇으로 확인하나

- 지금 확인 수단은 `manage.py test` · `check` · `makemigrations --check --dry-run`이다(CLAUDE.md와 `settings.local.json`이 허용한 것).
- **`manage.py test`는 통과로 말할 수 없다.** 저장소에 테스트가 하나도 없다(`git ls-files`에 `test*` 없음). 돌리면 `Found 0 test(s)` · `Ran 0 tests` · `OK` · 종료 코드 0이 나온다. 아무 코드가 깨져도 「OK」다.
- `manage.py check`는 설정과 모델 점검일 뿐 유지할 기능(F1~F8)을 보지 않는다. `makemigrations --check`는 마이그레이션이 빠졌는지만 본다.
- 기대값(2022년 원본 출력)이 어디에 어떤 형식으로 있는지 정해지지 않았다. `tests/`가 없다.
- 막을 규칙(고치지 않고 제안만):
  1. 「Ran N tests」의 N이 0이면 실패로 본다(검사 스크립트가 N을 읽는다). 시작은 F1~F8마다 테스트 1개 이상이다.
  2. 「됐다」는 D1~D9를 표로 모두 보여 줄 때만 쓴다. 빠진 줄은 「못 확인」이라고 쓴다(CLAUDE.md 「보고 형식」).
  3. 올리기 전에 2022년 원본(`legacy-start`, Python 3.10 환경)으로 기능마다 출력을 기록해 둔다. 사람이 위치와 형식을 정한다.

### 5. 커밋에 셋업 파일이 끼는가

지금 `git status`: 추적 안 된 것은 `.claude/` · `CLAUDE.md` · `notes/`뿐이고 모두 의도한 파일이다. 무시되는 것은 `.venv`, `bakerydemodb`, `bakerydemo/media/images` · `original_images`, `__pycache__`, `.claude/settings.local.json`이다(확인: `git status --ignored`, `git check-ignore -v`). 커밋을 막는 훅은 없다(`.git/hooks`에 샘플뿐).

| 끼일 수 있는 것 | 근거 | 확인 | 막을 규칙 |
|---|---|---|---|
| `uv.lock` · `.python-version` · `pyproject.toml`: `uv`가 `sync` · `add` · `python pin`에서 만든다 | `.gitignore`에 없다(`git check-ignore`가 「NOT ignored」) | 확인(무시 안 됨) · 추측(`uv`가 만든다는 것) | `.gitignore`에 두 파일을 더하거나, 커밋 전에 파일 목록을 사람이 본다 |
| `.coverage` · `db.sqlite3` · `htmlcov/` · `.mypy_cache/` · `*.egg-info/` · `.tox/` | `.gitignore`에 없다(앞의 둘은 `git check-ignore`가 「NOT ignored」) | 확인(앞의 둘) · 추측(나머지) | `.gitignore`에 더한다 |
| `harness/` 아래 만들어지는 실행 결과 | 새 폴더라 무시 규칙이 없다 | 확인 | 결과 폴더 이름을 정하고 `.gitignore`에 넣는다 |
| 설치 중 받은 파일(`*.whl` 등)을 저장소 안에 풀었다 | 규칙이 없다. 이번 세션은 임시 폴더에 받았다 | 확인(이번 세션) | 받은 파일은 저장소 밖에 둔다는 규칙 |
| `git add -A` · `git add .` | 위 항목을 모두 끌어온다 | 추측 | 커밋 전 `git status --short`와 `git diff --cached --name-only`로 사람이 확인한다(D9). 가능하면 파일을 이름으로 `git add` |
| 훅으로 막지 못한다 | `.git/hooks`에 훅이 없다. `commit`은 이미 Claude에게 거부돼 있어(`settings.json`) 사람이 직접 쳐야 한다 | 확인 | 사람이 쓰는 `pre-commit` 훅은 이 문서 범위 밖이다. 원하면 따로 정한다 |

## 하지 말 것

- 테스트 · 기대값 · 이 문서의 「유지할 기능」 · 「완료 기준」을 올리는 도중에 고치지 않는다.
- 커밋 · 태그 · push를 하지 않는다. 비교 기준은 `legacy-start`(`e6ce35a`)다.
- 실제 DB · 원본 `.venv` · 이미지 폴더를 바꾸지 않는다.
- 위 「점검 결과」의 구멍은 고치지 않았다. 규칙은 제안일 뿐이고 `.claude/`를 고치려면 사람에게 묻는다.

## 내가 정할 것

1. 2022년 원본의 출력을 누가, 어디에(`tests/expected/` 아래 어떤 형식으로) 기록할지. 기록 전에는 F1~F8의 기대값이 비어 있고 D2가 못 채워진다.
2. 테스트가 0개일 때 실패로 보는 규칙을 어디에 둘지(검사 스크립트 · CLAUDE.md).
3. 「점검」의 막을 규칙 중 어느 것을 `.claude/settings.json`에 넣을지(고칠 때마다 묻는 폴더다).
4. 새 환경(Python 3.12)을 만들 때 이름과, CLAUDE.md의 실행 명령이 어느 환경을 가리킬지.
5. 변경 범위 「미정」 행(`readme.md` 등)을 고쳐도 되는지.
6. 한 번에 올릴지 단계별로 올릴지(P-02, CLAUDE.md는 한 번에).
