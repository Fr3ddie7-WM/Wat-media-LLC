"""Shared request forms; the homepage and supporting pages use the same fields."""
from html import escape
from urllib.parse import urlsplit

def request_form(config,kind,suffix,prefix=''):
    privacy=prefix+'privacy/index.html';terms=prefix+'terms/index.html'
    titles={'call':'Your details.','audit':'Get your free audit.','mockup':'Get your free mockup.'}
    embed=(config['forms'].get('embeds') or {}).get(kind,'')
    if embed:
        settings=embed if isinstance(embed,dict) else {'src':embed}
        src=settings['src'];assert urlsplit(src).scheme=='https'
        identity=settings.get('id','inline-'+urlsplit(src).path.rstrip('/').split('/')[-1])
        return '<div class="form-panel form-embed" id="'+suffix+'-form"><h2>'+titles[kind]+'</h2><iframe id="'+escape(identity,quote=True)+'" title="'+{'call':'Request a free strategy call','audit':'Request a free lead audit','mockup':'Request a free homepage mockup'}[kind]+'" src="'+escape(src,quote=True)+'" loading="lazy"></iframe><p class="form-fallback">Prefer email? <a href="mailto:'+config['contact']['email']+'">Email Freddie</a>.</p></div>'
    online=config['forms']['mode']=='formspree' and bool(config['forms'].get('endpoint'))
    button=({'call':'Request a free strategy call','audit':'Get my free audit','mockup':'Get my free mockup'} if online else {'call':'Prepare my call request','audit':'Prepare my audit request','mockup':'Prepare my mockup request'})[kind]
    note='Send your details and Freddie will follow up.' if online else 'Your email app opens with these details. Send the prepared email to finish your request.'
    dest={'call':'thank-you','audit':'audit-thanks','mockup':'mockup-thanks'}[kind]
    action=config['forms']['endpoint'] if online else 'mailto:'+config['contact']['email']
    def field(name,label,typ='text',required=True,autocomplete='',hint=''):
        identity=suffix+'-'+name
        attrs=' type="'+typ+'"'+(' required' if required else '')
        attrs+=' autocomplete="'+autocomplete+'"' if autocomplete else ''
        if typ=='email':attrs+=' inputmode="email" autocapitalize="none" autocorrect="off" spellcheck="false" enterkeyhint="done"'
        elif typ=='tel':attrs+=' inputmode="tel" enterkeyhint="next"'
        else:attrs+=' enterkeyhint="next"'
        if name=='website':attrs+=' inputmode="url" autocapitalize="none" autocorrect="off" spellcheck="false"'
        elif name in {'name','business'}:attrs+=' autocapitalize="words"'
        if hint:attrs+=' aria-describedby="'+identity+'-hint"'
        optional='' if required else ' <span class="opt">(optional)</span>'
        return '<div class="field"><label for="'+identity+'">'+label+optional+'</label><input id="'+identity+'" name="'+name+'"'+attrs+'>'+('<p class="field-hint" id="'+identity+'-hint">'+hint+'</p>' if hint else '')+'</div>'
    fields=field('name','Your name',autocomplete='name')+field('business','Business name',autocomplete='organization')
    if kind!='call':fields+=field('website','Website or business-page link',required=kind!='mockup',hint='No website or business page yet? Leave this blank.' if kind=='mockup' else 'A website, Facebook page or Google Business Profile works.')
    if kind=='call':fields+=field('phone','Phone','tel',autocomplete='tel')+field('email','Email','email',autocomplete='email')
    else:fields+=field('email','Email','email',autocomplete='email')+field('phone','Phone','tel',False,'tel')
    consent='I agree to receive texts from WAT Media about this request and related scheduling. Message frequency varies. Message and data rates may apply. Reply STOP to opt out or HELP for help. Consent is optional and is not required to request information.'
    sms=suffix+'-sms'
    return '<div class="form-panel" id="'+suffix+'-form"><h2>'+titles[kind]+'</h2><p>'+note+'</p><form class="request-form" aria-label="'+{'call':'Free strategy-call request','audit':'Free lead-audit request','mockup':'Free homepage-mockup request'}[kind]+'" data-lead-form="'+kind+'" data-success="'+prefix+dest+'/index.html" data-cta-location="'+kind+'-form" action="'+escape(action,quote=True)+'" method="post">'+fields+'<div class="form-honey" aria-hidden="true"><label for="'+suffix+'-extra">Leave this blank</label><input id="'+suffix+'-extra" name="_gotcha" tabindex="-1" autocomplete="off"></div><input type="hidden" name="_subject" value="WAT Media '+kind+' request"><input type="hidden" name="sms_consent_text" value="'+escape(consent,quote=True)+'"><details class="contact-options"><summary>Optional text updates</summary><label class="sms-choice" for="'+sms+'"><input id="'+sms+'" name="sms_consent" type="checkbox" value="yes"><span>'+consent+' <a href="'+privacy+'">Privacy</a> · <a href="'+terms+'">Terms</a></span></label></details><button class="btn btn-primary" type="submit">'+button+'</button><p class="form-privacy">'+('Requesting an audit includes permission for a test inquiry to check reply speed. ' if kind=='audit' else '')+'We use your details to respond to your request. <a href="'+privacy+'">Privacy details</a>.</p><p class="form-status" role="status" aria-live="polite" tabindex="-1"></p></form><p class="form-fallback">Prefer to call? <a href="tel:'+config['contact']['phone']+'">'+config['contact']['phoneDisplay']+'</a> · <a href="mailto:'+config['contact']['email']+'">Email Freddie</a></p><noscript><p class="form-fallback">Email Freddie your business name and contact details directly.</p></noscript></div>'
