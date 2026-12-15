"""기능 중심 테스트의 공통 도구.

지키는 것은 「옳은 동작」이 아니라 「지금(2022년 원본) 동작」이다.
기대값은 tests/expected/<번호>.json 이고, 원본이 실제로 낸 출력에서만 나온다.
이 파일의 어느 것도 기대값 파일을 쓰지 않는다(읽기만 한다).
"""
import contextlib
import io
import json
import os
import shutil
import tempfile
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from unittest import mock

from django.core.management import call_command
from django.test import TestCase, override_settings

TESTS_DIR = Path(__file__).resolve().parent
# 개발 중 임시 폴더로 돌려 볼 때만 환경 변수로 바꾼다(읽기 전용).
EXPECTED_DIR = Path(os.environ.get("LEGACY_EXPECTED_DIR") or (TESTS_DIR / "expected"))

# 기록기(record_legacy.py)가 붙는 자리. 값을 받아 가기만 한다.
OBSERVERS = []


# ---------------------------------------------------------------- 화면에서 읽기

_VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
         "meta", "param", "source", "track", "wbr"}
_SKIP = {"script", "style", "noscript", "template"}
_INLINE = {"a", "b", "i", "em", "strong", "span", "small", "abbr", "code", "sup",
           "sub", "u", "s", "mark", "label", "font", "cite", "q", "time", "svg",
           "path"}


def _norm(text):
    return " ".join(text.split())


class _Reader(HTMLParser):
    """화면에 보이는 글(줄 단위), 링크, 이미지, 입력칸만 뽑는다."""

    def __init__(self, region):
        super().__init__(convert_charrefs=True)
        self.region = region  # None 또는 (태그, 속성, 값). 값은 토큰 하나가 들어 있으면 일치
        self.stack = []
        self.skip = 0
        self.in_region = region is None
        self.region_depth = None
        self.lines = []
        self.buf = []
        self.links = []
        self.images = []
        self.fields = []
        self.forms = []
        self.anchor = None
        self.title_parts = []
        self.description = None
        self.scripts = []
        self.stylesheets = []

    # 영역 판정
    def _matches(self, tag, attrs):
        if self.region is None:
            return False
        rtag, rattr, rval = self.region
        if rtag != "*" and rtag != tag:
            return False
        if rattr is None:
            return True
        got = dict(attrs).get(rattr) or ""
        return rval in got.split()

    def _flush(self):
        if self.buf:
            line = _norm(" ".join(self.buf))
            if line and self.in_region:
                self.lines.append(line)
        self.buf = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        # 문서 전체에서 모으는 것
        if tag == "meta" and a.get("name") == "description":
            self.description = a.get("content")
        if tag == "script" and a.get("src"):
            self.scripts.append(a["src"])
        if tag == "link" and a.get("rel") == "stylesheet" and a.get("href"):
            self.stylesheets.append(a["href"])
        if tag == "form" and self.in_region and not self.skip:
            self.forms.append([a.get("action"), (a.get("method") or "get").lower()])
        if tag in _VOID:
            if self.in_region and not self.skip:
                if tag == "img":
                    self.images.append([_norm(a.get("alt") or ""), a.get("src") or ""])
                if tag == "input" and a.get("type") != "hidden":
                    self.fields.append(["input", a.get("type") or "text",
                                        _norm(a.get("placeholder") or "")])
                if tag == "br":
                    self._flush()
            return
        if (not self.in_region and self.region_depth is None
                and self._matches(tag, attrs)):
            self.in_region = True
            self.region_depth = len(self.stack)
        self.stack.append(tag)
        if tag in _SKIP:
            self.skip += 1
        if tag not in _INLINE:
            self._flush()
        if self.in_region and not self.skip:
            if tag == "a" and a.get("href") is not None:
                self.anchor = [a["href"], []]
            if tag in ("select", "textarea"):
                self.fields.append([tag, "", ""])

    def handle_endtag(self, tag):
        if tag in _VOID or tag not in self.stack:
            return
        while self.stack:
            top = self.stack.pop()
            if top in _SKIP:
                self.skip -= 1
            if top == "a" and self.anchor is not None:
                self.links.append([_norm(" ".join(self.anchor[1])), self.anchor[0]])
                self.anchor = None
            if top == tag:
                break
        if tag not in _INLINE:
            self._flush()
        if (self.in_region and self.region_depth is not None
                and len(self.stack) <= self.region_depth):
            self._flush()
            self.in_region = False
            self.region_depth = None

    def handle_data(self, data):
        if "title" in self.stack and "head" in self.stack:
            self.title_parts.append(data)
            return
        if self.skip or not self.in_region:
            return
        text = _norm(data)
        if not text:
            return
        self.buf.append(text)
        if self.anchor is not None:
            self.anchor[1].append(text)

    def close(self):
        super().close()
        self._flush()


