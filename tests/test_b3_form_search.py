"""keep.md B절 끝부분: 문의 폼 · 검색 (K30~K36)."""
from datetime import datetime, timezone

from django.core import mail

from wagtail.contrib.forms.models import FormSubmission
from wagtail.search.models import Query

from bakerydemo.base.models import FormPage

from tests.support import LegacyCase, MAIN, view

VALID = {"subject": "Legacy subject", "your_name": "Legacy Person",
         "your_email": "person@example.com", "purpose": "Question",
         "body": "Legacy body text."}


class ContactForm(LegacyCase):

    def form_url(self):
        return FormPage.objects.get().url

    def test_k30_form_and_submit(self):
        """K30 폼을 표시하고, 제출하면 감사(landing) 화면이 나온다."""
        shown = self.get(self.form_url())
        ok = self.client.post(self.form_url(), VALID)
        bad = self.client.post(self.form_url(), {"subject": "only subject"})
        self.check("K30", {
            "폼": {"status": shown.status_code, "화면": view(shown, MAIN)},
            "제출_성공": {"status": ok.status_code, "화면": view(ok, MAIN)},
            "제출_빠진칸": {"status": bad.status_code, "화면": view(bad, MAIN)},
        })

    def test_k31_submission_saved_in_admin(self):
        """K31 제출 내용이 관리자 폼 제출 목록에 저장된다."""
        before = FormSubmission.objects.count()
        self.client.post(self.form_url(), VALID)
        FormSubmission.objects.update(
            submit_time=datetime(2022, 4, 11, 9, 0, tzinfo=timezone.utc))  # 시각 고정
        self.login_admin()
        r = self.get("/admin/forms/submissions/%d/" % FormPage.objects.get().pk)
        values = list(VALID.values())
        lines = view(r)["text"]
        self.check("K31", {
            "제출_수_전후": [before, FormSubmission.objects.count()],
            "목록_status": r.status_code,
            "제출값이_보이는_줄": [x for x in lines if any(v in x for v in values)],
        })

    def test_k32_email_to_console(self):
        """K32 메일이 to_address · subject 설정대로 나간다(콘솔 출력 백엔드라 실제 발송 없음)."""
        self.client.post(self.form_url(), VALID)
        self.check("K32", [[m.to, m.from_email, m.subject, m.body] for m in mail.outbox])

    def test_k42_thank_you_text(self):
        """K42 감사 화면은 thank_you_text 내용을 보여 준다."""
        ok = self.client.post(self.form_url(), VALID)
        self.check("K42", {"status": ok.status_code, "화면": view(ok, MAIN)})


class Search(LegacyCase):

    def search(self, query):
        r = self.get("/search/" + query)
        return {"status": r.status_code, "화면": view(r, MAIN)}

    def test_k33_live_only_and_kinds(self):
        """K33 라이브 페이지만 검색되고 블로그 · 빵 · 매장이 결과에 포함된다."""
        out = {}
        for q in ["bread", "Hidden", "blog", "Reykjavik", "london"]:
            out[q] = self.search("?q=" + q)
        self.check("K33", out)

    def test_k34_ten_per_page(self):
        """K34 검색 결과가 10개씩 쪽으로 나뉜다."""
        out = {}
        for q in ["?q=searchable", "?q=searchable&page=1", "?q=searchable&page=2",
                  "?q=searchable&page=99", "?q=searchable&page=abc", "?q=searchable&page=0"]:
            out[q] = self.search(q)
        self.check("K34", out)

    def test_k35_empty_query(self):
        """K35 검색어가 없으면 결과가 비어 있다."""
        out = {"주소만": self.search(""), "q=빈칸": self.search("?q=")}
        # 공백만 있는 검색어는 원본에서 서버 오류(500)가 난다. 지금 동작이라 그대로 지킨다.
        self.client.raise_request_exception = False
        r = self.get("/search/?q=%20")
        out["q=공백"] = {"status": r.status_code}
        self.check("K35", out,
                   bug="공백만 있는 검색어(?q=%20)는 서버 오류(500)가 난다(search/views.py, 데이터베이스 검색 백엔드).")

    def test_k36_query_hit_runs(self):
        """K36 (낮은 우선순위) 검색할 때 검색어 기록(Query.add_hit)이 오류 없이 실행된다. 값은 안 본다."""
        r = self.get("/search/?q=bread")
        self.check("K36", {"status": r.status_code,
                           "검색어가_기록됨": Query.objects.filter(query_string="bread").exists()})
