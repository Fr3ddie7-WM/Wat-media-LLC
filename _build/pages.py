#!/usr/bin/env python3
"""Build the supporting pages from the approved homepage shell and editable content."""
from pathlib import Path
from html import escape
import re, json
from components import request_form
from tracking import head_tags, body_end_tags

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / '_build'
CONFIG = json.loads((BUILD / 'site_config.json').read_text())
HOME = (ROOT / 'index.html').read_text()
DOMAIN = 'https://watmediallc.com'
ROUTES = {
    'home':'index.html', 'system':'system/index.html', 'work':'work/index.html',
    'davis':'work/davis-roofing/index.html', 'guarantee':'guarantee/index.html',
    'about':'about/index.html', 'book':'book/index.html', 'thank-you':'thank-you/index.html',
    'audit':'audit/index.html', 'audit-thanks':'audit-thanks/index.html',
    'free-mockup':'free-mockup/index.html', 'mockup-thanks':'mockup-thanks/index.html',
    'privacy':'privacy/index.html', 'terms':'terms/index.html', '404':'404.html',
    'booked':'booked/index.html'
}
META = {
 'system':('How It Works | WAT Media, Shenandoah Valley','See how WAT Media connects Meta ads, websites, video and follow-up for home-service businesses in the Shenandoah Valley.'),
 'work':('Our Work | WAT Media, Shenandoah Valley','Explore real video, website and Meta advertising projects for Davis Roofing, Gilliams Pressure Washing and other WAT Media clients.'),
 'davis':('Davis Roofing Project | WAT Media','A look at the website, Meta ads, on-site video and lead tracking work for Davis Roofing & Exteriors in Staunton, Virginia.'),
 'guarantee':('The 30-Day Lead Guarantee | WAT Media','Read what counts as a lead, when the 30-day clock starts and how the 30-day free trial and billing work. Ad spend is separate.'),
 'about':('Meet Freddie Watkins | WAT Media','Meet Freddie, the person behind WAT Media. Video, websites, Meta ads and follow-up for home-service businesses in the Shenandoah Valley.'),
 'book':('Request a Free Strategy Call | WAT Media','Talk with Freddie about your lead target, service area, ad budget and monthly plan. Request your free WAT Media strategy call.'),
 'thank-you':('Your Next Steps | WAT Media','What to have ready for your WAT Media strategy call, and how to get in touch with Freddie.'),
 'audit':('Free Lead Leak Audit | WAT Media','Request a free review of your Google profile, website, Meta ads and follow-up. Get a short video showing what to fix first.'),
 'audit-thanks':('Your Audit Request | WAT Media','Next steps for your free WAT Media lead audit.'),
 'free-mockup':('Free Homepage Mockup | WAT Media','See what a clearer homepage could look like for your home-service business. Request a free custom homepage mockup from WAT Media.'),
 'mockup-thanks':('Your Mockup Request | WAT Media','Next steps for your free WAT Media homepage mockup.'),
 'booked':('Your Call Is Booked | WAT Media','Your WAT Media strategy call is booked. Here’s what to have ready.'),
 'privacy':('Privacy Policy | WAT Media LLC','How WAT Media LLC collects, uses and protects information from its website, forms, chat, text messages and analytics, and the choices you have.'),
 'terms':('Terms of Service | WAT Media LLC','Terms for using watmediallc.com and working with WAT Media LLC: services, the 30-day lead guarantee, payments, ownership and text messaging.'),
 '404':('Page Not Found | WAT Media','Find your way back to WAT Media or request a free strategy call.')
}
LANDING = {'audit','free-mockup','audit-thanks','mockup-thanks','thank-you','booked'}
NOINDEX = LANDING | {'privacy','terms','404'}
LEAD_TYPES = {'thank-you':'call','audit-thanks':'audit','mockup-thanks':'mockup'}
home_style = re.search(r'<style>([\s\S]*?)</style>',HOME).group(1)
(ROOT/'assets/css/site-theme.css').write_text(home_style+'\n')
svg_start = HOME.index('<svg aria-hidden="true" width="0"')
symbols = HOME[svg_start:HOME.index('</svg>',svg_start)+6]
header = re.search(r'<header class="site-header"[\s\S]*?</header>',HOME).group()
footer = (BUILD/'parts/footer.html').read_text()
navigation = (BUILD/'parts/navigation.js').read_text()
(ROOT/'assets/js/navigation.js').write_text(navigation)
(ROOT/'assets/js/site-config.js').write_text('window.WAT_SITE_CONFIG = '+json.dumps(CONFIG,indent=2)+';\n')

