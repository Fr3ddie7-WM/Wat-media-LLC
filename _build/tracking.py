"""Site-wide tracking tags, shared by build.py (homepage) and pages.py (every other page).

GA4, the Meta Pixel and GoHighLevel external tracking load by default. A visitor who opts out with the footer
"Analytics choices" link gets localStorage['wat:analytics-optout']='1', and then
none of them loads on any page. Visitors who chose "Essential only" on the old
consent banner (wat:consent:v1 with analytics:false) stay opted out.
"""
import re

OPTOUT_KEY = 'wat:analytics-optout'
CHAT_WIDGET = ('<script src="https://widgets.leadconnectorhq.com/loader.js" '
               'data-resources-url="https://widgets.leadconnectorhq.com/chat-widget/loader.js" '
               'data-widget-id="6ab495295853991db9dc0564" data-source="WEB_USER"></script>')


def head_tags(config):
    analytics = config.get('analytics', {})
    ga4, pixel = analytics.get('ga4', ''), analytics.get('meta', '')
    assert re.fullmatch(r'G-[A-Z0-9]+', ga4), ga4
    assert re.fullmatch(r'\d{6,}', pixel), pixel
    ghl = analytics.get('ghl', '')
    assert re.fullmatch(r'tk_[0-9a-f]{32}', ghl), ghl
    tags = (
        # GA4 + Meta Pixel base code, skipped when the visitor has opted out.
        "<script>(function(){var ga='" + ga4 + "',px='" + pixel + "',off=location.protocol==='file:';"
        "try{off=off||localStorage.getItem('" + OPTOUT_KEY + "')==='1';"
        "var c=JSON.parse(localStorage.getItem('wat:consent:v1')||'null');if(c&&c.analytics===false)off=true}catch(e){}"
        "window.WAT_ANALYTICS_OFF=off;if(off){window['ga-disable-'+ga]=true;return}"
        "window.dataLayer=window.dataLayer||[];window.gtag=function(){dataLayer.push(arguments)};"
        "gtag('js',new Date());gtag('config',ga);"
        "var g=document.createElement('script');g.async=true;g.src='https://www.googletagmanager.com/gtag/js?id='+ga;document.head.appendChild(g);"
        "!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};"
        "if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;"
        "s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');"
        "fbq('init',px);fbq('track','PageView');"
        # GoHighLevel external tracking (page views + form attribution in the CRM).
        "var h=document.createElement('script');h.src='https://link.msgsndr.com/js/external-tracking.js';"
        "h.setAttribute('data-tracking-id','" + ghl + "');document.head.appendChild(h)})();</script>"
        '<noscript><img height="1" width="1" style="display:none" alt="" '
        'src="https://www.facebook.com/tr?id=' + pixel + '&amp;ev=PageView&amp;noscript=1"></noscript>'
        # Conversion events by page path, once per page load.
        "<script>(function(){if(window.WAT_ANALYTICS_OFF||window.WAT_CONVERSION_SENT||!window.gtag||!window.fbq)return;"
        "var p=location.pathname.replace(/index\\.html$/,'');if(p.slice(-1)!=='/')p+='/';"
        "var lead={'/thank-you/':'call','/audit-thanks/':'audit','/mockup-thanks/':'mockup'}[p];"
        "if(lead){gtag('event','generate_lead',{form_name:lead});fbq('track','Lead')}"
        "else if(p==='/booked/'){gtag('event','book_call');fbq('track','Schedule')}else return;"
        "window.WAT_CONVERSION_SENT=true})();</script>"
    )
    return tags


def body_end_tags(config):
    return CHAT_WIDGET
