"""예제 데이터(load_initial_data)에 없어서 더하는 데이터.

keep.md 줄 끝에 적힌 값(12개씩, 라이브만, 블록 5종, 리다이렉트 …)을 데이터에 담으려고
모자란 만큼만 더한다. 원본과 같은 코드로 같은 데이터를 만들므로 기대값도 같은 데이터에서 나온다.
"""
import json
from datetime import date, datetime, timezone

EXTRA_BREAD_COUNT = 3  # 예제 빵 11개 + 3개 = 14개 → 12개씩 2쪽
SEARCHABLE_POST_COUNT = 11  # 검색 결과 11개 → 10개씩 2쪽
EMBED_URL = "https://www.youtube.com/embed/legacy-fixed"


def add_extra_data(cls):
    from django.contrib.auth import get_user_model
    from django.core.files.base import ContentFile
    from wagtail.contrib.redirects.models import Redirect
    from wagtail.core.models import Page
    from wagtail.documents.models import Document
    from wagtail.embeds.embeds import get_embed_hash
    from wagtail.embeds.models import Embed
    from wagtail.images.models import Image

    from bakerydemo.base.models import StandardPage
    from bakerydemo.blog.models import BlogIndexPage, BlogPage
    from bakerydemo.breads.models import (
        BreadPage, BreadsIndexPage, BreadType, Country,
    )

    User = get_user_model()
    cls.admin = User.objects.create_superuser(
        cls.ADMIN_USER, "legacy-admin@example.invalid", cls.ADMIN_PASSWORD)

    home = Page.objects.get(slug="home")
    breads_index = BreadsIndexPage.objects.get()
    country = Country.objects.order_by("pk").first()
    bread_type = BreadType.objects.order_by("pk").first()

    # 빵 3개 더(12개씩 쪽 나누기). 발행 시각을 정해 두어 최신순이 늘 같다.
    for n in range(1, EXTRA_BREAD_COUNT + 1):
        breads_index.add_child(instance=BreadPage(
            title="Legacy loaf %d" % n,
            slug="legacy-loaf-%d" % n,
            introduction="Legacy loaf number %d." % n,
            origin=country,
            bread_type=bread_type,
            live=True,
            first_published_at=datetime(2019, 3, n, 9, 0, tzinfo=timezone.utc),
        ))
    # 검색 10개씩 쪽 나누기를 보려고 같은 낱말(searchable)이 든 블로그 글 11개를 더한다.
    blog_index = BlogIndexPage.objects.get()
    for n in range(1, SEARCHABLE_POST_COUNT + 1):
        blog_index.add_child(instance=BlogPage(
            title="Legacy searchable post %02d" % n,
            slug="legacy-searchable-post-%02d" % n,
            introduction="A searchable legacy post.",
            date_published=date(2019, 6, n),
            live=True,
            first_published_at=datetime(2019, 6, n, 9, 0, tzinfo=timezone.utc),
        ))

    # 비공개 빵(검색과 사이트맵에 나오면 안 된다)
    breads_index.add_child(instance=BreadPage(
        title="Hidden legacy bread",
        slug="hidden-legacy-bread",
        introduction="This bread is not published.",
        live=False,
    ))

    # 본문 블록 5종(제목·문단·이미지·인용·임베드)을 모두 넣은 일반 페이지
    image = Image.objects.order_by("pk").first()
    cls.block_image = image
    Embed.objects.create(
        url=EMBED_URL, max_width=None, type="video", title="Legacy video",
        html='<iframe src="%s" title="Legacy video"></iframe>' % EMBED_URL,
        author_name="", provider_name="", thumbnail_url="",
        width=480, height=270,
        hash=get_embed_hash(EMBED_URL, None, None),
    )
    cls.block_page = home.add_child(instance=StandardPage(
        title="All blocks",
        slug="all-blocks",
        introduction="A page with every body block.",
        image=image,
        live=True,
        first_published_at=datetime(2019, 4, 1, 9, 0, tzinfo=timezone.utc),
        body=json.dumps([
            {"type": "heading_block",
             "value": {"heading_text": "Legacy heading", "size": "h3"}},
            {"type": "paragraph_block",
             "value": "<p>Legacy paragraph with <b>bold</b> text.</p>"},
            {"type": "image_block",
             "value": {"image": image.pk, "caption": "Legacy caption",
                       "attribution": "Legacy attribution"}},
            {"type": "block_quote",
             "value": {"text": "Legacy quote text.", "attribute_name": "Legacy Author"}},
            {"type": "embed_block", "value": EMBED_URL},
        ]),
    ))

    # 문서 1개(예제에는 없다). 만든 시각은 고정한다.
    doc = Document(title="Legacy document")
    doc.file.save("legacy-document.txt", ContentFile(b"legacy document body\n"), save=True)
    Document.objects.filter(pk=doc.pk).update(
        created_at=datetime(2019, 5, 1, 9, 0, tzinfo=timezone.utc))
    cls.document = Document.objects.get(pk=doc.pk)

    # 옛 주소 리다이렉트 2건(페이지로, 바깥 주소로)
    Redirect.objects.create(old_path="/old-breads", redirect_page=breads_index)
    Redirect.objects.create(old_path="/old-menu", redirect_link="https://example.com/menu")
