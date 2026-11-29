#!/usr/bin/env python3
"""Publish only generated pages and the assets they reference, never source/backups."""
from pathlib import Path
from html import escape
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import re, shutil

ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'dist'
DOMAIN='https://watmediallc.com'
ROUTES=['system','work','work/davis-roofing','guarantee','about','book','thank-you','audit','audit-thanks','free-mockup','mockup-thanks','privacy','terms','booked']
PAGES=[Path('index.html'),Path('404.html')]+[Path(route)/'index.html' for route in ROUTES]
ALIASES={
 'contact.html':('book/index.html',301),'privacy-policy.html':('privacy/index.html',301),
 'terms-of-service.html':('terms/index.html',301),'free-mockup.html':('free-mockup/index.html',301),
 'thank-you.html':('thank-you/index.html',301),'meta-ads.html':('system/index.html#get-seen',301),
 'websites.html':('system/index.html#win-the-click',301),'videography.html':('system/index.html#get-seen',301),
 'social-media.html':('system/index.html#get-seen',301),'free-video.html':('book/index.html',302),
 'blog.html':('index.html',302)
}

def clean_url(path):
    return '/'+path.replace('index.html','')

redirects=['# Earlier page URLs; temporary redirects keep deferred offers reversible.']
# An alias named like a real page folder (thank-you.html vs thank-you/) must not exist as a file:
# Netlify would serve it at /thank-you and 301 /thank-you/ there. Those rely on the .html redirect only.
SHADOWING={old for old,(dest,_) in ALIASES.items() if old.removesuffix('.html')+'/index.html'==dest}
for old,(dest,status) in ALIASES.items():
    label='Continue to WAT Media'
    stub='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex,follow"><meta http-equiv="refresh" content="0;url='+escape(dest,quote=True)+'"><title>Page moved | WAT Media</title><link rel="canonical" href="'+DOMAIN+clean_url(dest)+'"></head><body><p><a href="'+escape(dest,quote=True)+'">'+label+'</a></p></body></html>\n'
    if old in SHADOWING:
        (ROOT/old).unlink(missing_ok=True)
        redirects.append('/'+old+' '+clean_url(dest)+' '+str(status))
        continue
    (ROOT/old).write_text(stub)
    redirects.extend(['/'+old+' '+clean_url(dest)+' '+str(status),'/'+old.removesuffix('.html')+' '+clean_url(dest)+' '+str(status)])
for route in ROUTES:
    redirects.append('/'+route+'/index.html /'+route+'/ 301')
redirects.append('/index.html / 301')
(ROOT/'_redirects').write_text('\n'.join(redirects)+'\n')
indexable=['','system/','work/','work/davis-roofing/','guarantee/','about/','book/']
(ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('  <url><loc>'+DOMAIN+'/'+p+'</loc></url>\n' for p in indexable)+'</urlset>\n')
(ROOT/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+DOMAIN+'/sitemap.xml\n')

if OUT.exists():shutil.rmtree(OUT)
OUT.mkdir()
assets=set()
class Sources(HTMLParser):
    def __init__(self,page):super().__init__();self.page=page
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        for name in ('src','poster','href'):
            value=attrs.get(name,'')
            parts=urlsplit(value)
            if not value or parts.scheme or parts.netloc or not parts.path:continue
            target=(self.page.parent/unquote(parts.path)).resolve()
            if target.is_relative_to(ROOT/'assets'):
                assert target.is_file(),target
                assets.add(target.relative_to(ROOT))
for page in PAGES:
    src=ROOT/page
    Sources(src).feed(src.read_text())
    out=OUT/page;out.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,out)
pending=list(assets)
while pending:
    path=pending.pop()
    if path.suffix!='.css':continue
    for value in re.findall(r'url\([\s\'"]*([^\)\'"\s]+)',(ROOT/path).read_text()):
        parts=urlsplit(value)
        if parts.scheme or parts.netloc or not parts.path:continue
        target=(ROOT/path.parent/unquote(parts.path)).resolve()
        assert target.is_relative_to(ROOT/'assets') and target.is_file(),target
        rel=target.relative_to(ROOT)
        if rel not in assets:assets.add(rel);pending.append(rel)
for path in assets:
    out=OUT/path;out.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/path,out)
for path in [*(a for a in ALIASES if a not in SHADOWING),'_redirects','robots.txt','sitemap.xml']:
    shutil.copy2(ROOT/path,OUT/path)
print('Exported '+str(len(PAGES))+' pages and '+str(len(assets))+' referenced assets to dist/.')
