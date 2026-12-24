#!/usr/bin/env python3
"""협력업체용 「주간 안전 착안사항」 두 화면을 게시용으로 넣는다.

사용법:
    python3 tools/publish.py "<배전 화면.html>" "<송변전 화면.html>"

하는 일: 각 화면의 <head>에 카톡 미리보기 정보(제목·설명·그림)를 넣어
baejeon/index.html, songbyeon/index.html 로 저장한다. 그 뒤 commit, push 하면
같은 주소에 새 내용이 반영된다.
"""
import pathlib
import re
import sys

BASE = "https://baejp881108-star.github.io/safety-weekly"
ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = [
    ("baejeon", "배전"),
    ("songbyeon", "송변전"),
]
DESC = "이번 주 안전점검 주요 지적사항을 사진으로 확인하세요."
MARK = "<!-- preview -->"


def head_tags(slug, name):
    title = f"[{name}] 주간 안전 착안사항"
    return "\n".join([
        MARK,
        f"<title>{title}</title>",
        f'<meta name="description" content="{DESC}">',
        '<meta name="robots" content="noindex,nofollow">',
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="주간 안전 착안사항">',
        f'<meta property="og:title" content="{title}">',
        f'<meta property="og:description" content="{DESC}">',
        f'<meta property="og:url" content="{BASE}/{slug}/">',
        f'<meta property="og:image" content="{BASE}/{slug}/preview.png">',
        '<meta property="og:image:width" content="800">',
        '<meta property="og:image:height" content="400">',
        '<meta name="twitter:card" content="summary_large_image">',
        MARK,
    ])


def build(src, slug, name):
    html = pathlib.Path(src).read_text(encoding="utf-8")
    if f'data-scope="{name}"' not in html:
        sys.exit(f"{src}: {name} 화면이 아닙니다. 순서(배전, 송변전)를 확인하세요.")
    for banned in ("gdToolkit", "gdLedger", "application/json"):
        if banned in html:
            sys.exit(f"{src}: 관리자용 자료({banned})가 들어 있어 게시하지 않습니다.")
    # 이전에 넣은 미리보기 정보와 원래 <title>을 지우고 새로 넣는다.
    html = re.sub(re.escape(MARK) + r".*?" + re.escape(MARK) + r"\n?", "", html, flags=re.S)
    html = re.sub(r"<title>.*?</title>\n?", "", html, count=1, flags=re.S)
    html, n = re.subn(r'(<meta name="viewport"[^>]*>\n?)',
                      lambda m: m.group(1) + head_tags(slug, name) + "\n", html, count=1)
    if n != 1:
        sys.exit(f"{src}: <head> 구조가 달라 미리보기 정보를 넣지 못했습니다.")
    out = ROOT / slug / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"{name}: {out.relative_to(ROOT)} ({len(html) // 1024} KB) -> {BASE}/{slug}/")


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    for src, (slug, name) in zip(sys.argv[1:], PAGES):
        build(src, slug, name)


if __name__ == "__main__":
    main()
