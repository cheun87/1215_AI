"""keep.md G절: 코드 대조 항목 (K44~K52). 원본의 버그는 bug= 로 표시해 그대로 지킨다."""
import importlib
import sys

from django.test import override_settings
from django.urls import clear_url_caches

from bakerydemo.base.models import GalleryPage, HomePage
from bakerydemo.breads.models import BreadPage, BreadsIndexPage
from bakerydemo.locations.models import LocationPage

from tests.support import FOOTER, HEADER, LegacyCase, MAIN, page_meta, view


class Code(LegacyCase):

    def test_k44_header_search_goes_to_search(self):
        """K44 헤더 검색창은 /search(끝 슬래시 없음)로 보내고, 슬래시를 붙여 주는 미들웨어에 기댄다."""
        home = self.get("/")
        to_search = self.get("/search?q=bread")
        self.check("K44", {
            "헤더": view(home, HEADER),
            "슬래시_없는_주소": [to_search.status_code, to_search.get("Location")],
        })

    def test_k45_search_result_texts(self):
        """K45 검색 결과 화면의 문구(종류 라벨 · 설명 · 없음 · 검색어 없음 · 범위 밖 쪽)."""
        out = {}
        for q in ["?q=bread", "?q=bread&page=99", "?q=Reykjavik", "?q=blog",
                  "?q=zzzznomatch", "", "?q="]:
            r = self.get("/search/" + q)
            out[q or "(없음)"] = {"status": r.status_code, "화면": view(r, MAIN)}
        self.check("K45", out)

    def test_k46_bread_pagination_links(self):
        """K46 빵 목록 쪽 이동 링크(이전 · 다음 · 번호). 번호 링크는 ?page=&page=2 꼴이다."""
        out = {}
        for q in ["", "?page=2"]:
            r = self.get(BreadsIndexPage.objects.get().url + q)
            out[q or "(없음)"] = [l for l in view(r, MAIN)["links"] if "page=" in l[1]]
        self.check("K46", out,
                   bug="번호 링크가 ?page=&page=2 꼴이다(정의되지 않은 query_string). 뒤의 값이 이겨 동작은 한다.")

    def test_k47_home_details(self):
        """K47 홈: 히어로 CTA는 링크 페이지가 있으면 링크, 없으면 글자만. 추천 섹션 글 수."""
        with_link = view(self.get("/"), MAIN)
        home = HomePage.objects.get()
        HomePage.objects.filter(pk=home.pk).update(hero_cta_link=None)
        without_link = view(self.get("/"), MAIN)
        self.check("K47", {"CTA_링크_있음": with_link, "CTA_링크_없음": without_link})

    def test_k48_tab_title_and_description(self):
        """K48 탭 제목과 meta description."""
        bread = BreadPage.objects.get(slug="anadama-bread")
        BreadPage.objects.filter(pk=bread.pk).update(search_description="Legacy search description")
        out = {}
        for name, url in [("홈_seo제목", "/"), ("빵_설명있음", bread.url),
                          ("매장", LocationPage.objects.get(slug="new-york").url),
                          ("갤러리", GalleryPage.objects.get().url)]:
            m = page_meta(self.get(url))
            out[name] = {"title": m["title"], "description": m["description"]}
        self.check("K48", out)

    def test_k49_userbar_for_editor(self):
        """K49 (낮은 우선순위) 로그인한 편집자에게만 Wagtail 유저바가 보인다."""
        anon = view(self.get("/"))
        self.login_admin()
        editor = view(self.get("/"))
        self.check("K49", {
            "편집자에게만_보이는_글": [x for x in editor["text"] if x not in anon["text"]],
            "편집자에게만_보이는_링크": [x for x in editor["links"] if x not in anon["links"]],
        })

    def test_k50_redirects(self):
        """K50 관리자가 등록한 옛 주소 리다이렉트가 계속 동작한다."""
        out = {}
        # 슬래시 없는 주소는 먼저 CommonMiddleware가 슬래시를 붙여 이동시키므로 두 단계를 다 본다.
        for old in ["/old-breads", "/old-menu", "/old-nothing"]:
            first = self.get(old)
            second = self.get(old + "/")
            out[old] = {"슬래시_없이": [first.status_code, first.get("Location")],
                        "슬래시_붙여": [second.status_code, second.get("Location")]}
        self.check("K50", out)

    def test_k51_image_block_caption_attribution(self):
        """K51 이미지 블록은 「캡션 - 출처」로, 갤러리 이미지는 제목이 캡션으로 나온다."""
        block = view(self.get(self.block_page.url), MAIN)
        gallery = view(self.get(GalleryPage.objects.get().url), MAIN)
        self.check("K51", {
            "이미지_블록": [x for x in block["text"] if "Legacy caption" in x or "Legacy attribution" in x],
            "갤러리_캡션": gallery["text"],
        })

    def test_k52_debug_only_routes(self):
        """K52 DEBUG일 때만 있는 경로: favicon.ico, /test404/, /test500/, 정적 · 미디어 서빙."""
        import bakerydemo.urls
        out = {}
        try:
            with override_settings(DEBUG=True):
                importlib.reload(bakerydemo.urls)
                clear_url_caches()
                fav = self.get("/favicon.ico")
                t404 = self.get("/test404/")
                t500 = self.get("/test500/")
                css = self.get("/static/css/main.css")
                media = self.get("/media/" + self.block_image.file.name)
                out["DEBUG_켬"] = {
                    "favicon": [fav.status_code, fav.get("Location")],
                    "test404": [t404.status_code, view(t404)["text"]],
                    "test500": [t500.status_code, view(t500)["text"]],
                    "정적_main.css": [css.status_code, css.get("Content-Type")],
                    "미디어_이미지": [media.status_code, media.get("Content-Type")],
                }
        finally:
            importlib.reload(sys.modules["bakerydemo.urls"])
            clear_url_caches()
        out["DEBUG_끔"] = {
            "favicon": self.get("/favicon.ico").status_code,
            "test404": self.get("/test404/").status_code,
            "test500": self.get("/test500/").status_code,
        }
        self.check("K52", out)
