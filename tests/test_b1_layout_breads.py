"""keep.md B절 앞부분: 공통 레이아웃 · 홈 · 일반 페이지 · 빵 (K09~K19)."""
from django.contrib.staticfiles import finders
from django.test import RequestFactory
from django.views.defaults import server_error

from wagtail.core.models import Page

from bakerydemo.base.models import StandardPage
from bakerydemo.blog.models import BlogIndexPage, BlogPage
from bakerydemo.breads.models import BreadPage, BreadsIndexPage
from bakerydemo.locations.models import LocationPage, LocationsIndexPage
from bakerydemo.base.models import FormPage, GalleryPage, HomePage

from tests.support import (
    CRUMBS, FOOTER, HEADER, LegacyCase, MAIN, NAV, page_meta, view,
)


class Layout(LegacyCase):

    def test_k09_top_menu(self):
        """K09 상단 메뉴에서 show_in_menus 페이지가 노출되고 하위 메뉴가 펼쳐진다."""
        self.check("K09", view(self.get("/"), NAV))

    def test_k10_active_and_breadcrumbs(self):
        """K10 현재 페이지가 활성 표시되고 브레드크럼이 나온다."""
        out = {}
        for name, path in [
            ("빵_목록", BreadsIndexPage.objects.get().url),
            ("빵_상세", BreadPage.objects.get(slug="anadama-bread").url),
            ("매장_상세", LocationPage.objects.get(slug="new-york").url),
        ]:
            r = self.get(path)
            out[name] = {"활성": view(r, ("li", "class", "active"))["text"],
                         "브레드크럼": view(r, CRUMBS)}
        self.check("K10", out)

    def test_k11_footer_and_search_box(self):
        """K11 푸터 문구(FooterText)와 검색창이 나온다."""
        r = self.get("/")
        self.check("K11", {"푸터": view(r, FOOTER), "검색창": view(r, ("form", "class", "search"))})

    def test_k12_404_and_500(self):
        """K12 404 와 500 템플릿이 나온다."""
        r404 = self.get("/no-such-page-here/")
        r500 = server_error(RequestFactory().get("/boom/"))
        self.check("K12", {
            "404": {"status": r404.status_code, "화면": view(r404, MAIN)},
            "500": {"status": r500.status_code, "화면": view(r500)},
        })

    def test_k13_static_media_renditions(self):
        """K13 정적 파일과 업로드 이미지가 나오고 이미지 렌디션이 생성된다."""
        from wagtail.images.models import Image
        home = self.get("/")
        meta = page_meta(home)
        static_files = {}
        for url in sorted(set(meta["stylesheets"] + meta["scripts"])):
            if url.startswith("/static/"):
                static_files[url] = bool(finders.find(url[len("/static/"):]))
        renditions = []
        for image in Image.objects.order_by("pk")[:3]:
            rendition = image.get_rendition("fill-100x100")
            renditions.append([image.title, rendition.width, rendition.height,
                               rendition.file.name, rendition.file.storage.exists(rendition.file.name)])
        self.check("K13", {
            "정적_파일_찾기": static_files,
            "홈_이미지": view(home, MAIN)["images"],
            "렌디션": renditions,
        })

    def test_k14_home(self):
        """K14 홈: 히어로 문구와 CTA, 프로모션, 본문, 추천 섹션 3개."""
        self.check("K14", view(self.get("/"), MAIN))


class StandardPages(LegacyCase):

    def test_k15_body_blocks(self):
        """K15 본문 블록 5종(제목 · 문단 · 이미지 · 인용 · 임베드)이 같은 모양으로 나온다."""
        self.check("K15", view(self.get(self.block_page.url), MAIN))

    def test_k16_intro_image(self):
        """K16 소개 이미지가 나온다(일반 · 빵 목록 · 블로그 목록 · 매장 목록)."""
        out = {}
        for name, page in [
            ("일반", StandardPage.objects.get(slug="all-blocks")),
            ("빵_목록", BreadsIndexPage.objects.get()),
            ("블로그_목록", BlogIndexPage.objects.get()),
            ("매장_목록", LocationsIndexPage.objects.get()),
        ]:
            out[name] = view(self.get(page.url), MAIN)["images"]
        self.check("K16", out)


class Breads(LegacyCase):

    def index(self, query=""):
        return self.get(BreadsIndexPage.objects.get().url + query)

    def test_k17_list_order_and_paging(self):
        """K17 빵 목록은 최신 발행순, 12개씩. 범위 밖 ?page= 는 마지막 쪽, 숫자 아닌 값은 1쪽."""
        out = {}
        for q in ["", "?page=1", "?page=2", "?page=99", "?page=abc", "?page=0", "?page=-1"]:
            r = self.index(q)
            v = view(r, MAIN)
            out[q or "(없음)"] = {"status": r.status_code, "화면": v}
        out["빵_수"] = BreadPage.objects.live().count()
        self.check("K17", out)

    def test_k18_detail(self):
        """K18 빵 상세에 원산지 · 재료 · 종류 · 이미지 · 본문이 나온다."""
        out = {}
        for bread in BreadPage.objects.live().order_by("slug"):
            r = self.get(bread.url)
            out[bread.slug] = {"status": r.status_code, "화면": view(r, MAIN)}
        self.check("K18", out)

    def test_k19_parent_child_rules(self):
        """K19 부모 · 자식 페이지 타입 제약이 유지된다."""
        def names(models):
            return sorted(m._meta.label for m in models)
        out = {}
        for model in [BreadPage, BreadsIndexPage, BlogPage, BlogIndexPage, LocationPage,
                      LocationsIndexPage, StandardPage, HomePage, FormPage, GalleryPage]:
            out[model._meta.label] = {"부모": names(model.allowed_parent_page_models()),
                                      "자식": names(model.allowed_subpage_models())}
        out["빵을_빵목록_아래"] = BreadPage.can_create_at(BreadsIndexPage.objects.get())
        out["빵을_홈_아래"] = BreadPage.can_create_at(Page.objects.get(slug="home"))
        self.check("K19", out)
