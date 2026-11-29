#!/usr/bin/env python3
"""Builds index.html from Freddie's studio_05 design + the site plan content.
Source design is kept untouched in _build/design-05.html. Run: python3 _build/build.py"""
import os, re, json
from components import request_form
from css_tools import gate_hover
from tracking import head_tags, body_end_tags
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CONFIG = json.loads(open(os.path.join(HERE,'site_config.json'),encoding='utf-8').read())
s = open(os.path.join(HERE, 'design-05.html'), encoding='utf-8').read()

def R(old, new, count=1):
    global s
    n = s.count(old)
    assert n >= 1, f"not found: {old[:90]!r}"
    if count == 1:
        assert n == 1, f"found {n}x: {old[:90]!r}"
    s = s.replace(old, new)

def section(name):
    return open(os.path.join(HERE, 'parts', name), encoding='utf-8').read()

# ---------- head ----------
R('<title>WAT Media — Get More Leads. Or It’s Free.</title>',
  '<title>WAT Media | Marketing for Home-Service Businesses in the Shenandoah Valley</title>')
R('content="WAT Media builds the websites, advertising, video, automations and review systems that help businesses generate and convert more leads."',
  'content="Meta ads, websites, video and automatic follow-up for home-service businesses in the Shenandoah Valley. Built and managed by WAT Media."')

# extra icons
R('<symbol id="infinity"',
  '<symbol id="phone" viewBox="0 0 24 24"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/></symbol>'
  '<symbol id="phone-missed" viewBox="0 0 24 24"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2M16 3l5 5m0-5-5 5"/></symbol>'
  '<symbol id="file" viewBox="0 0 24 24"><path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9l-6-6Z"/><path d="M14 3v6h6M8 13h8M8 17h5"/></symbol>'
  '<symbol id="infinity"')

# ---------- nav (plan: How It Works · Work · Guarantee · About + Book a free call) ----------
R('<body>', '<body id="top">')
R('<header class="site-header" id="top">', '<header class="site-header" id="siteHeader">')
R('<button class="mobile-menu-toggle" id="menuToggle"', '<button class="mobile-menu-toggle" type="button" id="menuToggle"')
NAV = '<a href="#how">How It Works</a><a href="#work">Work</a><a href="#guarantee">Guarantee</a><a href="#founder">About</a>'
R('<nav class="desktop-nav" aria-label="Main navigation"><a href="#services">Services</a><a href="#process">How It Works</a><a href="#work">Our Work</a><a href="#faq">FAQs</a></nav>',
  f'<nav class="desktop-nav" aria-label="Main navigation">{NAV}</nav>')
R('<a class="btn btn-primary header-cta" href="#contact">Get More Leads <svg class="icon"><use href="#arrow"/></svg></a>',
  '<a class="btn btn-primary header-cta" href="#book">Book a free call <svg class="icon"><use href="#arrow"/></svg></a>')
R('<nav class="mobile-menu" id="mobileMenu" aria-label="Mobile navigation"><a href="#services">Services</a><a href="#process">How It Works</a><a href="#work">Our Work</a><a href="#faq">FAQs</a><a href="#contact">Get More Leads</a></nav>',
  f'<nav class="mobile-menu" id="mobileMenu" aria-label="Mobile navigation">{NAV}<a class="btn btn-primary mobile-menu-cta" href="#book">Book a free call</a></nav>')

# ---------- hero ----------
R('<div class="eyebrow"><span class="tiny-dot"></span> Your complete marketing system</div>',
  '<div class="eyebrow guarantee-badge">Marketing for home-service businesses</div>')
R('<h1 id="heroHeading">Get More Leads.<br><span class="blue-phrase">Or It’s Free.</span></h1>',
  '<h1 id="heroHeading">More local leads.<br><span class="blue-phrase">Less chasing.</span></h1>')
R('<p class="hero-lede">Websites, ads, video, and automated follow-up. One connected system that turns attention into customers.</p>',
  '<p class="hero-lede">Meta ads, websites and automatic follow-up for contractors in the Shenandoah Valley. Built and managed by WAT Media.</p>')
R('<div class="hero-actions"><a class="btn btn-primary" href="#contact">Get My Free Growth Plan <svg class="icon"><use href="#arrow"/></svg></a></div>',
  section('hero-actions.html') + section('proof.html'))
R('<p class="hero-note">Offer eligibility and guarantee terms to be confirmed before launch.</p>',
  '')

# hero dashboard: real work in the website + video panels
R('<div class="site-preview-art"></div>',
  '<div class="site-preview-art"><img src="assets/portfolio-home-services-v4.webp" alt="" loading="lazy"></div>')
