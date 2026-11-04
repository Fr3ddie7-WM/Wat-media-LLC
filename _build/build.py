#!/usr/bin/env python3
"""Builds index.html from Freddie's studio_05 design + the site plan content.
Source design is kept untouched in _build/design-05.html. Run: python3 _build/build.py"""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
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

PH = '<span class="ph">Placeholder</span>'

# ---------- head ----------
R('<title>WAT Media — Get More Leads. Or It’s Free.</title>',
  '<title>WAT Media | Get more leads, or you don’t pay</title>')
R('content="WAT Media builds the websites, advertising, video, automations and review systems that help businesses generate and convert more leads."',
  'content="Ads, a website and automatic follow-up for local businesses in the Shenandoah Valley, all run by one team. Get more leads, or you don’t pay."')

# extra icons
R('<symbol id="infinity"',
  '<symbol id="phone" viewBox="0 0 24 24"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/></symbol>'
  '<symbol id="phone-missed" viewBox="0 0 24 24"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2M16 3l5 5m0-5-5 5"/></symbol>'
  '<symbol id="file" viewBox="0 0 24 24"><path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9l-6-6Z"/><path d="M14 3v6h6M8 13h8M8 17h5"/></symbol>'
  '<symbol id="infinity"')

# ---------- nav (plan: How It Works · Work · Guarantee · About + Book a free call) ----------
NAV = '<a href="#how">How It Works</a><a href="#work">Work</a><a href="#guarantee">Guarantee</a><a href="about.html">About</a>'
R('<nav class="desktop-nav" aria-label="Main navigation"><a href="#services">Services</a><a href="#process">How It Works</a><a href="#work">Our Work</a><a href="#faq">FAQs</a></nav>',
  f'<nav class="desktop-nav" aria-label="Main navigation">{NAV}</nav>')
R('<a class="btn btn-primary header-cta" href="#contact">Get More Leads <svg class="icon"><use href="#arrow"/></svg></a>',
  '<a class="btn btn-primary header-cta" href="#book">Book a free call <svg class="icon"><use href="#arrow"/></svg></a>')
R('<nav class="mobile-menu" id="mobileMenu" aria-label="Mobile navigation"><a href="#services">Services</a><a href="#process">How It Works</a><a href="#work">Our Work</a><a href="#faq">FAQs</a><a href="#contact">Get More Leads</a></nav>',
  f'<nav class="mobile-menu" id="mobileMenu" aria-label="Mobile navigation">{NAV}<a href="#book">Book a free call</a></nav>')

# ---------- hero ----------
R('<div class="eyebrow"><span class="tiny-dot"></span> Your complete marketing system</div>',
  '<div class="eyebrow guarantee-badge"><svg class="icon"><use href="#shield"/></svg>30-Day Lead Guarantee</div>')
R('<h1 id="heroHeading">Get More Leads.<br><span class="blue-phrase">Or It’s Free.</span></h1>',
  '<h1 id="heroHeading">Get more leads,<br><span class="blue-phrase">or you don’t pay.</span></h1>')
R('<p class="hero-lede">Websites, ads, video, and automated follow-up. One connected system that turns attention into customers.</p>',
  '<p class="hero-lede">Ads, a website and automatic follow-up for local businesses, all run by one team right here in the Shenandoah Valley.</p>')
R('<div class="hero-actions"><a class="btn btn-primary" href="#contact">Get My Free Growth Plan <svg class="icon"><use href="#arrow"/></svg></a></div>',
  '<div class="hero-actions"><a class="btn btn-primary" href="#book">Book a free strategy call <svg class="icon"><use href="#arrow"/></svg></a><a class="text-link" href="#audit">Not ready? Get a free lead leak audit</a></div>'
  '<p class="hero-terms">Free · No pressure · Month to month</p>')
R('<p class="hero-note">Offer eligibility and guarantee terms to be confirmed before launch.</p>',
  f'<!-- PLACEHOLDER: guarantee wording, confirm after the service-agreement review --><p class="hero-note">Miss your 30-day lead target and your fee pauses until you hit it. Ad spend not included. {PH}</p>')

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
    'proof.html', 'signature.html', 'problem.html', 'how.html', 'midcta.html',
    'included.html', 'guarantee.html', 'work.html', 'audit.html', 'faq.html', 'book.html'])
s = s[:start] + body + s[end:]

# hero is followed by the proof strip; the old hero closing stays intact
R('<footer class="site-footer">', section('mobilebar.html') + '  <footer class="site-footer">')
# footer
fs = s.index('<footer class="site-footer">'); fe = s.index('</footer>') + len('</footer>')
s = s[:fs] + section('footer.html').strip() + s[fe:]

# ---------- styles + script ----------
R('\n  </style>', '\n' + section('studio06.css') + '\n  </style>')
# reel: play the real video with the existing play button
R("reelPlay.addEventListener('click',()=>{const playing=reel.classList.toggle('is-playing');reelPlay.setAttribute('aria-label',playing?'Pause animated Reel concept':'Play animated Reel concept');",
  "const reelVid=document.getElementById('reelVid');reelPlay.addEventListener('click',()=>{const playing=reel.classList.toggle('is-playing');if(reelVid){playing?reelVid.play().catch(()=>{}):reelVid.pause()}reelPlay.setAttribute('aria-label',playing?'Pause reel':'Play reel');")
R("if(selected!==2){reel.classList.remove('is-playing');reelPlay.setAttribute('aria-label','Play animated Reel concept');",
  "if(selected!==2){reel.classList.remove('is-playing');const rv=document.getElementById('reelVid');if(rv)rv.pause();reelPlay.setAttribute('aria-label','Play reel');")
old_form = s[s.index("      const form=document.getElementById('leadForm')"):s.index("      document.getElementById('year')")]
s = s.replace(old_form, section('studio06.js'))

open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(s)
left = len(re.findall(r'class="ph"', s))
print(f'ok · {left} visible placeholders')
