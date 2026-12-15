"""keep.md B절 뒷부분: 블로그 · 매장 · 갤러리 (K20~K29)."""
from datetime import datetime

from django.core.exceptions import ValidationError
from taggit.models import Tag

from bakerydemo.base.models import GalleryPage
from bakerydemo.blog.models import BlogIndexPage, BlogPage
from bakerydemo.locations.models import LocationPage, LocationsIndexPage

from tests.support import LegacyCase, MAIN, at, view

# 시각 고정: 2022-04-11은 월요일(MON)이다.
MON_0700 = datetime(2022, 4, 11, 7, 0)
MON_1200 = datetime(2022, 4, 11, 12, 0)
MON_1800 = datetime(2022, 4, 11, 18, 0)
MON_1800_01 = datetime(2022, 4, 11, 18, 0, 1)
SAT_1200 = datetime(2022, 4, 16, 12, 0)
SUN_1200 = datetime(2022, 4, 17, 12, 0)
TIMES = [("월_07시", MON_0700), ("월_12시", MON_1200), ("월_18시정각", MON_1800),
         ("월_18시0분1초", MON_1800_01), ("토_12시", SAT_1200), ("일_12시", SUN_1200)]


class Blog(LegacyCase):

    def blog(self):
        return BlogIndexPage.objects.get()

    def test_k20_list_and_detail(self):
        """K20 블로그 목록과 상세가 나온다. 상세에는 저자 · 태그 · 발행일이 보인다."""
        out = {"목록": view(self.get(self.blog().url), MAIN)}
        for post in BlogPage.objects.live().order_by("slug"):
            out[post.slug] = view(self.get(post.url), MAIN)
        self.check("K20", out)

    def test_k21_tag_views(self):
        """K21 /…/tags/ 전체 보기와 /…/tags/<slug>/ 태그별 목록이 동작한다."""
        base = self.blog().url
        out = {}
        for path in [base + "tags/"] + [base + "tags/%s/" % t.slug
                                         for t in Tag.objects.order_by("slug")]:
            r = self.get(path)
            out[path] = {"status": r.status_code, "화면": view(r, MAIN)}
        self.check("K21", out)

    def test_k22_unknown_tag_message(self):
        """K22 없는 태그를 열면 「There are no blog posts tagged with …」 메시지가 나온다."""
        r = self.get(self.blog().url + "tags/no-such-tag/", follow=True)
        lines = view(r)["text"]
        self.check("K22", {
            "이동": r.redirect_chain,
            "메시지": [x for x in lines if "no blog posts" in x],
            "도착_화면": view(r, MAIN),
        })

    def test_k23_child_tags_sorted_unique(self):
        """K23 블로그 목록에 태그가 중복 없이 정렬되어 나온다(get_child_tags)."""
        r = self.get(self.blog().url)
        self.check("K23", {
            "get_child_tags": [str(t) for t in self.blog().get_child_tags()],
            "화면": view(r, MAIN),
        })

    def test_k24_preview(self):
        """K24 블로그 페이지의 미리보기가 동작한다(serve_preview)."""
        post = BlogPage.objects.live().order_by("slug").first()
        self.login_admin()
        r = self.get("/admin/pages/%d/view_draft/" % post.pk)
        self.check("K24", {"status": r.status_code, "화면": view(r, MAIN)})


class Locations(LegacyCase):

    def test_k25_list_map_links(self):
        """K25 매장 목록에 매장별 Map 링크(google.com/maps/?q=위도,경도)가 걸린다."""
        self.check("K25", view(self.get(LocationsIndexPage.objects.get().url), MAIN))

    def test_k26_open_now_calculation(self):
        """K26 영업 중 여부(is_open)가 시각에 따라 계산된다(시각 고정)."""
        out = {}
        for loc in LocationPage.objects.order_by("slug"):
            row = {}
            for name, when in TIMES:
                with at(when):
                    row[name] = loc.is_open()
            out[loc.slug] = row
        self.check("K26", out)

    def test_k27_map_and_marker(self):
        """K27 상세에 Google 지도와 마커 값(위도 · 경도 · 지도 키)이 들어간다."""
        out = {}
        for loc in LocationPage.objects.order_by("slug"):
            r = self.get(loc.url)
            html = r.content.decode("utf-8")
            lat, long_ = r.context["lat"], r.context["long"]
            out[loc.slug] = {"lat": lat, "long": long_,
                             "key": r.context["google_map_api_key"],
                             "화면에_위도": lat in html, "화면에_경도": long_ in html,
                             "화면에_키": r.context["google_map_api_key"] in html}
        self.check("K27", out)

    def test_k28_lat_long_validation(self):
        """K28 lat_long 형식 검증이 유지된다."""
        field = LocationPage._meta.get_field("lat_long")
        out = {}
        for value in ["64.144018, -21.950953", "64.1,-21.9", "-12", "abc", "64.1;-21.9",
                      "64.1,", " 64.1,-21.9", "64.1,-21.9 ", "1.5,2.5,3.5"]:
            try:
                field.run_validators(value)
                out[value] = "통과"
            except ValidationError as e:
                out[value] = [e.messages, [x.code for x in e.error_list]]
        self.check("K28", out)


class Gallery(LegacyCase):

    def test_k29_gallery(self):
        """K29 컬렉션별 이미지 갤러리가 나온다."""
        self.check("K29", view(self.get(GalleryPage.objects.get().url), MAIN))