def plain(text):
    return re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',text)).strip()

def prefix(key):
    return '../' * (len(Path(ROUTES[key]).parts)-1)

def url(current,key):
    route,sep,fragment = key.partition('#')
    if route == 'top': return '#top'
    route = route or 'home'
    result = prefix(current)+ROUTES[route]
    return result+('#'+fragment if sep else '')

def asset(current,path):
    return prefix(current)+'assets/'+path

def public_url(key):
    if key=='home': return DOMAIN+'/'
    if key=='404': return DOMAIN+'/404'
    return DOMAIN+'/'+str(Path(ROUTES[key]).parent)+'/'

def convert_shell(current,html):
    mapping={'#how':'system','#work':'work','#guarantee':'guarantee','#founder':'about','#book':'book','#audit':'audit','#included':'home#included','#faq':'home#faq','privacy-policy.html':'privacy','terms-of-service.html':'terms'}
    mapping.update({path:key for key,path in ROUTES.items()})
    html=html.replace('class="brand" href="#top"','class="brand" href="index.html"')
    def replace(match):
        value=match.group(1)
        return 'href="'+(url(current,mapping[value]) if value in mapping else value)+'"'
    html=re.sub(r'href="([^"]+)"',replace,html)
    active=url(current,'work' if current=='davis' else current)
    html=html.replace('href="'+active+'"','href="'+active+'" aria-current="page"')
    return html

def lead_form(current,kind,suffix):
    return request_form(CONFIG,kind,suffix,prefix(current))

def cta(current,heading='Let’s plan your next leads.',copy='Talk with Freddie about your business, your service area and the jobs you want more of.'):
    return '<section data-cta-location="bottom" class="page-band"><div class="page-band-inner"><div><h2>'+heading+'</h2><p>'+copy+'</p></div><div class="page-actions"><a class="btn btn-primary" data-request-link href="'+url(current,'book')+'">Request a free strategy call <svg class="icon"><use href="#arrow"/></svg></a><a class="text-link" href="'+url(current,'audit')+'">Get a free lead audit</a></div></div></section>'

def expand(current,text):
    def macro(match):
        kind,value=match.group(1),match.group(2)
        if kind=='URL':return url(current,value)
        if kind=='ASSET':return asset(current,value)
        if kind=='CALENDAR':return escape(CONFIG['calendar'][value],quote=True)
        if kind=='FORM':
            form_kind,suffix=value.split(':')
            return lead_form(current,form_kind,suffix)
        if kind=='REUSE':
            body=(BUILD/'parts'/value).read_text()
            body=re.sub(r'(src|poster)="assets/([^"]+)"',lambda m:m.group(1)+'="'+asset(current,m.group(2))+'"',body)
            return convert_shell(current,body)
        if kind=='CTA':return cta(current,value or 'Let’s plan your next leads.')
        raise ValueError(kind)
    result=re.sub(r'\[\[([A-Z]+):([^\]]*)\]\]',macro,text)
    assert '[[' not in result
    return result

