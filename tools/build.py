"""Build both fully rendered profiles using only Python 3's standard library."""
import html
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://ningxin999.github.io/"
SITE_NAME = "Ningxin Yang"
PAGES = {"en": "", "zh-CN": "zh/"}
TEMPLATE = (ROOT / "tools/profile.html.in").read_text(encoding="utf-8")
PROFILES = [
    "https://orcid.org/0000-0001-7031-2307",
    "https://scholar.google.com/citations?user=u_USxLkAAAAJ",
    "https://www.linkedin.com/in/ningxin-yang-261134289/",
    "https://github.com/ningxin999",
]
DIRECTORY = "https://www.imperial.ac.uk/civil-engineering/people/research-students/#geotechnics"


def write(path, data):
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_bytes(data.rstrip().encode("utf-8") + b"\n")


def render(lang, path):
    cn = lang == "zh-CN"
    other = "en" if cn else "zh-CN"
    prefix = "../" if cn else ""
    url = SITE + path
    name, alternate = ("杨宁欣", "Ningxin Yang") if cn else ("Ningxin Yang", "杨宁欣")
    title = ("杨宁欣（Ningxin Yang）| 帝国理工学院岩土工程博士生个人主页" if cn else
             "Ningxin Yang (杨宁欣) | Geotechnical Engineering, Imperial College London")
    description = (
        "杨宁欣（Ningxin Yang）是英国帝国理工学院岩土工程方向博士研究生，研究计算岩土力学、序贯模型更新、不确定性量化与科学机器学习，应用涵盖城市隧道、深基坑和海上基础。个人主页收录论文、学术报告和访学经历。"
        if cn else
        "Ningxin Yang (杨宁欣) is a PhD researcher in geotechnical engineering at Imperial College London studying sequential model updating and uncertainty in geomechanics."
    )
    person = {
        "@type": "Person", "@id": SITE + "#person", "name": name, "alternateName": alternate,
        "givenName": "宁欣" if cn else "Ningxin", "familyName": "杨" if cn else "Yang",
        "url": SITE, "sameAs": PROFILES, "description": description,
        "jobTitle": "岩土工程方向博士研究生" if cn else "PhD Researcher in Geotechnical Engineering",
        "affiliation": {"@type": "CollegeOrUniversity", "name": "Imperial College London",
                        "alternateName": "帝国理工学院", "url": "https://www.imperial.ac.uk/"},
        "subjectOf": {"@type": "WebPage", "url": DIRECTORY},
        "knowsAbout": (["计算岩土力学", "不确定性量化", "序贯更新", "科学机器学习", "海洋岩土工程"]
                       if cn else ["Computational geomechanics", "Uncertainty quantification",
                       "Sequential updating", "Scientific machine learning", "Offshore geotechnics"]),
    }
    page = {
        "@context": "https://schema.org", "@type": "ProfilePage", "@id": url + "#profile",
        "url": url, "name": title, "inLanguage": lang, "description": description, "mainEntity": person,
        "isPartOf": {"@id": SITE + "#website"},
    }
    website = {
        "@context": "https://schema.org", "@type": "WebSite", "@id": SITE + "#website",
        "url": SITE, "name": SITE_NAME, "alternateName": ["杨宁欣", "Ningxin Yang (杨宁欣)"],
        "publisher": {"@id": SITE + "#person"},
    }
    markup = page if cn else [page, website]
    # A real link works for crawlers and for readers without JavaScript.
    body = TEMPLATE.replace("@OTHER@", "../" if cn else "zh/").replace("@OTHER_LANG@", other)
    body = body.replace("@SWITCH@", "English" if cn else "中文")
    body = re.sub(r'<span lang="(en|zh-CN)">((?:(?!<span).)*?)</span>',
                  lambda m: m[2] if m[1] == lang else "", body, flags=re.S)
    assert '<span lang="' not in body
    if cn:
        body = re.sub(r'(src|href)="(munich-\d.jpg|Ningxin-Yang-CV.pdf)"', r'\1="../\2"', body)
        body = re.sub(r'data-zh="([^"]+)"[^>]*?\baria-label="[^"]+"', r'aria-label="\1"', body)
        body = re.sub(r'aria-label="[^"]+" data-en="[^"]+" data-zh="([^"]+)"', r'aria-label="\1"', body)
        for original, translation in {
            "Sections": "导航", "Menu": "菜单", "Close": "关闭", "Ningxin Yang": "杨宁欣",
            "Publication categories": "按成果类型筛选", "Munich": "慕尼黑访学照片"
        }.items():
            body = body.replace('aria-label="'+original+'"', 'aria-label="'+translation+'"')
        body = body.replace("Fellow of the Royal Academy of Engineering", "英国皇家工程院院士")
    else:
        body = body.replace('aria-label="Munich"', 'aria-label="Munich research visit"')
    body = re.sub(r' data-(?:en|zh)="[^"]+"', "", body)
    body = re.sub(r'(<img [^>]+alt=")[^"]+("><span class="sr">[^<]+</span><span class="caption" hidden>)([^<]+)',
                  r'\1\3\2\3', body)
    body = body.replace('class="campus"', 'class="campus" title="' +
                        ('查看帝国理工学院岩土工程博士生名录' if cn else
                         'View Imperial’s Geotechnics research student directory') + '"')
    body = re.sub(r'data-name="([^"]+)" title="([^"]+)"', r'aria-label="\1 · \2" title="\2"', body)
    body = re.sub(r'(<a href="https://(?:scholar.google.com|www.linkedin.com/in/|github.com/)[^"]+"[^>]*?rel=")noopener', r'\1me noopener', body)
    old_link = "" if cn else """<script>
  // Preserve pre-existing Chinese links, including links to a section.
  const oldLink = new URL(location.href);
  if (['zh','zh-cn'].includes(oldLink.searchParams.get('lang')?.toLowerCase())) {
    oldLink.searchParams.delete('lang');
    location.replace(new URL('zh/' + oldLink.search + oldLink.hash, oldLink));
  }
</script>"""
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<meta name="author" content="{name}">
<meta name="msvalidate.01" content="C27DF3E61F11E8927250C8F88589A55F" />
<link rel="icon" href="{prefix}favicon.svg" type="image/svg+xml" sizes="any">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{SITE}">
<link rel="alternate" hreflang="zh-CN" href="{SITE}zh/">
<link rel="alternate" hreflang="x-default" href="{SITE}">
<link rel="me" href="{PROFILES[0]}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:type" content="profile">
<meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="{'zh_CN' if cn else 'en_GB'}">
<meta property="og:locale:alternate" content="{'en_GB' if cn else 'zh_CN'}">
<script type="application/ld+json">
{json.dumps(markup, ensure_ascii=False, indent=2)}
</script>
{old_link}
<link rel="stylesheet" href="{prefix}styles.css">
<script defer src="{prefix}site.js?v=2"></script>
</head>
{body}"""


for lang, path in PAGES.items():
    write(ROOT / path / "index.html", render(lang, path))
urls = "\n".join(f"  <url><loc>{SITE}{path}</loc></url>" for path in PAGES.values())
write(ROOT / "sitemap.xml", f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{urls}
</urlset>""")
