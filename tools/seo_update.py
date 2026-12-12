# -*- coding: utf-8 -*-
"""検索公開の制御（毎日実行してOK・何度実行しても同じ結果）
使い方: python3 tools/seo_update.py <サイトフォルダ> [prelaunch|launch]
  モードは第2引数、省略時は <サイトフォルダ>/.seo-mode の内容（なければ prelaunch）
- prelaunch: 全ページ noindex、robots.txt は Disallow:/、sitemap は空に近い形
- launch   : 公開日を過ぎた記事・ページだけ index。公開日前の記事は noindex＋sitemapから除外。
             sitemap.xml / llms.txt / robots.txt を再生成。
日付は日本時間。テスト用に環境変数 TODAY=YYYY-MM-DD で上書き可。"""
import sys, os, re, glob, html, datetime
site = sys.argv[1]
mode = sys.argv[2] if len(sys.argv) > 2 else (open(os.path.join(site, '.seo-mode')).read().strip() if os.path.exists(os.path.join(site, '.seo-mode')) else 'prelaunch')
assert mode in ('prelaunch', 'launch')
today = os.environ.get('TODAY') or (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)).date().isoformat()
idx = open(os.path.join(site, 'index.html'), encoding='utf-8').read()
BASE = re.search(r'rel="canonical" href="(https://[^/"]+)/', idx).group(1)
NOIDX = '<meta name="robots" content="noindex,nofollow,noarchive">'
IDX = '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">'
ROB = re.compile(r'<meta name="robots" content="[^"]*">\n?')
PER_PAGE_LIST = 12

def read(p): return open(os.path.join(site, p), encoding='utf-8').read()
def pubdate(s):
    m = re.search(r'var P="(\d{4}-\d{2}-\d{2})"', s)
    return m.group(1) if m else None

pages = sorted(os.path.relpath(f, site).replace(os.sep, '/') for f in glob.glob(os.path.join(site, '**', '*.html'), recursive=True))
arts = {}
for p in pages:
    if re.fullmatch(r'articles/[^/]+/index\.html', p) and p != 'articles/index.html':
        s = read(p); d = pubdate(s)
        cat = re.search(r'href="\.\./\.\./categories/([^/]+)/index\.html"', s)
        arts[p] = {'d': d or '2000-01-01', 'cat': cat.group(1) if cat else None, 's': s}
pub = {p: a for p, a in arts.items() if a['d'] <= today}
cats_pub = {a['cat'] for a in pub.values()}

def should_index(p):
    if mode == 'prelaunch': return False
    if p == '404.html': return False
    if p in arts: return p in pub
    m = re.fullmatch(r'categories/([^/]+)/index\.html', p)
    if m: return m.group(1) in cats_pub
    if p == 'articles/page/2/index.html': return len(pub) > PER_PAGE_LIST
    return True

indexable = []
for p in pages:
    s = read(p); ok = should_index(p)
    s2 = ROB.sub('', s)
    s2 = s2.replace('<link rel="canonical"', (IDX if ok else NOIDX) + '\n<link rel="canonical"', 1)
    if s2 != s: open(os.path.join(site, p), 'w', encoding='utf-8').write(s2)
    if ok: indexable.append(p)

def url(p):
    return BASE + '/' + ('' if p == 'index.html' else p[:-len('index.html')])
def lastmod(p):
    if p in arts: return arts[p]['d']
    return max([a['d'] for a in pub.values()] or [today])
if mode == 'launch':
    order = ['index.html'] + sorted(x for x in indexable if x not in arts and x != 'index.html') + sorted((x for x in indexable if x in arts), key=lambda x: arts[x]['d'], reverse=True)
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join('<url><loc>%s</loc><lastmod>%s</lastmod></url>\n' % (url(p), lastmod(p)) for p in order) + '</urlset>\n'
    rob = 'User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n' % BASE
    ll = '# イセロインテグレス\n\n> 医療法人インテグレス理事長・伊勢呂 哲也が発信する、ED・AGA・再生医療・腸内細菌の解説サイト。中学生にも分かる言葉で、結論から先に書いています。\n\n## 記事\n'
    for p in sorted(pub, key=lambda x: pub[x]['d'], reverse=True):
        s = pub[p]['s']
        t = html.unescape(re.search(r'<title>(.*?)</title>', s).group(1)).split('｜')[0]
        d = html.unescape(re.search(r'name="description" content="([^"]*)"', s).group(1))
        ll += '- [%s](%s): %s\n' % (t, url(p), d)
    ll += '\n## サイトについて\n- [運営情報](%s/about/)\n- [プライバシーポリシー](%s/privacy/)\n' % (BASE, BASE)
else:
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n</urlset>\n'
    rob = 'User-agent: *\nDisallow: /\n'; ll = None
open(os.path.join(site, 'sitemap.xml'), 'w', encoding='utf-8').write(sm)
open(os.path.join(site, 'robots.txt'), 'w', encoding='utf-8').write(rob)
if ll: open(os.path.join(site, 'llms.txt'), 'w', encoding='utf-8').write(ll)
open(os.path.join(site, '.seo-mode'), 'w').write(mode + '\n')
print('%s / today=%s: index対象 %d / %d ページ（公開済み記事 %d / %d）' % (mode, today, len(indexable), len(pages), len(pub), len(arts)))
