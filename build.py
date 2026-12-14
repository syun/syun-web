#!/usr/bin/env python3
"""src/ から docs/ を生成する。使い方: python3 build.py"""
import html
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "src")
OUT = os.path.join(HERE, "docs")

SITE = "Syun"
TAGLINE = "We provide professional Internet solution for you to smile."
# 404 ページ用のサイトの置き場所。独自ドメインやユーザサイトなら "/"、
# https://<user>.github.io/<repo>/ で公開するなら "/<repo>/" にする。
BASE = "/"
# GitHub Pages の独自ドメイン(docs/CNAME に書き出す)
DOMAIN = "syun.com"

# (出力パス, src/pages のファイル, タイトル, 親の出力パス)
PAGES = [
    ("", "home.html", None, None),
    ("development/", "development.html", "Development", None),
    ("development/search-engine/", "search-engine.html", "サーチエンジン", "development/"),
    ("development/affiliate-shop/", "affiliate-shop.html", "仮想ショッピングサイト（アフィリエイトサイト）の構築", "development/"),
    ("development/heatmap/", "heatmap.html", "ヒートマップ", "development/"),
    ("development/epg-datacast/", "epg-datacast.html", "電波の隙間を使った番組表配信システムへのデータ送信", "development/"),
    ("development/vista-gadget/", "vista-gadget.html", "Microsoft Vistaサイドバーガジェット", "development/"),
    ("development/race-info/", "race-info.html", "レース情報提供サイト", "development/"),
    ("aws/", "aws.html", "Syun + Amazon Web Service(AWS)", None),
    ("recruit/", "recruit.html", "Recruit", None),
    ("contact/", "contact.html", "Contact us", None),
    ("privacy/", "privacy.html", "個人情報の取り扱いについて", None),
]
# 現行サイトと同じく、メニューに出すのは Contact us だけ(他のページは URL 直指定で開く)
NAV = [("contact/", "Contact us")]


def read(*parts):
    with open(os.path.join(SRC, *parts), encoding="utf-8") as f:
        return f.read()


def render(template, path, title, parent, content, root):
    nav = "\n".join(
        '    <a href="%s%s"%s>%s</a>'
        % (root, href, ' class="current"' if path.startswith(href) else "", html.escape(label))
        for href, label in NAV
    )
    values = {
        "head_title": "%s | %s" % (title, SITE) if title else "%s | %s" % (SITE, TAGLINE),
        "description": TAGLINE,
        "nav": nav,
        "heading": '<div class="page">\n<h1>%s</h1>\n' % html.escape(title) if title else "",
        "content": content,
        "closing": "</div>" if title else "",
    }
    page = template
    for key, value in values.items():
        page = page.replace("{{%s}}" % key, value)
    return page.replace("{{root}}", root)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    shutil.copytree(os.path.join(SRC, "assets"), os.path.join(OUT, "assets"))
    template = read("template.html")
    for path, source, title, parent in PAGES:
        root = "../" * path.count("/") or "./"
        page = render(template, path, title, parent, read("pages", source), root)
        write(os.path.join(OUT, path, "index.html"), page)
    notfound = '<p>お探しのページは見つかりませんでした。</p>\n<p><a href="{{root}}">トップページへ</a></p>\n'
    write(os.path.join(OUT, "404.html"), render(template, "404", "ページが見つかりません", None, notfound, BASE))
    write(os.path.join(OUT, "CNAME"), DOMAIN + "\n")
    # Jekyll の処理を止めて、docs/ をそのまま配信させる
    write(os.path.join(OUT, ".nojekyll"), "")
    print("built %d pages -> %s" % (len(PAGES) + 1, OUT))


if __name__ == "__main__":
    main()
