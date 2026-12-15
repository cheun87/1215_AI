# 업그레이드 시 유지해야 할 기능 체크리스트

대상: Wagtail 2.16 / Django 4.0 / Python 3.10 → Wagtail 8.1 / Django 6 / Python 3.12
범위: 사용자 화면과 외부 연동 API. 근거는 `urls.py`, `api.py`, `search/views.py`, 각 앱의 `models.py`, `templates/`이며 코드만 읽고 작성했다(서버 실행 확인 없음).

## A. 외부 연동 API (`/api/v2/`)
- [ ] `/api/v2/pages/`는 목록, 상세, 필터, 검색, 정렬을 지원하고, 응답의 JSON 구조가 지금과 같다.
- [ ] `/api/v2/images/`는 목록과 상세를 지원하고, 이미지 URL과 크기 정보가 같다.
- [ ] `/api/v2/documents/`는 목록과 상세를 지원하고, 다운로드 URL이 같다.
- [ ] 외부 소비자가 쓰는 필드명, 페이지네이션(`limit`/`offset`), `?type=` 필터를 바꾸지 않는다. Wagtail 메이저 버전이 바뀌면 기본 필드가 달라질 수 있어, 업그레이드 전에 현재 응답을 저장해 두고 비교한다.
- [ ] 라우터 네임스페이스 `wagtailapi`와 URL `api/v2/`를 유지한다.
- [ ] `/documents/` 문서 다운로드 URL이 계속 동작한다.
- [ ] `/sitemap.xml`이 라이브 페이지만 나열하고, 형식과 URL이 같다.
- [ ] `/admin/`(Wagtail 관리자)과 `/django-admin/`이 로그인되고 편집된다. 콘텐츠 입력 경로이므로 포함한다.

## B. 사용자 화면
각 화면의 URL 구조는 Wagtail 페이지 트리가 정하므로, 업그레이드 후에도 기존 URL이 그대로 열려야 한다.

### 공통 레이아웃
- [ ] 상단 메뉴(`top_menu`)에서 `show_in_menus` 페이지가 노출되고 하위 메뉴가 펼쳐진다.
- [ ] 현재 페이지가 활성 표시되고, 브레드크럼이 나온다.
- [ ] 푸터 문구(`FooterText`)와 검색창이 나온다.
- [ ] 404와 500 템플릿이 나온다.
- [ ] 정적 파일(`/static/`)과 업로드 이미지(`/media/`)가 나온다. 이미지 렌디션이 생성된다.

### 홈
- [ ] 히어로 문구와 CTA, 프로모션 영역, 본문 StreamField, 추천 섹션 3개가 나온다.

### 일반 페이지
- [ ] 본문 블록 5종이 같은 모양으로 렌더링된다: 제목, 문단, 이미지, 인용, 임베드.
- [ ] 소개 이미지가 나온다.

### 빵 (Breads)
- [ ] 목록은 최신 발행순이고 12개씩 페이지네이션된다. 범위를 벗어난 `?page=`는 마지막 페이지로, 숫자가 아닌 값은 1페이지로 처리된다.
- [ ] 상세 페이지에 원산지(Country), 재료(BreadIngredient), 종류(BreadType), 이미지, 본문이 나온다.
- [ ] 부모·자식 페이지 타입 제약이 유지된다. 빵은 빵 목록 아래에만 만들 수 있다.

### 블로그
- [ ] 목록과 상세가 나온다. 상세에는 저자(People 관계), 태그, 발행일이 보인다.
- [ ] `/…/tags/` 태그 전체 보기와 `/…/tags/<slug>/` 태그별 목록이 동작한다.
- [ ] 없는 태그를 열면 "There are no blog posts tagged with …" 메시지가 나온다. 이 경로는 `RoutablePageMixin`을 쓰므로 Wagtail 8.1에서 임포트 경로와 동작을 확인한다.
- [ ] 블로그 목록에 태그가 중복 없이 정렬되어 나온다(`get_child_tags`).
- [ ] 블로그 페이지의 미리보기가 동작한다(`serve_preview`).

### 매장 (Locations)
- [ ] 목록에 매장별 "Map" 링크(`google.com/maps/?q=위도,경도`)가 걸린다.
- [ ] 상세에 영업시간이 나오고, 현재 영업 중 여부(`is_open`)가 맞게 계산된다.
- [ ] 상세 페이지에 Google 지도와 마커가 뜬다. 위도·경도는 `lat_long`을 쉼표로 쪼개서 쓰고, 지도 키는 `GOOGLE_MAP_API_KEY`에서 가져온다.
- [ ] `lat_long`의 형식 검증이 유지된다.

