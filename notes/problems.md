# 문제 기록 (초안)

`notes/gap.md`의 차이 분석을 문제 단위로 묶은 초안이다. 무엇을 올릴지는 각 문제 끝의 `올릴지` 칸에 표시해서 고른다.

- 참고: `notes/request.md`(요청), `notes/gap.md`(차이 분석), `notes/keep.md`(지킬 기능 체크리스트)
- 문제로 올린 기준: ① 올리기를 막는 줄, ② 체크리스트의 기능을 깨뜨릴 수 있고 구체적인 원인이 있는 줄.
- 나머지는 맨 아래 「올리지 않은 줄」에 이유 한 줄과 함께 모았다.
- 근거의 파일:줄과 상태(확인/「추측」)는 `gap.md`의 것을 그대로 가져왔다. 새로 확인한 사실은 없다.
- 「직접 해 볼 확인 방법」의 명령은 제안이다. 이 초안을 쓰면서 실행해 보지는 않았다. 명령은 저장소 루트(`bakerydemo/`)에서 실행하는 것을 가정했다.

## 얽힘 묶음

서로 얽혀서 따로 풀 수 없는 것을 먼저 밝힌다. 각 문제에도 같은 내용을 적었다.

| 묶음 | 문제 | 왜 얽혀 있는가 |
|---|---|---|
| **A. 버전 경로** | P-01, P-02, P-03, P-04, P-05, P-06, P-07 | Python 3.12는 Wagtail 5.2부터, Django 6.0은 Wagtail 7.2부터 지원된다. `wagtail.core` 제거와 패널 제거(5.0), StreamField JSON 변환(3.0~5.x)이 올리는 순서를 정한다. 기존 마이그레이션이 `wagtail.core`를 임포트해서 코드와 마이그레이션을 같은 기착점에서 같이 손봐야 한다. 백업은 이 전부의 선행 조건이다. |
| **B. 풀 시점이 경로에 묶임** | P-08, P-09, P-10 | 각각 독립된 패키지 문제지만, 깨지는 시점이 경로의 기착점에 달려 있다. P-08은 Wagtail 5.0과 Django 6.0 두 시점, P-09는 Wagtail 6.0, P-10은 Django 5.2 이상이다. |
| **C. 검색** | P-11, P-12 | 둘 다 `/search/`와 검색 백엔드에 걸려 있다. P-11은 임포트와 기록 데이터, P-12는 운영 백엔드다. |
| **D. 운영 환경** | P-12, P-13, P-03 | 운영의 검색·저장소·Postgres 이미지가 같은 배포 구성(`settings/production.py`, `docker-compose.yml`)에 있다. |

P-14(사이트맵)와 P-15(외부 연동 API)는 다른 문제와 얽히지 않는다. 다만 둘 다 업그레이드 전에 현재 상태를 저장해 두어야 비교할 수 있다.

---

## P-01. Django와 Wagtail 버전 상한이 새 버전을 막는다

- **구분**: 막음 (묶음 A)
- **상태**: 확인
- **영향 기능**: 전부
- **근거**
  - `requirements/base.txt:1`의 `Django>=4.0,<4.1`. Wagtail 8.1.1은 `Django>=5.2`를 요구한다(PyPI `requires_dist`).
  - `requirements/base.txt:3`의 `wagtail>=2.16,<2.17`.
  - 하위 의존성도 안 맞는다. 8.1.1 요구치와 설치본(`pip list -p .venv`)은 다음과 같다. modelcluster ≥6.5(설치 5.3), treebeard ≥4.8(4.7.1), DRF ≥3.18(3.15.1), bs4 ≥4.13.3(4.9.3), Willow ≥1.11(1.4.1), django-filter ≥23.3(21.1), taggit ≥5,<7(2.1.0). 새 의존성은 django-ninja, pydantic, laces, django-tasks, modelsearch다.
  - 지원 표: Wagtail 8.1은 Django 5.2·6.0·6.1, Python 3.11~3.15.