R('<div class="reel-building"></div>',
  '<video class="reel-vid" id="reelVid" src="assets/work/reel-crew.mp4" poster="assets/work/reel-crew.webp" muted loop playsinline preload="none"></video>')
R('Your next customer<br>is watching.<small>WAT MEDIA / VIDEO CONCEPT</small>', 'Davis Roofing<br>&amp; Exteriors<small>FILMED BY WAT MEDIA</small>')
R('<div class="reel-note">Animated mockup; no real client footage.</div>', '<div class="reel-note">Real footage, filmed on a Davis Roofing job.</div>')
R('aria-label="Animated example of a vertical Reel preview"', 'aria-label="Reel filmed for Davis Roofing &amp; Exteriors"')
R("aria-label=\"Play animated Reel concept\"", "aria-label=\"Play reel\"")

# ---------- swap the body sections ----------
start = s.index('    <section class="system-section section" id="process">')
end = s.index('  </main>')
body = ''.join(section(n) for n in [
    'signature.html', 'work.html', 'how.html', 'midcta.html',
    'included.html', 'guarantee.html', 'founder.html', 'audit.html', 'faq.html', 'book.html'])
body = body.replace('[[CALL_FORM]]',request_form(CONFIG,'call','home-call'))
s = s[:start] + body + s[end:]

# Client proof sits inside the hero; the overview follows the dashboard.
R('<footer class="site-footer">', section('mobilebar.html') + '  <footer class="site-footer">')
# footer
fs = s.index('<footer class="site-footer">'); fe = s.index('</footer>') + len('</footer>')
s = s[:fs] + section('footer.html').strip() + s[fe:]

# ---------- search and sharing ----------
R('  <link rel="preconnect" href="https://fonts.googleapis.com" />',
  '<link rel="canonical" href="https://watmediallc.com/" />\n'
  '  <link rel="icon" href="assets/favicon.svg" type="image/svg+xml" />\n'
  '  <link rel="icon" href="assets/favicon-48.png" sizes="48x48" type="image/png" />\n'
  '  <link rel="apple-touch-icon" href="assets/apple-touch-icon.png" />\n'
  '  <meta property="og:type" content="website" />\n'
  '  <meta property="og:url" content="https://watmediallc.com/" />\n'
  '  <meta property="og:title" content="WAT Media | More local leads. Less chasing." />\n'
  '  <meta property="og:description" content="Meta ads, websites and automatic follow-up for home-service businesses in the Shenandoah Valley." />\n'
  '  <meta property="og:image" content="https://watmediallc.com/assets/work/contact-gable.webp" />\n'
  '  <meta property="og:image:alt" content="On location with Davis Roofing &amp; Exteriors, filmed by WAT Media" />\n'
  '  <meta name="twitter:card" content="summary_large_image" />\n'
  '  <script type="application/ld+json">{"@context":"https://schema.org","@type":"Organization","name":"WAT Media LLC","url":"https://watmediallc.com/","email":"freddie@watmediallc.com","telephone":"+1-540-849-5280"}</script>\n'
  '  <link rel="preconnect" href="https://fonts.googleapis.com" />')
R('<meta name="theme-color" content="#f9fbff" />', '<meta name="theme-color" content="#fffdf7" />')

# ---------- styles + script ----------
R('\n  </style>', '\n' + section('studio06.css') + '\n' + section('navigation.css') + '\n  </style>')
# Existing mobile navigation receives dismissal and focus behavior for its floating panel.
nav_start = s.index("      const menuButton=document.getElementById('menuToggle')")
nav_end = s.index("      document.documentElement.classList.add('motion-ready')", nav_start)
s = s[:nav_start] + section('navigation.js') + s[nav_end:]
# reel: play the real video with the existing play button
R("reelPlay.addEventListener('click',()=>{const playing=reel.classList.toggle('is-playing');reelPlay.setAttribute('aria-label',playing?'Pause animated Reel concept':'Play animated Reel concept');",
  "const reelVid=document.getElementById('reelVid');reelPlay.addEventListener('click',()=>{const playing=reel.classList.toggle('is-playing');if(reelVid){playing?reelVid.play().catch(()=>{}):reelVid.pause()}reelPlay.setAttribute('aria-label',playing?'Pause reel':'Play reel');")
R("if(selected!==2){reel.classList.remove('is-playing');reelPlay.setAttribute('aria-label','Play animated Reel concept');",
  "if(selected!==2){reel.classList.remove('is-playing');const rv=document.getElementById('reelVid');if(rv)rv.pause();reelPlay.setAttribute('aria-label','Play reel');")