### 갤러리
- [ ] 컬렉션별 이미지 갤러리가 나온다(`gallery` 템플릿 태그가 `Image`를 컬렉션으로 조회).

### 문의 폼 (FormPage)
- [ ] 폼을 표시하고 제출하면 감사(landing) 페이지로 이동한다.
- [ ] 제출 내용이 관리자 폼 제출 목록에 저장된다.
- [ ] 서버 콘솔에 메일 내용이 `to_address`와 `subject` 설정대로 찍힌다. 현재 `EMAIL_BACKEND`가 콘솔 출력이라 실제 발송은 없다(`settings/dev.py:5`, `settings/production.py:31`). 운영에서 실제 발송이 필요한지는 별도로 정한다.

### 검색 (`/search/?q=`)
- [ ] 라이브 페이지만 검색되고, 블로그, 빵, 매장이 결과에 포함된다.
- [ ] 결과가 10개씩 페이지네이션된다.
- [ ] 검색어가 없으면 결과가 비어 있다.
- [ ] (낮은 우선순위) 검색 시 `Query.add_hit`(`search/views.py:38-41`)이 에러 없이 실행된다. 조회수는 사용자·외부 시스템이 쓰지 않는 통계라 값 비교는 생략해도 된다.

## C. 업그레이드 위험 지점
구버전 API를 쓰는 부분이라, 기능 확인 전에 먼저 코드 수정이 필요하다.
- `wagtail.core.*` 임포트는 최신 Wagtail에서 `wagtail.*`로 바뀌었다. `urls.py`, `search/views.py` 등이 해당한다.
- `StreamFieldPanel`은 `FieldPanel`로 통합됐다. `HomePage` 등에서 쓴다.
- `StreamField`의 `blank`와 `use_json_field` 처리는 마이그레이션에 영향이 있다.
- `wagtail.contrib.routable_page`, `wagtail.contrib.forms`, `wagtail.contrib.sitemaps`는 임포트 경로를 재확인해야 한다.
- Django 6에서는 `USE_L10N` 설정이 제거됐다. `django-dotenv`, `dj-database-url 0.4.1`, `django-debug-toolbar` 등 오래된 의존성의 호환 여부도 확인한다. `urls.py`의 `__debug__/` 라우트는 `DEBUG` 여부와 상관없이 항상 등록돼 있어, 운영에서는 조건부로 바꾸는 편이 안전하다.
- Python 3.12에서는 `pkg_resources`(wagtailfontawesome가 사용)와 `uwsgi`, `psycopg2`, `boto3 1.9` 같은 구버전 의존성의 빌드를 확인해야 한다.

## D. 회귀 검증 방법
1. 업그레이드 전에 현재 사이트의 화면 스냅샷과 `/api/v2/pages|images|documents/` 응답 JSON을 저장한다.
2. 같은 URL 목록을 업그레이드 후에 다시 받아 diff를 본다.
3. 위 체크리스트 항목 중 폼 제출, 검색, 태그 라우트, 지도는 자동 테스트로 만들어 둔다. 현재 저장소에 이 시나리오를 다루는 테스트는 확인하지 못했다.

## E. 확인하지 못한 부분
- 빵, 홈, 일반 페이지의 세부 필드는 모델 정의만 보고 정리했고, 실제 화면에서 확인하지는 않았다.
- 현재 사이트에 외부 소비자가 실제로 쓰는 API 필드가 무엇인지는 코드로 알 수 없다. 소비자 쪽에 확인이 필요하다.
- 문의 폼의 이메일은 dev와 production 모두 콘솔 출력 백엔드다(확인됨). 운영 배포 환경이 따로 `EMAIL_*`를 덮어쓰는지는 이 저장소만으로는 알 수 없다.

