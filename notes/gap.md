# Wagtail 8.1 · Django 6 · Python 3.12 업그레이드: 막는 것과 깨질 위험

파일은 고치지도 설치하지도 않았다. 읽은 것은 두 가지다.
- Wagtail 「Upgrading Wagtail」의 지원 표와 릴리스 노트(3.0부터 8.1까지), Django 릴리스 노트(5.0부터 6.1까지)
- PyPI 메타데이터

`wagtailfontawesome` 최신 휠은 내용을 읽으려고 임시 폴더에만 내려받았고 설치하지 않았다. 실제로 올려서 실행해 본 것은 없으므로, 공식 노트와 코드로 확인한 줄은 **확인**, 그 외는 **「추측」**으로 적었다.

## 기준 사실
- `py -3.12 ..\setup\kituv.py pip list -p .venv`로 본 설치 판은 Django 4.0.10, Wagtail 2.16.3, wagtailfontawesome 1.1.4, django-debug-toolbar 3.8.1, django-modelcluster 5.3, django-treebeard 4.7.1, django-taggit 2.1.0, djangorestframework 3.15.1이다.
- `.venv`는 Python 3.10이다(`.venv/pyvenv.cfg`).
- 운영 전용 패키지(psycopg2, whitenoise, boto3 등)는 설치돼 있지 않아 로컬에서 시험할 수 없다.
- 지원 표에서 Wagtail 8.1은 Django 5.2·6.0·6.1, Python 3.11~3.15다.
- Django 6.0과 6.1은 Python 3.12 이상을 요구한다.
- Python 3.12를 처음 지원하는 Wagtail은 5.2이고, Django 6.0을 처음 지원하는 Wagtail은 7.2다.

경로는 저장소 루트 기준이고, 앱 파일은 `bakerydemo/` 아래다.

## 표