def render(key,body):
    body=body.replace('<section class="page-hero','<section data-cta-location="hero" class="page-hero')
    title,description=META[key]
    social='work/freddie-square.webp' if key in {'about','book'} else 'work/contact-gable.webp'
    data={'@context':'https://schema.org','@type':'ProfessionalService','name':'WAT Media LLC','url':DOMAIN+'/','email':CONFIG['contact']['email'],'telephone':CONFIG['contact']['phone'],'areaServed':[{'@type':'AdministrativeArea','name':'Virginia'},{'@type':'Place','name':'Shenandoah Valley'}]}
    nav=convert_shell(key,header)
    if key in LANDING:
        brand=re.search(r'<a class="brand"[\s\S]*?</a>',nav).group()
        nav='<header class="site-header landing-header" id="siteHeader"><div class="nav-wrap">'+brand+'</div></header>'
        bottom='<footer class="landing-footer"><div class="container"><span>© <span data-year>2026</span> WAT Media LLC · Shenandoah Valley, VA</span><nav aria-label="Legal"><a data-privacy-link href="'+url(key,'privacy')+'">Privacy</a><a href="'+url(key,'terms')+'">Terms</a><button class="cookie-settings" data-cookie-settings hidden>Analytics choices</button></nav></div></footer>'
    else:
        bottom=convert_shell(key,footer)
        bottom=bottom.replace('>Privacy</a>',' data-privacy-link>Privacy</a>')
        bottom=bottom.replace('</footer>','<div class="container"><button class="cookie-settings" data-cookie-settings hidden>Analytics choices</button></div></footer>')
    bar=''
    if key not in LANDING|{'book','privacy','terms','404'}:
        bar='<div class="mobile-bar is-hidden" aria-hidden="true" id="mobileBar"><a class="btn btn-primary" href="'+url(key,'book')+'">Request a free strategy call <svg class="icon"><use href="#arrow"/></svg></a></div>'
    lead=' data-lead-type="'+LEAD_TYPES[key]+'"' if key in LEAD_TYPES else ''
    embed_script='<script src="https://link.msgsndr.com/js/form_embed.js" defer></script>' if '<iframe' in body else ''
    faq_items=[]
    for question,answer in re.findall(r'<details><summary>([\s\S]*?)</summary><p>([\s\S]*?)</p></details>',body):
        faq_items.append({'@type':'Question','name':plain(question),'acceptedAnswer':{'@type':'Answer','text':plain(answer)}})
    faq='<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org','@type':'FAQPage','mainEntity':faq_items})+'</script>' if faq_items else ''
    base='<script>if(location.protocol!=="file:"){const base=document.createElement("base");base.href="/";document.head.appendChild(base)}</script>' if key=='404' else ''
    return '<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'+base+head_tags(CONFIG)+'<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover, interactive-widget=resizes-content"><meta name="theme-color" content="#fffdf7"><link rel="icon" href="'+asset(key,'favicon.svg')+'" type="image/svg+xml"><link rel="icon" href="'+asset(key,'favicon-48.png')+'" sizes="48x48" type="image/png"><link rel="apple-touch-icon" href="'+asset(key,'apple-touch-icon.png')+'"><meta name="color-scheme" content="light"><title>'+escape(title)+'</title><meta name="description" content="'+escape(description,quote=True)+'"><link rel="canonical" href="'+public_url(key)+'">'+('<meta name="robots" content="noindex,follow">' if key in NOINDEX else '')+'<meta property="og:type" content="website"><meta property="og:url" content="'+public_url(key)+'"><meta property="og:title" content="'+escape(title,quote=True)+'"><meta property="og:description" content="'+escape(description,quote=True)+'"><meta property="og:image" content="'+DOMAIN+'/assets/'+social+'"><meta name="twitter:card" content="summary_large_image"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&amp;family=Plus+Jakarta+Sans:wght@400;500;600;650;700;750;800&amp;display=swap" rel="stylesheet"><link rel="stylesheet" href="'+asset(key,'css/site-theme.css')+'"><link rel="stylesheet" href="'+asset(key,'css/pages.css')+'"><link rel="stylesheet" href="'+asset(key,'css/mobile.css')+'"><script type="application/ld+json">'+json.dumps(data)+'</script>'+faq+'<script src="'+asset(key,'js/site-config.js')+'" defer></script><script src="'+asset(key,'js/navigation.js')+'" defer></script><script src="'+asset(key,'js/site.js')+'" defer></script></head>\n<body id="top" data-page="'+key+'"'+lead+'>'+symbols+'<a class="skip-link" href="#main">Skip to content</a>'+nav+'<main id="main">'+body+'</main>'+bar+bottom+embed_script+body_end_tags(CONFIG)+'</body></html>\n'

for key in META:
    source=BUILD/'page-content'/(key+'.html')
    assert source.is_file(),source
    body=expand(key,source.read_text())
    out=ROOT/ROUTES[key]
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(render(key,body))
print('Built '+str(len(META))+' supporting pages.')
