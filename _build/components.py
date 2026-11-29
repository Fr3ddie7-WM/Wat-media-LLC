"""Shared request forms: GoHighLevel inline form embeds (the GHL forms redirect to the matching thank-you page).
No loading="lazy": form_embed.js parks the iframe off-screen until it loads, so a lazy iframe would never load."""
from html import escape
from urllib.parse import urlsplit

TITLES={'call':'Your details.','audit':'Get your free audit.','mockup':'Get your free mockup.'}

def request_form(config,kind,suffix,prefix=''):
    embed=config['forms']['embeds'][kind]
    src=embed['src'];assert urlsplit(src).scheme=='https',src
    form_id=embed['formId'];identity=embed['id'];name=embed['name'];height=int(embed['height'])
    attrs={'src':src,'id':identity,'title':name,
           'style':'width:100%;height:'+str(height)+'px;border:none;border-radius:3px',
           'data-layout':"{'id':'INLINE'}",'data-trigger-type':'alwaysShow','data-trigger-value':'',
           'data-activation-type':'alwaysActivated','data-activation-value':'',
           'data-deactivation-type':'neverDeactivate','data-deactivation-value':'',
           'data-form-name':name,'data-height':str(height),'data-layout-iframe-id':identity,'data-form-id':form_id}
    iframe='<iframe '+' '.join(k+'="'+escape(v,quote=True)+'"' for k,v in attrs.items())+'></iframe>'
    contact=config['contact']
    return ('<div class="form-panel form-embed" id="'+suffix+'-form"><h2>'+TITLES[kind]+'</h2>'
            '<div class="form-embed-frame">'+iframe+'</div>'
            '<p class="form-fallback">Prefer to call? <a href="tel:'+contact['phone']+'">'+contact['phoneDisplay']+'</a> · '
            '<a href="mailto:'+contact['email']+'">Email Freddie</a></p></div>')
