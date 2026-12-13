import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from urllib.parse import quote
import publish


def test_index_template_supports_system_dark_mode():
    """落地页跟随系统深色模式：颜色走变量，暗色下重设变量值。"""
    html = publish.build_index_html({})
    assert "color-scheme: light dark;" in html
    assert "@media (prefers-color-scheme: dark)" in html
    assert "background: var(--bg-page);" in html
    assert "color-scheme: light;" not in html


def test_publish_skips_tmp_images():
    """编码中断残留的 .tmp.png 不能当成品发布。"""
    assert publish.is_publishable_image("shot_00_00_55.avif")
    assert publish.is_publishable_image("shot_00_00_55.webp")
    assert publish.is_publishable_image("slide_007.png")
    assert not publish.is_publishable_image("shot_00_00_55.tmp.png")
    assert not publish.is_publishable_image("book.md")


def test_index_card_links_and_badges():
    manifest = {
        "BV1xx": {"folder": "示例书名", "title": "示例书名", "updated": "2026-01-02T03:04:05+08:00",
                  "corrected": True},
    }
    html = publish.build_index_html(manifest)
    assert f'href="{quote("示例书名")}/book.html"' in html
    assert "字幕对照" in html
    assert 'class="badge b0"' in html


def test_index_custom_title_and_repo_url():
    """书架页支持自定义标题与当前仓库链接，默认使用操作系统原理电子书架。"""
    default_html = publish.build_index_html({})
    assert "<title>操作系统原理电子书架</title>" in default_html
    assert "<h1>操作系统原理电子书架</h1>" in default_html
    assert 'href="https://github.com/magician20122/videobook"' in default_html

    custom_html = publish.build_index_html({}, title="自定义书架", repo_url="https://github.com/example/repo")
    assert "<title>自定义书架</title>" in custom_html
    assert "<h1>自定义书架</h1>" in custom_html
    assert 'href="https://github.com/example/repo"' in custom_html


def test_seq_ordering_supports_leading_and_bracket_numbers():
    assert publish._seq({"title": "01 - 绪论"}) == 1
    assert publish._seq({"title": "10 - 实验"}) == 10
    assert publish._seq({"title": "标题 [02-Raw]"}) == 2
    assert publish._seq({"title": "无编号标题"}) == 10**9