def _html_of(obj):
    if hasattr(obj, "content"):
        return obj.content.decode("utf-8")
    return obj


def view(obj, region=None):
    """응답(또는 HTML)에서 유저가 보는 것만 뽑는다: 글(줄) · 링크 · 이미지 · 입력칸."""
    r = _Reader(region)
    r.feed(_html_of(obj))
    r.close()
    return {"text": r.lines, "links": r.links, "images": r.images, "fields": r.fields,
            "forms": r.forms}


def page_meta(obj):
    """탭 제목, meta description, 불러오는 스크립트와 스타일시트."""
    r = _Reader(("__none__", None, None))
    r.feed(_html_of(obj))
    r.close()
    return {"title": _norm(" ".join(r.title_parts)), "description": r.description,
            "scripts": r.scripts, "stylesheets": r.stylesheets}


MAIN = ("main", None, None)
FOOTER = ("footer", None, None)
HEADER = ("div", "class", "header")
NAV = ("nav", "id", "main-navigation")
CRUMBS = ("nav", "class", "breadcrumb-container")


# ---------------------------------------------------------------- 시각 고정

@contextlib.contextmanager
def at(when):
    """`LocationPage.is_open()`이 부르는 datetime.now()를 when(naive)으로 고정한다."""
    class _Frozen(datetime):
        @classmethod
        def now(cls, tz=None):
            return when
    with mock.patch("bakerydemo.locations.models.datetime", _Frozen):
        yield


# ---------------------------------------------------------------- 데이터

def _quiet_call(*args, **kwargs):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        call_command(*args, **kwargs)


class LegacyCase(TestCase):
    """원본 서버와 같은 예제 데이터(`load_initial_data`)를 넣은 테스트 DB.

    테스트마다 렌디션 폴더를 비워서 파일 이름이 늘 같게 한다.
    """

    ADMIN_USER = "legacy-admin"
    ADMIN_PASSWORD = "legacy-pass-1"

    @classmethod
    def setUpClass(cls):
        cls._media_dir = tempfile.mkdtemp(prefix="bakery-media-")
        cls._media_override = override_settings(MEDIA_ROOT=cls._media_dir)
        cls._media_override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._media_override.disable()
        shutil.rmtree(cls._media_dir, ignore_errors=True)

    @classmethod
    def setUpTestData(cls):
        _quiet_call("load_initial_data")
        from tests.extra_data import add_extra_data
        add_extra_data(cls)

    def setUp(self):
        shutil.rmtree(os.path.join(self._media_dir, "images"), ignore_errors=True)

    # 기대값과 비교
    def check(self, key, actual, bug=None):
        """actual을 tests/expected/<key>.json 의 「value」와 견준다.

        bug: 원본의 버그를 그대로 지키는 항목이면 한 줄 설명.
        """
        actual = json.loads(json.dumps(actual, ensure_ascii=False, default=str))
        for observer in OBSERVERS:
            observer(key, actual, bug)
        path = EXPECTED_DIR / (key + ".json")
        self.assertTrue(path.exists(), "기대값 파일이 없다: " + key + ".json")
        saved = json.loads(path.read_text(encoding="utf-8-sig"))
        note = ("\n[원본 버그 보존] " + saved["bug"]) if saved.get("bug") else ""
        self.assertEqual(saved["value"], actual,
                         key + ": 기대값(2022년 원본 출력) | 지금 출력" + note)

    # 편의
    def get(self, path, **kwargs):
        return self.client.get(path, **kwargs)

    def login_admin(self):
        self.client.login(username=self.ADMIN_USER, password=self.ADMIN_PASSWORD)