| 구분 | 항목 | 막음/위험 | 근거 | 영향받는 내 체크리스트 기능 | 상태 |
|---|---|---|---|---|---|
| 패키지 | Django 상한 | **막음** | `requirements/base.txt:1`의 `Django>=4.0,<4.1`. Wagtail 8.1.1은 `Django>=5.2`(PyPI `requires_dist`). | 전부 | 확인 |
| 패키지 | Wagtail 상한과 하위 의존성 | **막음** | `base.txt:3`의 `wagtail<2.17`. 8.1.1 요구치와 설치본이 안 맞는다: modelcluster ≥6.5(설치 5.3), treebeard ≥4.8(4.7.1), DRF ≥3.18(3.15.1), bs4 ≥4.13.3(4.9.3), Willow ≥1.11(1.4.1), django-filter ≥23.3(21.1), taggit ≥5,<7(2.1.0). 새 의존성도 생긴다: django-ninja, pydantic, laces, django-tasks, modelsearch. | 전부 | 확인 |
| 패키지 | 업그레이드 경로 | **막음** | 공식 문서는 한 번에 한 feature release씩 올리라고 한다. 2.16은 Python ≤3.10인데 8.1은 3.10을 버렸다(8.1 노트 "Removed support for Python 3.10"). 한 번에 점프하면 마이그레이션이 실패하기 쉽다. | 데이터 | 확인 |
| 패키지 | `wagtailfontawesome` | **막음** | `base.txt:4`가 `<1.2`로 묶여 있고, 최신 1.2.1도 `wagtail_hooks.py`가 `from wagtail.core import hooks`(5.0 노트: `wagtail.core` 제거)와 `pkg_resources`를 쓴다. 템플릿 태그는 `format_html(mark_safe(...))`인데, 인자 없는 `format_html` 호출은 Django 6.0에서 제거됐다(Django 6.0 노트). | 모든 화면(헤드와 푸터·빵부스러기 아이콘) | 코드와 노트는 확인, 기동 실패는 실제로 돌려 보지 않아 「추측」 |
| 패키지 | modeladmin | **막음** | `settings/base.py:57`, `base/wagtail_hooks.py:1-2`. Wagtail 6.0에서 제거돼 외부 패키지 `wagtail-modeladmin`(2.5.0, Wagtail ≥7.0 요구)으로 갔다. | 관리자 메뉴(Bread Categories, Bakery Misc) | 확인 |
| 패키지 | django-debug-toolbar | **막음** | `base.txt:5`의 `<4`. 9.0.0은 `django>=5.2` 요구. 설치·미들웨어·URL에 무조건 들어 있다(`settings/base.py:66,78`, `urls.py:5,23`). | 전부(URL 로딩) | 확인 |
| 패키지 | 운영 전용 라이브러리 | 위험 | `production.txt:4,6,7,10`의 dj-database-url 0.4.1, django-redis 5.2.0(최신 7.0.0은 Django ≥5.2), whitenoise <5.1, django-storages <1.9. 모두 Django 6 이전 세대다. 또 `production.txt:2,8,9,12,13`의 elasticsearch 5.5.3, boto3 1.9.189, botocore <1.13, google-cloud-storage 1.20.0, aws-requests-auth 0.4.0은 3.12에서 설치되고 동작하는지 알 수 없다. | 운영 DB·캐시·이미지 저장·검색 | 「추측」 |
| 패키지 | 운영 검색 백엔드 | 위험 | `settings/production.py:50-54`의 `elasticsearch5`는 6.0에서 제거됐다(Elasticsearch 7·8·9, OpenSearch만 지원). 환경변수 `ELASTICSEARCH_ENDPOINT`가 있을 때만 켜진다. `settings/base.py:182`의 `INDEX`는 7.2에서 폐기(Elasticsearch가 아니면 쓰지 않음). | 검색(운영) | 확인 |
| 패키지 | 런타임 | **막음** | `runtime.txt:1`(3.10.2), `Dockerfile:1,33`(3.9). `docker-compose.yml`의 `postgres:14.1`은 Django 6.1이 지원 중단(6.1 노트: PostgreSQL 14 dropped). 6.0은 허용. Python 3.12.10에 SQLite 3.49.1이 들어 있어 Django 6.1의 최소 3.37은 충족한다. | 배포 전체 | 확인 |
| 코드 | `wagtail.core.*` 임포트 | **막음** | `base/models.py:16-17`, `base/blocks.py:3`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `search/views.py:5`, `urls.py:9`, `navigation_tags.py:3`, `load_initial_data.py:8`. 5.0에서 `wagtail.core` 모듈이 제거됐다(3.0 노트의 `wagtail updatemodulepaths` 참고). | 전부 | 확인 |
| 코드 | 앱 등록 | **막음** | `settings/base.py:60`의 `'wagtail.core'`. 모듈이 `wagtail`로 옮겨졌다. | 전부 | 확인 |
| 코드 | 편집 패널 | **막음** | `edit_handlers` 임포트(`base/models.py:8,19`, `blog/models.py:13,16,18`, `breads/models.py:7,14`, `locations/models.py:10,13`)와 `StreamFieldPanel`·`ImageChooserPanel`·`SnippetChooserPanel`·`PageChooserPanel` 사용처. 5.0에서 모듈과 클래스가 제거돼 `wagtail.admin.panels`의 `FieldPanel`로 통합됐다. `PageChooserPanel`은 `page_type` 인자가 없어(`base/models.py:257,269-277`) 단순 교체가 가능하다. | 관리자(콘텐츠 입력) | 확인 |
| 코드 | `Query` 임포트 | **막음** | `search/views.py:6,38`의 `wagtail.search.models.Query`. 6.0에서 `wagtail.contrib.search_promotions`로 이동했다(5.0에서 모델 이동, 5.2에서 경고). `search_promotions`는 이미 `settings/base.py:44`에 있다. | 검색 | 확인 |
| 코드 | StreamField 정의 | **막음** | `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`. 5.0은 `use_json_field=True`를 필수로 하고, 6.0에서는 인자가 불필요(효과 없음)해진다. | 홈·빵·블로그·매장·문의·갤러리 본문 | 확인 |
| 코드 | `BASE_URL` 설정 | 위험 | `settings/dev.py:8`, `settings/production.py:34`. 5.0부터 `BASE_URL`을 인식하지 않아 `WAGTAILADMIN_BASE_URL`로 바꿔야 한다. | 관리자 알림 메일 링크(사용자 화면은 아님) | 확인 |
| 코드 | 저장소 설정 | 위험 | `settings/production.py:92,101,110`의 `STATICFILES_STORAGE`·`DEFAULT_FILE_STORAGE`는 Django 5.1에서 제거돼 `STORAGES`로 바꿔야 한다. 그대로면 설정이 무시된다. | 운영의 정적 파일 해시, S3·GCS 이미지 | 확인 |
| 코드 | `USE_L10N` | 낮음 | `settings/base.py:152`. Django 5.0에서 설정이 제거돼 무시된다. | 없음 | 확인 |
| 코드 | 메일 설정 | 낮음 | `settings/dev.py:5`, `settings/production.py:31`의 `EMAIL_BACKEND`. Django 6.1의 `MAILERS`가 장차 대체하지만 "기본으로 켜져 있지 않다"고 문서에 쓰여 있다. | 문의(메일은 콘솔 출력) | 확인 |
| 코드 | 사이트맵 | 위험 | `settings/base.py:189`의 `WAGTAIL_I18N_ENABLED=True`. 8.1은 사이트맵에 모든 로케일의 페이지를 넣는다. `urls.py:20`의 `/sitemap.xml` 항목이 늘 수 있다. | 사이트맵(API 목록 밖의 외부 연동) | 확인 |
| 코드 | 외부 연동 API | 위험 | `api.py:1-15`. 노트에서 v2 API는 8.1까지 변경 없이 유지되고, 8.2부터 폐기 경고가 나온다. 응답 값은 Site 호스트와 의존성(DRF 3.18)에 따라 달라질 수 있다. | API(`/api/v2/pages/`) | 노트는 확인, 응답 동일성은 「추측」 |
| 코드 | 블로그 태그 경로 | 낮음 | `blog/models.py:12,181-198`. 4.0에서 `path`·`re_path` 데코레이터가 생겼고 `route`는 `re_path`로 유도된다. 제거 언급은 노트에 없다. | 블로그 태그 | 「추측」 |
| 코드 | 관리자 아이콘 | 낮음 | `base/wagtail_hooks.py:43,51,64`, `base/blocks.py:59,66`의 `fa-*`. 6.0에서 아이콘 폰트 지원이 제거됐다. | 관리자 화면(사용자 화면은 아님) | 노트는 확인, 표시 결과는 「추측」 |
| 템플릿 | 헤드의 폰트어썸 태그 | **막음** | `templates/includes/head.html:30-31`, `templates/base.html:3-5`. 위 `wagtailfontawesome` 태그가 Django 6.0에서 깨지면 모든 페이지의 head 렌더링이 실패한다. | 모든 화면 | 확인(코드와 노트), 실제 오류는 「추측」 |
| 템플릿 | 이미지·페이지 URL 태그 | 낮음 | `{% image … as image %}`, `{% pageurl %}`, `image.alt`, `self` 컨텍스트 변수를 전 템플릿이 쓴다. 제거 언급은 노트에 없다. | 홈·목록·상세 | 「추측」 |
| 템플릿 | 본문 블록 클래스 | 낮음 | `templates/blocks/*.html`. 7.4는 `include_block` 렌더링에 `w-` 접두 클래스를 추가하되 기존 `block-…` 클래스도 유지한다. | 본문 모양 | 확인 |
| 템플릿 | 문의 폼 | 낮음 | `templates/base/form_page.html:10`의 `page.intro`는 모델에 없는 필드라 지금도 출력되지 않는다. 8.0은 `submissions_list_view_class` 사용을 막지만 이 저장소는 안 쓴다. | 문의 | 확인 |
| 프런트 | ☰ 메뉴와 하위 메뉴 | 낮음 | `templates/base.html:42-43`의 jQuery 1.12.4와 `bootstrap.min.js`는 `static/js`에 있는 저장소 자체 파일이다. Wagtail·Django 업그레이드가 건드리지 않는다. | 메뉴 | 확인(코드) |
| 프런트 | 아이콘 CSS | 위험 | `templates/includes/footer.html`의 `fa fa-github` 등과 `templates/tags/breadcrumbs.html`의 `fa-home`은 `wagtailfontawesome`이 주는 CSS에 의존한다. 패키지를 뺄 경우 대체 CSS가 필요하다. | 푸터·빵부스러기 | 「추측」 |
| 프런트 | 이미지 형식 | 낮음 | 8.0은 AVIF·WebP를 PNG로 바꾸지 않는다. 이 저장소 이미지는 jpg·jpeg·JPG·png뿐이다(`base/fixtures/media/original_images`). | 이미지 | 확인 |
| 데이터 | StreamField 저장 형식 | **막음** | 3.0에서 JSON 형식이 도입되고, 5.0이 TextField 기반 스트림을 마이그레이션하게 한다. 6.0은 이 변환을 하지 않는다. 그래서 3.x~5.x를 거쳐야 한다. | 모든 본문 데이터 | 확인 |
| 데이터 | 기존 마이그레이션 | **막음** | `base`, `blog`, `breads`, `locations`의 `migrations/*.py`가 `wagtail.core.blocks`와 `wagtail.core.fields`를 임포트한다(해당 참조 44줄, 예 `base/migrations/0001_initial.py:8-9`). 5.0에서 모듈이 제거됐다. | 데이터(마이그레이션 실패) | 확인 |
| 데이터 | 검색어 기록 | 위험 | 5.0 노트에 `wagtailsearch.Query` 기존 기록을 새 위치로 옮기는 명령이 있다. 이 저장소에는 `search_promotions` 마이그레이션이 이미 적용돼 있는지 확인되지 않았다. | 검색 기록 | 노트는 확인, 현재 DB 상태는 「추측」 |
| 데이터 | 문의 제출분·리비전 | 위험 | 3.0이 `AbstractFormSubmission.form_data`와 페이지 리비전을 JSONField로 바꾼다. 3.0은 SQLite에 JSON1 확장도 요구한다(3.12.10의 SQLite 3.49.1은 충족). 현재 `bakerydemodb`에 제출분이 있는지는 확인하지 못했다. | 문의, 데이터 | 노트는 확인, 데이터 존재는 「추측」 |
| 데이터 | 초기 데이터 불러오기 | 위험 | `base/fixtures/bakerydemo.json`에는 `locale` 항목이 없다(검색 결과 0건). 7.3은 로케일이 빠진 fixture를 더 이상 기본 로케일로 채워 주지 않는다. `load_initial_data`와 `app.json`의 `postdeploy`가 영향을 받는다. 기존 DB에는 영향이 없다. | 데이터 초기화·배포 | 확인(grep과 노트) |
| 데이터 | DB 파일 백업 | **막음** | `bakerydemodb`는 git에 없다(`.gitignore`). 문서도 업그레이드 전 DB 백업을 요구한다. | 데이터 | 확인 |

## 이 결과로 정할 것
- **경로.** 문서 권고(한 번에 한 feature release)와 지원 표를 합치면 중간 기착점은 이렇다. 3.0(모듈 이동·패널 통합·JSON 도입), 4.2, 5.2 LTS(Python 3.12), 6.x와 7.0 LTS(modeladmin 분리·`Query` 이동), 7.2(Django 6.0), 8.1이다. 기착점별로 `migrate`와 체크리스트를 확인하는 방식이다.
- **PostgreSQL.** Django 6.1을 쓰려면 Postgres 15 이상이 필요하다. 6.0이면 현재 14.1로 계속 쓸 수 있다.
- **`wagtailfontawesome`.** 가장 큰 불확실성이다. 코드로는 두 곳에서 막힌다(Wagtail 5.0에서 `wagtail.core` 임포트가 실패하고, Django 6.0에서 `format_html` 호출이 실패). 교체하거나 CSS를 자체 포함할지 먼저 정해야 한다.
- **공식 문서 출처.** https://docs.wagtail.org/en/stable/releases/upgrading.html 과 같은 사이트의 `releases/3.0`~`8.1`, https://docs.djangoproject.com/en/dev/releases/5.0/ ~ `6.1/`이다.
