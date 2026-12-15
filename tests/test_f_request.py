"""keep.md F절: 요청(notes/request.md) 대조 항목 (K37~K41, K43). K42는 test_b3_form_search.py."""
from datetime import datetime, time

from django.db.migrations.recorder import MigrationRecorder
from taggit.models import Tag
from wagtail.contrib.redirects.models import Redirect
from wagtail.core.models import Page
from wagtail.images.models import Image

from bakerydemo.base.models import FooterText, FormPage, People
from bakerydemo.blog.models import BlogIndexPage
from bakerydemo.breads.models import BreadsIndexPage
from bakerydemo.locations.models import LocationOperatingHours, LocationPage

from tests.support import HEADER, LegacyCase, MAIN, at, page_meta, view


class Request(LegacyCase):

    def test_k37_hamburger_button(self):
        """K37 좁은 화면의 ☰ 단추와 메뉴를 여는 스크립트가 있다. (열리는 동작은 JS라 여기서 못 본다)"""
        r = self.get("/")
        self.check("K37", {
            "머리글_글": view(r, HEADER)["text"],
            "스크립트": page_meta(r)["scripts"],
        })

    def test_k38_blog_list_order(self):
        """K38 블로그 글 목록 순서(-date_published)가 그대로다."""
        r = self.get(BlogIndexPage.objects.get().url)
        self.check("K38", [text for text, _ in view(r, MAIN)["links"]])

    def test_k39_tag_page_order(self):
        """K39 태그 화면의 글은 정렬 조건이 없어 목록 화면과 순서가 다를 수 있다. 이것도 지금 동작이다."""
        base = BlogIndexPage.objects.get().url
        index = [t for t, _ in view(self.get(base), MAIN)["links"]]
        out = {"목록_순서": index}
        for tag in Tag.objects.order_by("slug"):
            titles = [t for t, h in view(self.get(base + "tags/%s/" % tag.slug), MAIN)["links"]
                      if h.startswith(base) and "/tags/" not in h]
            out[tag.slug] = titles
        self.check("K39", out, bug="태그 화면은 정렬 조건이 없다(blog/models.py get_posts). 목록과 순서가 다를 수 있다.")

    def test_k40_bread_card_origin_type(self):
        """K40 빵 목록 카드에도 원산지와 종류가 보인다."""
        r = self.get(BreadsIndexPage.objects.get().url)
        self.check("K40", view(r, MAIN))

    def test_k41_open_status_text_and_closed_flag(self):
        """K41 매장 영업 상태 문구와 영업시간 줄. closed 체크 값은 보지 않고 시간 범위만 본다."""
        hof = LocationPage.objects.get(slug="new-york")
        # 토요일 9~18시 범위를 두고 closed 는 그대로 True: 원본은 closed 를 무시하고 영업 중이라고 한다.
        LocationOperatingHours.objects.filter(location=hof, day="SAT").update(
            opening_time=time(9, 0), closing_time=time(18, 0), closed=True)
        out = {}
        for name, when in [("월_12시", datetime(2022, 4, 11, 12, 0)),
                           ("월_밤", datetime(2022, 4, 11, 23, 0)),
                           ("토_12시", datetime(2022, 4, 16, 12, 0)),
                           ("일_12시", datetime(2022, 4, 17, 12, 0))]:
            with at(when):
                r = self.get(hof.url)
            lines = view(r, MAIN)["text"]
            out[name] = {"상태_문구": [x for x in lines if "currently" in x],
                         "영업시간_줄": view(r, MAIN)["text"]}
        self.check("K41", out,
                   bug="closed 체크가 켜져 있어도 시간 범위 안이면 「currently open」이라고 나온다(locations/models.py is_open).")

    def test_k43_data_unchanged(self):
        """K43 DB의 페이지 · 이미지 · 조각 · 태그 · 제출분 · 리다이렉트가 그대로다."""
        pages = [[p.path, p.slug, p.title, p.content_type.model, p.live, p.show_in_menus]
                 for p in Page.objects.order_by("path").select_related("content_type")]
        images = [[i.title, i.file.name, i.width, i.height, i.collection.name]
                  for i in Image.objects.order_by("pk").select_related("collection")]
        people = [[p.first_name, p.last_name, p.job_title] for p in People.objects.order_by("pk")]
        from wagtail.contrib.forms.models import FormSubmission
        self.check("K43", {
            "페이지": pages,
            "이미지": images,
            "조각_People": people,
            "조각_FooterText": [f.body for f in FooterText.objects.order_by("pk")],
            "태그": [t.name for t in Tag.objects.order_by("pk")],
            "저장된_제출분": [[s.page.title, s.get_data()] for s in FormSubmission.objects.order_by("pk")],
            "리다이렉트": [[r.old_path, r.link, r.is_permanent] for r in Redirect.objects.order_by("pk")],
            "base_마이그레이션": [m.name for m in
                              MigrationRecorder.Migration.objects.filter(app="base").order_by("name")],
        })