- **완료 상태**: `requirements/`가 선택한 기착점(P-02)의 Wagtail·Django·Python 조합과 충돌 없이 해석된다. 최종적으로 Wagtail 8.1.x, Django 6.0 또는 6.1, Python 3.12에서 설치와 `manage.py check`가 통과한다.
- **직접 해 볼 확인 방법**
  1. 설치 없이 충돌만 본다: Python 3.12 가상환경에서 `python -m pip install --dry-run -r requirements.txt`. 현재는 상한 때문에 8.1이 후보가 되지 않는다.
  2. `python -m pip install --dry-run "wagtail==8.1.1" "Django==6.0.*"`로 새 조합의 충돌 메시지를 본다.
  3. 현재 설치본은 `py -3.12 ..\setup\kituv.py pip list -p .venv`로 본다.
- **얽힘**: P-02(경로), P-03(런타임)과 함께 푼다. 한 번에 올리는 조합은 성립하지 않는다.
- **올릴지**: [ ]

## P-02. 한 번에 점프할 수 없다 (단계별 경로가 없다)

- **구분**: 막음 (묶음 A)
- **상태**: 확인
- **영향 기능**: 데이터(페이지, 이미지, 본문), 전부
- **근거**
  - 공식 「Upgrading Wagtail」은 한 번에 한 feature release씩 올리라고 한다. 이유는 마이그레이션이 한꺼번에 실패하기 쉽다는 것이다.
  - 2.16은 Python ≤3.10인데 8.1은 3.10을 지원하지 않는다(8.1 노트 "Removed support for Python 3.10").
  - 지원 표 기준 후보 기착점: 3.0(모듈 이동·패널 통합·JSON 도입), 4.2, 5.2 LTS(Python 3.12), 6.x와 7.0 LTS(modeladmin 분리·`Query` 이동), 7.2(Django 6.0), 8.1. 이 기착점 목록은 지원 표와 노트에서 도출한 것으로, 확정된 계획이 아니다.