## F. 요청(`notes/request.md`) 대조로 추가한 항목
경로는 `bakerydemo/` 앱 폴더 기준.
- [ ] **좁은 화면의 ☰ 단추로 메뉴가 열린다.** `templates/includes/header.html:8-13`에 `navbar-toggle` 단추, `:23`에 `navbar-collapse` 메뉴가 있다. 동작은 `templates/base.html:42-43`의 jQuery 1.12.4와 `bootstrap.min.js`에 달려 있어, 이 둘이 바뀌면 메뉴가 안 열린다.
- [ ] **블로그 글 목록 순서가 그대로다.** 목록은 `-date_published` 순이다(`blog/models.py:172-174`). 같은 날짜인 글의 순서는 정해져 있지 않다.
- [ ] **태그 화면의 글은 정렬 조건이 없다**(`blog/models.py:207-210`). 목록 화면과 순서가 다를 수 있고, 이것도 현재 동작이다.
- [ ] **빵 목록 카드에도 원산지와 종류가 보인다**(`templates/breads/breads_index_page.html:27-32`). 상세 화면은 `templates/breads/bread_page.html:32-43`.
- [ ] **매장 영업 상태 문구**: 상세 위쪽에 "This location is currently open" 또는 "Sorry, this location is currently closed"가 나온다(`templates/locations/location_page.html:22-26`).
  - `is_open`은 서버의 지금 시각 기준이다(`locations/models.py:186`, `datetime.now()`).
  - `closed` 체크 값은 보지 않고 시간 범위만 본다(`:190-194`).
  - 영업시간 줄은 요일 코드, "Closed" 또는 시작-끝 시각 순이다(`location_page.html:44-58`).
- [ ] **문의 감사 화면은 `thank_you_text` 내용을 보여 준다**(`templates/base/form_page_landing.html:10`).
- [ ] **DB의 페이지와 이미지가 그대로다.**
  - 기존 DB `bakerydemodb`(`settings/base.py:119`)에 마이그레이션 `base/migrations/0001~0006`이 오류 없이 적용된다.
  - 이미지 파일(`MEDIA_ROOT`, `settings/base.py:172`)과 렌디션이 그대로다.
  - 페이지 수, 페이지 트리, 슬러그가 그대로다.
  - 조각 데이터(`People`, `FooterText`, `base/models.py:26,85`)와 태그가 그대로다.
  - 저장된 문의 제출분과 `redirects`가 그대로다.

## G. 코드 대조로 추가한 항목
- [ ] **헤더 검색창은 `/search`(끝 슬래시 없음)로 보낸다**(`templates/includes/header.html:15`). 실제 URL은 `search/`(`urls.py:17`)라서 슬래시를 붙여 주는 `CommonMiddleware`(`settings/base.py:80`)에 의존한다. 돋보기 아이콘은 `<a href="#">`다(`header.html:17`).
- [ ] **검색 결과 화면의 문구**(`templates/search/search_results.html`)
  - 종류 라벨은 "Blog post:", "Location:", 그 외는 "Bread"다(`:20-26`).
  - 결과 아래에 검색 설명이 나온다(`:29`).
  - 결과가 없으면 "No results found"(`:34`), 검색어가 없으면 "You didn't search for anything!"(`:36`)가 나온다.
  - 범위를 벗어난 페이지 번호는 마지막 페이지로 처리된다(`search/views.py:46-52`).
- [ ] **빵 목록 페이지 이동 링크**(`templates/includes/pagination.html`): 이전/다음/번호 링크가 있다. 번호 링크는 `?page=&page=2` 꼴이다(`:19`, 정의되지 않은 `query_string` 때문). 뒤의 값이 이겨 동작은 하지만 같은 URL이 나와야 하는지 정해야 한다. 이동 줄은 빵이 2개 이상일 때만 나온다(`breads_index_page.html:41`).
- [ ] **홈 화면 세부**(`templates/base/home_page.html`): 히어로 CTA는 링크 페이지가 있으면 링크이고 없으면 글자만 나온다(`:15-21`). 추천 섹션에 나오는 글 수는 1번 4개, 2번 3개, 3번 6개다(`:43,83,108`).
- [ ] **탭 제목과 설명**: 제목은 "Wagtail demo bakery"와 SEO 제목 또는 페이지 제목, `meta description`은 `search_description`이다(`templates/includes/head.html:11-23`).
- [ ] (낮은 우선순위) **로그인한 편집자에게만 보이는 Wagtail 유저바**(`templates/base.html:8`). 화면에서 보이는지만 확인한다.
- [ ] 관리자가 등록한 옛 주소 리다이렉트가 계속 동작한다(`RedirectMiddleware`, `settings/base.py:87`). 등록된 1~2건만 확인한다.
- [ ] **이미지 블록은 "캡션 - 출처" 형태로 나온다**(`templates/blocks/image_block.html:8`). 갤러리 이미지는 제목이 캡션으로 나온다(`templates/tags/gallery.html:5`).
- [ ] **DEBUG일 때만 있는 경로**: `favicon.ico`, `/test404/`, `/test500/`, 정적·미디어 서빙(`urls.py:26-45`). 운영에서도 파비콘이 필요한지 확인이 필요하다.