old_form = s[s.index("      const form=document.getElementById('leadForm')"):s.index("      document.getElementById('year')")]
s = s.replace(old_form, section('studio06.js'))

# Connect the approved homepage to the supporting pages without changing its layout.
page_links = {'#how':'system/index.html','#work':'work/index.html',
              '#guarantee':'guarantee/index.html','#founder':'about/index.html',
              '#book':'book/index.html','#audit':'audit/index.html',
              'privacy-policy.html':'privacy/index.html','terms-of-service.html':'terms/index.html'}
s = re.sub(r'href="([^"]+)"',lambda m:'href="'+page_links.get(m.group(1),m.group(1))+'"',s)
s = s.replace('<body id="top">','<body id="top" data-page="home">')
s = s.replace('</head>',head_tags(CONFIG)+'\n'
              '<link rel="stylesheet" href="assets/css/pages.css">\n'
              '<link rel="stylesheet" href="assets/css/mobile.css">\n'
              '<script src="assets/js/site-config.js" defer></script>\n'
              '<script src="assets/js/site.js" defer></script>\n</head>')
s = s.replace('>Privacy</a>',' data-privacy-link>Privacy</a>')
s = s.replace('</footer>','<div class="container"><button class="cookie-settings" data-cookie-settings hidden>Analytics choices</button></div></footer>')
# Mobile interaction and contact flow; the desktop hero composition is retained.
s = s.replace('content="width=device-width, initial-scale=1"','content="width=device-width, initial-scale=1, viewport-fit=cover, interactive-widget=resizes-content"')
s = s.replace('<meta name="theme-color" content="#fffdf7" />','<meta name="theme-color" content="#fffdf7" /><meta name="color-scheme" content="light">')
s = s.replace('<section class="hero"','<section data-cta-location="hero" class="hero"')
s = s.replace('Book a free strategy call','Request a free strategy call').replace('Book a free call','Request a free call').replace('Book a call','Request a call')
s = s.replace('data-booking-link','data-request-link')
s = s.replace('class="btn btn-primary" href="book/index.html"','class="btn btn-primary" data-request-link href="book/index.html"')
s = s.replace("const reduceMotion=window.matchMedia('(prefers-reduced-motion: reduce)');","const reduceMotion=window.matchMedia('(prefers-reduced-motion: reduce)');const compactDashboard=window.matchMedia('(max-width: 1020px)');")
s = s.replace('paused=reduceMotion.matches,hovered=false','paused=reduceMotion.matches||compactDashboard.matches,hovered=false')
s = s.replace('function updateLightVisibility()',"function updateTabOrientation(){const list=document.querySelector('.dash-tabs');if(list)list.setAttribute('aria-orientation',compactDashboard.matches?'horizontal':'vertical')}updateTabOrientation();compactDashboard.addEventListener?.('change',event=>{updateTabOrientation();if(event.matches){paused=true;updateToggle();stopTimer()}});function updateLightVisibility()")
s = s.replace('if(!paused&&!hovered&&!focused&&!document.hidden&&!reduceMotion.matches)', 'if(!paused&&!hovered&&!focused&&!document.hidden&&!reduceMotion.matches&&dashboardInView)')
s = s.replace('dashboardInView=entries[0].isIntersecting;updateLightVisibility()', 'dashboardInView=entries[0].isIntersecting;updateLightVisibility();resetTimer()')
labels={'websites':'Websites','ads':'Meta ads','video':'Video','crm':'Follow-up','reviews':'Reviews'}
def short_tab(match):
    opening,icon,label=match.groups()
    tab=re.search(r'data-tab="([^"]+)"',opening).group(1)
    return opening+icon+labels[tab]+'</button>'
s = re.sub(r'(<button[^>]*class="dash-tab"[^>]*>)(<svg[\s\S]*?</svg>)([^<]*)</button>',short_tab,s)
s = re.sub(r'<style>([\s\S]*?)</style>',lambda m:'<style>'+gate_hover(m.group(1))+'</style>',s)
if '<iframe' in s and 'https://link.msgsndr.com/js/form_embed.js' not in s:
    s = s.replace('</body>','<script src="https://link.msgsndr.com/js/form_embed.js" defer></script></body>')

assert s.count('</body>')==1
s = s.replace('</body>',body_end_tags(CONFIG)+'</body>')
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(s)
left = len(re.findall(r'class="ph"', s))
print(f'ok · {left} visible placeholders')