- **완료 상태**: 기착점 목록이 정해져 있고, 각 기착점에서 `migrate`와 `manage.py check`가 통과하며, `notes/keep.md` 체크리스트를 그 기착점에서 한 번씩 돌렸다는 기록이 있다.
- **직접 해 볼 확인 방법**
  1. 공식 지원 표(https://docs.wagtail.org/en/stable/releases/upgrading.html)에서 Wagtail 2.16과 8.1의 Python·Django 칸을 직접 읽는다.
  2. 기착점마다 DB 복사본에서 `python manage.py migrate`를 돌려 성공하는지 본다(P-07의 백업본 사용).
- **얽힘**: P-01, P-03~P-07과 같은 묶음이다. 기착점이 정해져야 나머지 문제의 "언제 풀 것인가"가 정해진다.
- **올릴지**: [ ]

## P-03. 런타임(Python, Docker, Heroku, Postgres)이 새 버전과 안 맞는다

- **구분**: 막음 (묶음 A, D)
- **상태**: 확인
- **영향 기능**: 배포 전체
- **근거**
  - `runtime.txt:1`은 Python 3.10.2, `Dockerfile:1,33`은 Python 3.9다. 현재 `.venv`도 Python 3.10이다(`.venv/pyvenv.cfg`).
  - Django 6.0과 6.1은 Python 3.12 이상을 요구한다.
  - `docker-compose.yml`의 `postgres:14.1`. Django 6.1은 PostgreSQL 14 지원을 중단했다(6.1 노트). 6.0은 14를 허용한다.
  - SQLite는 문제 없다. Python 3.12.10에 SQLite 3.49.1이 들어 있어 Django 6.1의 최소 3.37을 충족한다.
- **완료 상태**: `runtime.txt`와 `Dockerfile`이 Python 3.12 이상으로 정해져 있다. 운영과 개발이 같은 Python으로 이미지가 빌드되고 기동한다. Django 6.1을 쓰기로 했다면 Postgres가 15 이상이다. 6.0이면 현재 14.1을 유지한다고 결정돼 있다.
- **직접 해 볼 확인 방법**
  1. `python --version`과 `py -3.12 -c "import sqlite3;print(sqlite3.sqlite_version)"`로 로컬 값을 본다.
  2. 운영의 Python과 Postgres 버전은 배포 환경에서 직접 확인한다.
  3. 이미지 빌드는 `docker compose build`로 확인한다.
- **얽힘**: P-01(Django 선택이 Postgres 요구를 정한다), P-13(운영 구성)과 함께 푼다.
- **올릴지**: [ ]

## P-04. `wagtail.core` 모듈과 편집 패널이 제거돼 임포트가 모두 깨진다

- **구분**: 막음 (묶음 A)
- **상태**: 확인
- **영향 기능**: 전부(앱이 기동하지 않음)
- **근거**
  - `wagtail.core.*` 임포트: `base/models.py:16-17`, `base/blocks.py:3`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `search/views.py:5`, `urls.py:9`, `base/templatetags/navigation_tags.py:3`, `base/management/commands/load_initial_data.py:8`(`bakerydemo/` 아래). 5.0에서 `wagtail.core` 모듈이 제거됐다.
  - 앱 등록: `settings/base.py:60`의 `'wagtail.core'`.
  - 편집 패널: `edit_handlers` 임포트(`base/models.py:8,19`, `blog/models.py:13,16,18`, `breads/models.py:7,14`, `locations/models.py:10,13`)와 `StreamFieldPanel`·`ImageChooserPanel`·`SnippetChooserPanel`·`PageChooserPanel` 사용처. 5.0에서 제거돼 `wagtail.admin.panels`의 `FieldPanel`로 통합됐다. `PageChooserPanel`은 `page_type` 인자가 없다(`base/models.py:257,269-277`).
- **완료 상태**: 저장소에서 `wagtail.core`, `edit_handlers`, 특수 패널 클래스를 찾는 검색 결과가 0건이고, `python -Wa manage.py check`에 해당 폐기 경고가 없다.
- **직접 해 볼 확인 방법**
  1. `grep -rn "wagtail\.core\|edit_handlers\|StreamFieldPanel\|ImageChooserPanel\|SnippetChooserPanel\|PageChooserPanel" bakerydemo --include=*.py`. 현재 상태에서는 결과가 나온다. 마이그레이션 폴더 결과는 P-05로 센다.
  2. Wagtail 3.0 이상에서는 `wagtail updatemodulepaths --list`가 바뀔 파일 목록만 보여 준다(3.0 노트에 있는 명령).
- **얽힘**: P-05(마이그레이션이 같은 모듈을 임포트), P-06(`use_json_field` 인자도 같은 필드 정의에 들어감)과 같은 기착점에서 같이 푼다.
- **올릴지**: [ ]

## P-05. 기존 마이그레이션이 제거된 모듈을 임포트한다

- **구분**: 막음 (묶음 A)
- **상태**: 확인(참조), 마이그레이션 실패는 공식 노트에 근거한 추정이므로 실제로 돌려 보면 확정된다.
- **영향 기능**: 데이터(`migrate` 실패 시 사이트 기동 불가)
- **근거**: `base`, `blog`, `breads`, `locations`의 `migrations/*.py`가 `wagtail.core.blocks`와 `wagtail.core.fields`를 임포트한다. 해당 참조는 44줄이다(예: `base/migrations/0001_initial.py:8-9`). 5.0에서 모듈이 제거됐다.
- **완료 상태**: 마이그레이션 폴더에 `wagtail.core` 참조가 없고, 현재 DB의 복사본에서 `migrate`가 오류 없이 끝나며, `makemigrations --check`가 변경 없음으로 끝난다. `.travis.yml`이 이미 `makemigrations --check`를 CI에 포함하고 있다.
- **직접 해 볼 확인 방법**
  1. `grep -rn "wagtail\.core" bakerydemo/*/migrations --include=*.py | wc -l`. 현재 값(44줄 안팎)이 0이 되면 해소다.
  2. DB 복사본에서 `python manage.py migrate`와 `python manage.py makemigrations --check`를 돌린다(P-07 백업본 사용).
- **얽힘**: P-04, P-06과 같은 기착점에서 같이 푼다. 마이그레이션을 어떻게 다룰지(수정 또는 재생성)는 P-06의 데이터 보존 방식과 같이 결정해야 한다.
- **올릴지**: [ ]

## P-06. DB 저장 형식 변환 (StreamField, 문의 제출분, 리비전)

- **구분**: 막음 (묶음 A)
- **상태**: 노트는 확인, 현재 DB에 문의 제출분이 있는지는 「추측」
- **영향 기능**: 홈·일반·빵·블로그·매장·갤러리·문의 폼 본문(데이터), 문의 감사 화면
- **근거**
  - StreamField 정의: `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`(`bakerydemo/` 아래).
  - Wagtail 3.0이 StreamField에 `use_json_field=True`를 도입하고, 5.0이 TextField 기반 스트림의 변환을 필수로 한다. 6.0은 변환을 하지 않고 인자 자체를 불필요로 만든다. 그래서 3.x~5.x를 거쳐야 한다.
  - 3.0은 `AbstractFormSubmission.form_data`와 페이지 리비전도 JSONField로 바꾼다. SQLite에는 JSON1 확장이 필요하다(Python 3.12.10의 SQLite 3.49.1은 충족).
- **완료 상태**: 업그레이드 전후로 페이지 수, 이미지 수, 리비전 수, 문의 제출분 수가 같고, 화면에서 보이는 본문(홈, 빵, 블로그, 매장)이 같다.
- **직접 해 볼 확인 방법**
  1. 업그레이드 전 DB 복사본에서 개수를 적어 둔다. `python manage.py shell -c "from wagtail.core.models import Page; print(Page.objects.count())"`. 이 모듈 경로는 2.16 기준이고 업그레이드 후에는 `wagtail.models`다.
  2. 같은 방식으로 이미지, 문의 제출분, 리비전 수를 센다.
  3. 홈, 빵 목록·상세, 블로그 상세, 매장 상세 화면을 업그레이드 전후로 저장해 비교한다.
- **얽힘**: P-02(어느 기착점에서 JSON 변환을 할지), P-04(필드 정의가 같은 파일), P-05(마이그레이션 처리 방식), P-07(변환 전 백업)과 한 묶음이다.
- **올릴지**: [ ]

## P-07. DB 파일이 git 밖에 있고 백업이 없다

- **구분**: 막음 (묶음 A의 선행 조건)
- **상태**: 확인
- **영향 기능**: 데이터(페이지와 이미지가 그대로여야 한다는 요청 전체)
- **근거**: `bakerydemodb`는 `.gitignore`에 들어 있어 git에 없다(`settings/base.py:119`가 SQLite 파일을 가리킨다). 공식 문서도 업그레이드 전 DB 백업을 요구한다.
- **완료 상태**: 업그레이드 시작 전 시점의 `bakerydemodb` 복사본이 저장소 밖에 있고, 그 복사본으로 사이트가 기동돼 페이지와 이미지가 보인다. 이미지 파일(`MEDIA_ROOT`) 백업도 있다.
- **직접 해 볼 확인 방법**
  1. `git check-ignore -v bakerydemodb`로 git 밖에 있음을 확인한다.
  2. 파일을 복사한 뒤 복사본으로 서버를 띄워 홈과 매장 화면에 페이지·이미지가 나오는지 본다.
- **얽힘**: P-02, P-05, P-06이 모두 이 백업본으로 시험한다.
- **올릴지**: [ ]

## P-08. `wagtailfontawesome`가 새 버전에서 동작하지 않는다 (모든 화면)

- **구분**: 막음 (묶음 B)
- **상태**: 코드와 노트는 확인. 실제 기동·렌더링 실패는 실행해 본 것이 아니어서 「추측」
- **영향 기능**: 모든 화면(헤드 렌더링), 푸터·빵부스러기 아이콘(메뉴·화면 공통 레이아웃)
- **근거**
  - `requirements/base.txt:4`는 `wagtailfontawesome<1.2`로 묶여 있다. 최신 1.2.1도 `wagtail_hooks.py`가 `from wagtail.core import hooks`(5.0 노트: `wagtail.core` 제거)와 `pkg_resources`를 쓴다.
  - 템플릿 태그가 `format_html(mark_safe(...))`다. 인자 없는 `format_html` 호출은 Django 6.0에서 제거됐다(Django 6.0 노트).
  - 이 태그를 `templates/includes/head.html:30-31`이 호출하고, `templates/base.html:3-5`가 그 헤드를 모든 화면에 포함한다.
  - 푸터의 `fa fa-github` 등(`templates/includes/footer.html`)과 빵부스러기의 `fa-home`(`templates/tags/breadcrumbs.html`)이 이 패키지의 CSS에 의존한다.
- **완료 상태**: 새 조합에서 아무 화면이나 열어도 헤드 렌더링 오류가 없고, 푸터와 빵부스러기 아이콘이 지금과 같게 보인다. 패키지를 유지하든 대체하든 상관없다.
- **직접 해 볼 확인 방법**
  1. 새 조합을 구성한 뒤 `python manage.py check`가 통과하는지 본다.
  2. 홈과 하위 페이지를 열어 500 오류 없이 나오는지, 푸터의 아이콘 3개와 빵부스러기 홈 아이콘이 보이는지 본다.
- **얽힘**: P-02(Wagtail 5.0과 Django 6.0 두 기착점에서 각각 깨짐)에 시점이 묶인다.
- **올릴지**: [ ]

## P-09. `modeladmin`이 Wagtail에서 분리됐다

- **구분**: 막음 (묶음 B)
- **상태**: 확인
- **영향 기능**: 관리자(`/admin/`)의 콘텐츠 입력 메뉴
- **근거**: `settings/base.py:57`, `base/wagtail_hooks.py:1-2`. Wagtail 6.0에서 제거돼 외부 패키지 `wagtail-modeladmin`(2.5.0, Wagtail ≥7.0 요구)으로 갔다.
- **완료 상태**: 관리자에서 빵 재료·종류·국가·People·Footer Text를 지금처럼 만들고 고칠 수 있다(방법은 외부 패키지든 스니펫이든 상관없다). Footer Text를 고치면 푸터에 반영된다.
- **직접 해 볼 확인 방법**
  1. 업그레이드 후 `/admin/`에서 "Bread Categories"와 "Bakery Misc" 메뉴가 열리는지 본다.
  2. Footer Text를 바꿔 저장한 뒤 공개 화면의 푸터에 나오는지 본다.
- **얽힘**: P-02(Wagtail 6.0 기착점)에 시점이 묶인다.
- **올릴지**: [ ]

## P-10. `django-debug-toolbar`가 Django 6과 맞지 않고 무조건 로드된다

- **구분**: 막음 (묶음 B)
- **상태**: 확인
- **영향 기능**: 전부(URL 로딩)
- **근거**: `requirements/base.txt:5`의 `django-debug-toolbar>=3.2,<4`. 9.0.0은 `django>=5.2`를 요구한다. 설치 앱과 미들웨어(`settings/base.py:66,78`), URL(`urls.py:5,23`)에 조건 없이 들어 있다.
- **완료 상태**: 새 조합에서 `manage.py check`가 통과하고 URL 로딩이 성공한다. `DEBUG` 켜짐과 꺼짐 양쪽에서 홈이 열린다.
- **직접 해 볼 확인 방법**
  1. 새 조합에서 `python manage.py check`.
  2. `DJANGO_DEBUG=on`과 `off`(운영 설정 `settings/production.py:10`)로 각각 서버를 띄워 홈을 연다.
- **얽힘**: P-01(Django 요구 버전)과 같이 풀고, 시점은 P-02에 묶인다.
- **올릴지**: [ ]

## P-11. 검색: `Query` 임포트가 사라졌고 검색어 기록이 옮겨져야 한다

- **구분**: 막음 (묶음 C)
- **상태**: 임포트는 확인. 현재 DB에 기록이 있고 새 위치로 옮겨져야 하는지는 「추측」
- **영향 기능**: 검색(`/search/`), 검색어 조회수 기록(낮은 우선순위 항목)
- **근거**
  - `search/views.py:6,38`이 `wagtail.search.models.Query`를 쓴다. 6.0에서 `wagtail.contrib.search_promotions`로 이동했다(5.0에서 모델 이동, 5.2에서 경고). `search_promotions`는 이미 `settings/base.py:44`에 있다.
  - 5.0 노트에 `wagtailsearch.Query`의 기존 기록을 새 위치로 옮기는 명령이 있다. 이 저장소의 DB가 이미 옮겨졌는지는 확인되지 않았다.
- **완료 상태**: `/search/?q=` 검색이 에러 없이 되고(블로그·빵·매장이 나옴), 검색어 기록 저장이 에러 없이 실행된다. 기존 기록이 있었다면 업그레이드 후에도 남아 있다.
- **직접 해 볼 확인 방법**
  1. 업그레이드 전에 `python manage.py shell -c "from wagtail.search.models import Query; print(Query.objects.count())"`로 기록 수를 적는다.
  2. 업그레이드 후 `/search/?q=bread`가 결과를 내는지 본다. 기록 수는 새 위치(`wagtail.contrib.search_promotions.models`)에서 같은 방식으로 센다.
- **얽힘**: P-04(임포트 경로)와 같은 기착점이다. P-12와 같은 검색 기능이다.
- **올릴지**: [ ]

## P-12. 운영 검색 백엔드(Elasticsearch 5)가 제거됐다

- **구분**: 위험 (묶음 C, D)
- **상태**: 확인(노트). 운영이 실제로 이 백엔드를 켜는지는 환경변수에 달려 있어 확인하지 못했다.
- **영향 기능**: 검색(운영)
- **근거**
  - `settings/production.py:50-54`의 `elasticsearch5` 백엔드는 환경변수 `ELASTICSEARCH_ENDPOINT`가 있을 때만 켜진다. Wagtail 6.0에서 제거됐다(지원은 Elasticsearch 7·8·9, OpenSearch).
  - `requirements/production.txt:2`의 `elasticsearch==5.5.3`.
  - `settings/base.py:182`의 `INDEX`는 7.2에서 폐기됐다(Elasticsearch가 아니면 쓰지 않음).
- **완료 상태**: 운영이 지원 백엔드로 설정돼 있거나(그리고 `update_index`로 색인을 새로 만들었거나), DB 검색을 쓰기로 결정돼 있다. 어느 쪽이든 운영 `/search/` 결과가 지금과 같다.
- **직접 해 볼 확인 방법**
  1. 운영 환경변수에서 `ELASTICSEARCH_ENDPOINT`가 설정돼 있는지 확인한다. 없으면 이 문제는 해당 없음이다.
  2. 있다면 그 서버의 버전을 확인하고, 업그레이드 후 같은 검색어로 결과를 전후 비교한다.
- **얽힘**: P-11(검색), P-13(운영 구성)과 같다.
- **올릴지**: [ ]

## P-13. 운영 라이브러리와 저장소 설정이 새 Django와 안 맞는다

- **구분**: 위험 (묶음 D)
- **상태**: 설정 제거는 확인, 라이브러리 호환은 「추측」(설치본에 없어 실행해 보지 못함)
- **영향 기능**: 운영의 정적 파일, 이미지 표시(데이터: 이미지), 운영 DB·캐시
- **근거**
  - `settings/production.py:92,101,110`의 `STATICFILES_STORAGE`와 `DEFAULT_FILE_STORAGE`는 Django 5.1에서 제거돼 `STORAGES`로 바꿔야 한다. 그대로면 설정이 무시된다. 그러면 정적 파일 해시 저장소와 S3·GCS 이미지 저장 설정이 적용되지 않는다.
  - `requirements/production.txt:4,6,7,10`의 dj-database-url 0.4.1, django-redis 5.2.0(최신 7.0.0은 Django ≥5.2), whitenoise <5.1, django-storages <1.9는 Django 6 이전 세대다.
  - `requirements/production.txt:2,8,9,12,13`의 elasticsearch 5.5.3, boto3 1.9.189, botocore <1.13, google-cloud-storage 1.20.0, aws-requests-auth 0.4.0은 Python 3.12에서 설치되고 동작하는지 알 수 없다.
- **완료 상태**: 운영 구성에서 정적 파일과 업로드 이미지가 지금과 같은 위치·URL로 나온다. 운영 DB와 캐시 연결이 되고 `collectstatic`이 성공한다.
- **직접 해 볼 확인 방법**
  1. 운영 환경변수에서 `AWS_STORAGE_BUCKET_NAME`이나 `GS_BUCKET_NAME`이 설정돼 있는지 본다. 이미지가 `/media/`에서 나오는지, 버킷 URL에서 나오는지도 화면 소스에서 확인한다.
  2. 새 조합으로 스테이징에서 `collectstatic`을 돌리고, 이미지가 있는 페이지(빵 상세 등)를 연다.
  3. Python 3.12 가상환경에서 `python -m pip install --dry-run -r requirements/production.txt`로 설치 가능 여부를 본다.
- **얽힘**: P-03(운영 런타임), P-12(운영 검색)와 같은 배포 구성이다.
- **올릴지**: [ ]

## P-14. 사이트맵이 모든 로케일을 포함하게 바뀐다

- **구분**: 위험
- **상태**: 확인(노트). 현재 DB에 로케일이 몇 개 있는지는 확인하지 못했다.
- **영향 기능**: `/sitemap.xml`(체크리스트 A장의 외부 연동)
- **근거**: `settings/base.py:189`의 `WAGTAIL_I18N_ENABLED=True`. Wagtail 8.1은 이 설정일 때 사이트맵에 모든 로케일의 페이지 트리를 넣는다(8.1 노트). `urls.py:20`이 `/sitemap.xml`을 노출한다.
- **완료 상태**: 업그레이드 전후 `/sitemap.xml`의 항목이 같거나, 늘어난 항목이 의도된 것임이 확인돼 있다.
- **직접 해 볼 확인 방법**
  1. 업그레이드 전에 `curl -s http://127.0.0.1:8040/sitemap.xml`을 저장하고 `<loc>` 개수를 센다.
  2. 같은 방식으로 업그레이드 후와 비교한다. 로케일 수는 관리자의 설정 메뉴나 `shell`에서 확인한다.
- **얽힘**: 없음.
- **올릴지**: [ ]

## P-15. 외부 연동 API(`/api/v2/pages/`)의 응답이 같은지 알 수 없다

- **구분**: 위험
- **상태**: 노트는 확인, 응답 동일성은 「추측」
- **영향 기능**: `/api/v2/pages/`, `/images/`, `/documents/`(요청의 "항목 이름과 값이 그대로")
- **근거**: `api.py:1-15`가 pages·images·documents를 등록만 하고 `api_fields`를 정하지 않아 기본 응답을 쓴다. 노트에서 v2 API는 8.1까지 변경 없이 유지되고 8.2부터 폐기 경고가 나온다. 하지만 응답 값은 Site 호스트와 의존성(DRF 3.18)에 따라 달라질 수 있다.
- **완료 상태**: 같은 요청에 대한 응답이 업그레이드 전후로 키 이름과 값이 같다. 다른 것이 있으면 승인된 차이 목록에 있다.
- **직접 해 볼 확인 방법**
  1. 업그레이드 전에 `curl -s "http://127.0.0.1:8040/api/v2/pages/?limit=100"`, `/api/v2/images/`, `/api/v2/documents/`를 파일로 저장한다.
  2. 업그레이드 후 같은 요청을 저장해 `diff`한다. `detail_url`의 호스트 부분이 달라지는지 특히 본다.
- **얽힘**: 없음. 다만 업그레이드 전의 응답 저장이 선행돼야 한다.
- **올릴지**: [ ]

---

## 올리지 않은 줄

`gap.md`의 줄 중 문제로 올리지 않은 것과 이유다. 올릴 필요가 생기면 알려 주면 위 형식으로 추가한다.

| `gap.md`의 줄 | 이유 |
|---|---|
| 초기 데이터 불러오기 (fixture에 locale 없음) | 기존 DB에는 영향이 없고 체크리스트 기능도 아니다. 새 환경에 시드할 때만 해당한다. |
| `BASE_URL` 설정 (`settings/dev.py:8`, `settings/production.py:34`) | 관리자 알림 메일의 링크에만 쓰이며 사용자 화면·API가 아니다. |
| `USE_L10N` (`settings/base.py:152`) | Django 5.0부터 설정이 무시될 뿐 동작 영향이 없다. |
| 메일 설정 (`EMAIL_BACKEND`) | Django 6.1의 `MAILERS`는 기본으로 켜져 있지 않다고 문서에 쓰여 있다. 지금은 콘솔 출력이다. |
| 블로그 태그 경로 (`RoutablePageMixin`) | 공식 노트에 제거 언급이 없다(「추측」). `keep.md`의 태그 항목 확인으로 충분하다. |
| 관리자 아이콘 (`fa-*`) | 6.0에서 아이콘 폰트가 제거됐지만 관리자 화면 표시 문제이고 사용자 화면이 아니다. |
| 이미지·페이지 URL 템플릿 태그 | 제거 언급이 노트에 없다(「추측」). `keep.md` 화면 확인으로 충분하다. |
| 본문 블록 클래스 | 7.4가 `w-` 접두 클래스를 추가하되 기존 클래스도 유지한다. |
| 문의 폼 템플릿 (`page.intro`) | 모델에 없는 필드라 지금도 출력되지 않으며 업그레이드로 달라지지 않는다. |
| ☰ 메뉴·하위 메뉴 | jQuery와 부트스트랩이 저장소의 `static/js` 자체 파일이라 업그레이드가 건드리지 않는다. |
| 이미지 형식 (AVIF·WebP) | 이 저장소 이미지는 jpg·png뿐이다. |

## `gap.md` 줄과 문제의 대응

빠진 줄이 없는지 확인하는 표다.

| 구분 | `gap.md`의 줄 | 이 문서에서 |
|---|---|---|
| 패키지 | Django 상한, Wagtail 상한과 하위 의존성 | P-01 |
| 패키지 | 업그레이드 경로 | P-02 |
| 패키지 | `wagtailfontawesome` | P-08 |
| 패키지 | modeladmin | P-09 |
| 패키지 | django-debug-toolbar | P-10 |
| 패키지 | 운영 전용 라이브러리 | P-13 |
| 패키지 | 운영 검색 백엔드 | P-12 |
| 패키지 | 런타임 | P-03 |
| 코드 | `wagtail.core.*` 임포트, 앱 등록, 편집 패널 | P-04 |
| 코드 | `Query` 임포트 | P-11 |
| 코드 | StreamField 정의 | P-06 |
| 코드 | 저장소 설정 | P-13 |
| 코드 | 사이트맵 | P-14 |
| 코드 | 외부 연동 API | P-15 |
| 코드 | `BASE_URL`, `USE_L10N`, 메일 설정, 블로그 태그 경로, 관리자 아이콘 | 올리지 않은 줄 |
| 템플릿 | 헤드의 폰트어썸 태그 | P-08 |
| 템플릿 | 이미지·페이지 URL 태그, 본문 블록 클래스, 문의 폼 | 올리지 않은 줄 |
| 프런트 | 아이콘 CSS | P-08 |
| 프런트 | ☰ 메뉴, 이미지 형식 | 올리지 않은 줄 |
| 데이터 | StreamField 저장 형식, 문의 제출분·리비전 | P-06 |
| 데이터 | 기존 마이그레이션 | P-05 |
| 데이터 | 검색어 기록 | P-11 |
| 데이터 | DB 파일 백업 | P-07 |
| 데이터 | 초기 데이터 불러오기 | 올리지 않은 줄 |
