"""keep.md A절: 외부 연동 API · 문서 · 사이트맵 · 관리자 (K01~K08)."""
import xml.etree.ElementTree as ET

from django.urls import reverse

from tests.support import LegacyCase, view


def _json(response):
    return {"status": response.status_code, "json": response.json()}


class ApiAndAdmin(LegacyCase):

    def api(self, path):
        return _json(self.get(path))

    def test_k01_api_pages(self):
        """K01 /api/v2/pages/ 목록 · 상세 · 필터 · 검색 · 정렬: JSON 구조와 값."""
        self.check("K01", {
            "목록": self.api("/api/v2/pages/?limit=5"),
            "상세": self.api("/api/v2/pages/3/"),
            "필터": self.api("/api/v2/pages/?type=breads.BreadPage&limit=3"),
            "검색": self.api("/api/v2/pages/?search=anadama"),
            "정렬": self.api("/api/v2/pages/?order=-title&limit=3"),
        })

    def test_k02_api_images(self):
        """K02 /api/v2/images/ 목록 · 상세: 이미지 URL과 크기 정보."""
        first = self.api("/api/v2/images/?limit=3")
        pk = first["json"]["items"][0]["id"]
        self.check("K02", {"목록": first, "상세": self.api("/api/v2/images/%d/" % pk)})

    def test_k03_api_documents(self):
        """K03 /api/v2/documents/ 목록 · 상세: 다운로드 URL."""
        self.check("K03", {
            "목록": self.api("/api/v2/documents/"),
            "상세": self.api("/api/v2/documents/%d/" % self.document.pk),
        })

    def test_k04_api_fields_paging_type(self):
        """K04 필드명 · limit/offset · ?type= 필터."""
        self.check("K04", {
            "limit_offset": self.api("/api/v2/pages/?limit=3&offset=2"),
            "type_블로그": self.api("/api/v2/pages/?type=blog.BlogPage&limit=2&offset=1"),
            "type_없는종류": self.api("/api/v2/pages/?type=nothing.Here"),
            "limit_너무큼": self.api("/api/v2/pages/?limit=1000"),
            "필드_지정": self.api("/api/v2/pages/?type=blog.BlogPage&fields=date_published,subtitle&limit=2"),
        })

    def test_k05_api_namespace(self):
        """K05 라우터 네임스페이스 wagtailapi 와 주소 api/v2/."""
        self.check("K05", {
            "pages": reverse("wagtailapi:pages:listing"),
            "images": reverse("wagtailapi:images:listing"),
            "documents": reverse("wagtailapi:documents:listing"),
            "pages_상세": reverse("wagtailapi:pages:detail", args=[3]),
        })

    def test_k06_documents_download(self):
        """K06 /documents/ 문서 다운로드 주소가 계속 동작한다."""
        r = self.get("/documents/%d/legacy-document.txt" % self.document.pk)
        self.check("K06", {
            "status": r.status_code,
            "body": b"".join(r.streaming_content).decode("utf-8"),
            "content_type": r["Content-Type"],
            "첨부로_내려받기": "attachment" in r.get("Content-Disposition", ""),
        })

    def test_k07_sitemap(self):
        """K07 /sitemap.xml 은 라이브 페이지만, 형식과 주소가 같다."""
        r = self.get("/sitemap.xml")
        root = ET.fromstring(r.content)
        ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
        entries = [[(e.find(ns + "loc").text),
                    (e.find(ns + "lastmod").text if e.find(ns + "lastmod") is not None else None)]
                   for e in root]
        self.check("K07", {
            "status": r.status_code,
            "content_type": r["Content-Type"],
            "루트": root.tag,
            "항목_태그": [c.tag.replace(ns, "") for c in list(root)[0]] if len(root) else [],
            "항목": entries,
            "비공개_빵_없음": not any("hidden-legacy-bread" in loc for loc, _ in entries),
        })

    def test_k08_admin_login_and_edit(self):
        """K08 /admin/ 과 /django-admin/ 이 로그인되고 편집된다."""
        login = self.client.post("/admin/login/", {
            "username": self.ADMIN_USER, "password": self.ADMIN_PASSWORD})
        dash = self.get("/admin/")
        edit = self.get("/admin/pages/3/edit/")
        edit_text = " ".join(view(edit)["text"])
        self.client.logout()
        dj_login = self.client.post("/django-admin/login/?next=/django-admin/", {
            "username": self.ADMIN_USER, "password": self.ADMIN_PASSWORD})
        dj_index = self.get("/django-admin/")
        self.check("K08", {
            "wagtail_로그인": [login.status_code, login["Location"]],
            "wagtail_대시보드": dash.status_code,
            "wagtail_편집화면": [edit.status_code, "Breads" in edit_text],
            "django_로그인": [dj_login.status_code, dj_login["Location"]],
            "django_첫화면": [dj_index.status_code,
                          "Site administration" in " ".join(view(dj_index)["text"])],
        })
