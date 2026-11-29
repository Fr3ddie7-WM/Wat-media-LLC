(()=>{
  'use strict';
  const config=window.WAT_SITE_CONFIG||{};
  const actionBar=document.getElementById('mobileBar');
  const visibleActions=new Set();
  let actionsObserved=false,isEditing=false;
  function refreshMobileActions(){
    if(!actionBar)return;
    const hidden=!actionsObserved||visibleActions.size>0||isEditing||document.body.classList.contains('has-open-menu')||document.body.classList.contains('has-consent-panel');
    actionBar.classList.toggle('is-hidden',hidden);
    actionBar.setAttribute('aria-hidden',String(hidden));actionBar.inert=hidden;
  }
  window.WAT_REFRESH_ACTIONS=refreshMobileActions;
  refreshMobileActions();
  document.addEventListener('focusin',event=>{
    isEditing=Boolean(event.target.matches?.('input:not([type="checkbox"]):not([type="radio"]),textarea,select'));
    document.body.classList.toggle('is-editing',isEditing);refreshMobileActions();
  });
  document.addEventListener('focusout',()=>{
    window.requestAnimationFrame(()=>{
      isEditing=Boolean(document.activeElement?.matches?.('input:not([type="checkbox"]):not([type="radio"]),textarea,select'));
      document.body.classList.toggle('is-editing',isEditing);refreshMobileActions();
    });
  });
  const isPreview=location.protocol==='file:';
  let localStore=null,sessionStore=null;
  try{localStore=window.localStorage}catch{}
  try{sessionStore=window.sessionStorage}catch{}
  const storage={
    read(store,key){try{return JSON.parse(store.getItem(key))}catch{return null}},
    write(store,key,value){try{store.setItem(key,JSON.stringify(value));return true}catch{return false}}
  };
  const analytics=config.analytics||{};
  const hasAnalytics=!isPreview&&(/^(G-[A-Z0-9]+)$/.test(analytics.ga4||'')||/^\d{6,}$/.test(analytics.meta||''));
  let analyticsStarted=false;
  let consent=storage.read(localStore,'wat:consent:v1');
  const track=(name,parameters={})=>{
    if(!hasAnalytics||!consent?.analytics)return;
    if(window.gtag)window.gtag('event',name,parameters);
    if(window.fbq&&name!=='generate_lead')window.fbq('trackCustom',name,parameters);
  };
  function receipt(){
    const kind=document.body.dataset.leadType;
    if(!kind)return null;
    const data=storage.read(sessionStore,'wat:receipt:'+kind);
    return data&&data.kind===kind&&typeof data.id==='string'&&Number.isFinite(data.at)&&Date.now()>=data.at&&Date.now()-data.at<7200000?data:null;
  }
  function trackConfirmedLead(){
    const data=receipt();
    if(!data||!hasAnalytics||!consent?.analytics)return;
    if(storage.read(sessionStore,'wat:tracked:'+data.id))return;
    track('generate_lead',{lead_type:data.kind,event_id:data.id});
    if(window.fbq)window.fbq('track','Lead',{content_name:data.kind},{eventID:data.id});
    storage.write(sessionStore,'wat:tracked:'+data.id,true);
  }
  function startAnalytics(){
    if(!hasAnalytics||!consent?.analytics||analyticsStarted)return;
    analyticsStarted=true;
    if(/^G-[A-Z0-9]+$/.test(analytics.ga4||'')){
      window.dataLayer=window.dataLayer||[];
      window.gtag=window.gtag||function(){window.dataLayer.push(arguments)};
      window.gtag('js',new Date());
      window.gtag('config',analytics.ga4,{anonymize_ip:true});
      const script=document.createElement('script');script.async=true;
      script.src='https://www.googletagmanager.com/gtag/js?id='+encodeURIComponent(analytics.ga4);
      document.head.appendChild(script);
    }
    if(/^\d{6,}$/.test(analytics.meta||'')){
      const pixel=function(){pixel.callMethod?pixel.callMethod.apply(pixel,arguments):pixel.queue.push(arguments)};
      pixel.queue=[];pixel.loaded=true;pixel.version='2.0';pixel.push=pixel;
      window.fbq=window.fbq||pixel;window._fbq=window.fbq;
      const script=document.createElement('script');script.async=true;script.src='https://connect.facebook.net/en_US/fbevents.js';document.head.appendChild(script);
      window.fbq('init',analytics.meta);window.fbq('track','PageView');
    }
    trackConfirmedLead();
  }
  if(hasAnalytics){
    const banner=document.createElement('aside');banner.className='cookie-choice';banner.hidden=Boolean(consent);
    banner.setAttribute('aria-label','Analytics choices');
    const privacy=document.querySelector('[data-privacy-link]')?.href||'privacy/index.html';
    banner.innerHTML='<p>May we use analytics to see what’s useful and improve our marketing? Request forms work either way. <a href="'+privacy+'">Privacy details</a></p><div class="page-actions"><button class="btn btn-primary" data-consent-accept>Accept analytics</button><button class="consent-decline" data-consent-decline>Essential only</button></div>';
    document.body.appendChild(banner);
    document.body.classList.toggle('has-consent-panel',!banner.hidden);refreshMobileActions();
    function choose(accept){
      consent={analytics:accept,at:Date.now()};storage.write(localStore,'wat:consent:v1',consent);banner.hidden=true;
      document.body.classList.remove('has-consent-panel');refreshMobileActions();
      if(analytics.ga4)window['ga-disable-'+analytics.ga4]=!accept;
      if(window.gtag)window.gtag('consent','update',{analytics_storage:accept?'granted':'denied',ad_storage:accept?'granted':'denied',ad_user_data:accept?'granted':'denied',ad_personalization:accept?'granted':'denied'});
      if(window.fbq)window.fbq('consent',accept?'grant':'revoke');
      if(accept)startAnalytics();
    }
    banner.querySelector('[data-consent-accept]').addEventListener('click',()=>choose(true));
    banner.querySelector('[data-consent-decline]').addEventListener('click',()=>choose(false));
    document.querySelectorAll('[data-cookie-settings]').forEach(button=>{
      button.hidden=false;button.addEventListener('click',()=>{banner.hidden=false;document.body.classList.add('has-consent-panel');refreshMobileActions();banner.querySelector('button').focus()});
    });
    if(consent?.analytics)startAnalytics();
  }
  document.addEventListener('click',event=>{
    const anchor=event.target.closest?.('a');if(!anchor)return;
    const href=anchor.getAttribute('href')||'';
    const section=anchor.closest('[data-cta-location]')?.dataset.ctaLocation||(anchor.closest('header')?'header':anchor.closest('#mobileBar')?'mobile-action':anchor.closest('footer')?'footer':anchor.closest('section')?.id||'content');
    if(href.startsWith('tel:'))track('phone_click',{location:section});
    else if(href.startsWith('sms:'))track('sms_click',{location:section});
    else if(anchor.classList.contains('btn-primary'))track('cta_click',{location:section,label:anchor.textContent.trim()});
  });
  document.querySelectorAll('video').forEach(video=>video.addEventListener('play',()=>track('reel_play',{location:video.closest('section')?.id||document.body.dataset.page||'home'}),{once:true}));

  document.querySelectorAll('form[data-lead-form]').forEach(form=>{
    const button=form.querySelector('button[type="submit"]');
    const status=form.querySelector('.form-status');
    const originalLabel=button.textContent;
    const phone=form.querySelector('[name="phone"]');
    const sms=form.querySelector('[name="sms_consent"]');
    const checkPhone=()=>phone?.setCustomValidity(sms?.checked&&!phone.value.trim()?'Add a phone number if you would like text messages.':'');
    phone?.addEventListener('input',checkPhone);sms?.addEventListener('change',checkPhone);
    form.addEventListener('submit',async event=>{
      event.preventDefault();
      checkPhone();
      if(!form.reportValidity())return;
      if(form.elements.namedItem('_gotcha')?.value){status.textContent='Please try again.';status.dataset.state='error';return;}
      const kind=form.dataset.leadForm;
      const data=new FormData(form);
      data.set('lead_type',kind);
      data.set('sms_consent',form.querySelector('[name="sms_consent"]')?.checked?'yes':'no');
      data.set('submitted_at',new Date().toISOString());
      if((config.forms?.mode||'email')!=='formspree'||!/^https:\/\/formspree\.io\/f\/[A-Za-z0-9]+$/.test(config.forms?.endpoint||'')){
        const labels={name:'Name',business:'Business',website:'Website or Facebook',email:'Email',phone:'Phone',message:'Notes',sms_consent:'SMS consent'};
        const lines=['Hi Freddie,','',kind==='audit'?'I’d like a free lead audit.':kind==='mockup'?'I’d like a free homepage mockup.':'I’d like to arrange a strategy call.',''];
        for(const [key,label] of Object.entries(labels))if(data.get(key))lines.push(label+': '+data.get(key));
        if(data.get('sms_consent')==='yes'&&data.get('sms_consent_text'))lines.push('SMS consent text: '+data.get('sms_consent_text'),'Requested at: '+data.get('submitted_at'));
        const subject={call:'Strategy call request',audit:'Free lead audit request',mockup:'Free homepage mockup request'}[kind];
        const mail='mailto:'+config.contact.email+'?subject='+encodeURIComponent(subject)+'&body='+encodeURIComponent(lines.join('\n'));
        status.textContent='Your email app should open with your request. Send the email to finish.';status.dataset.state='info';
        const fallback=document.createElement('a');fallback.href=mail;fallback.textContent='Open the email draft';fallback.style.textDecoration='underline';
        status.appendChild(document.createTextNode(' '));status.appendChild(fallback);
        location.href=mail;
        return;
      }
      button.disabled=true;button.textContent='Sending…';status.textContent='';status.dataset.state='';
      try{
        const response=await fetch(config.forms.endpoint,{method:'POST',headers:{Accept:'application/json'},body:data});
        if(!response.ok)throw new Error('Submission not accepted');
        const id=window.crypto?.randomUUID?.()||Date.now().toString(36)+Math.random().toString(36).slice(2);
        const saved=storage.write(sessionStore,'wat:receipt:'+kind,{id,kind,at:Date.now()});
        if(saved){location.assign(form.dataset.success);return;}
        status.textContent='Your request was sent. Freddie will follow up with you.';status.dataset.state='success';button.textContent='Request sent';
      }catch{
        status.textContent='Your request wasn’t sent. Please try again, or email Freddie using the link below.';status.dataset.state='error';
        button.disabled=false;button.textContent=originalLabel;status.focus();
      }
    });
  });
  const submitted=receipt();
  if(submitted){
    const heading=document.querySelector('[data-confirmation-title]');
    const copy=document.querySelector('[data-confirmation-copy]');
    if(heading)heading.textContent={call:'Your call request is in.',audit:'Your audit request is in.',mockup:'Your mockup request is in.'}[submitted.kind];
    if(copy)copy.textContent='Thanks for sending your details. Freddie will follow up using the contact information you provided.';
    trackConfirmedLead();
  }
  if(document.body.dataset.page!=='home'){
    const reduced=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if(!reduced&&'IntersectionObserver' in window){
      document.documentElement.classList.add('motion-ready');
      const observer=new IntersectionObserver(entries=>entries.forEach(entry=>{if(entry.isIntersecting){entry.target.classList.add('visible');observer.unobserve(entry.target)}}),{threshold:.06});
      document.querySelectorAll('.reveal').forEach(element=>observer.observe(element));
    }
  }
  if(actionBar&&'IntersectionObserver' in window){
    const targets=[...document.querySelectorAll('main [data-request-link],main [data-booking-link],main .hero-actions .btn-primary,main form[data-lead-form],main .form-embed')];
    const observer=new IntersectionObserver(entries=>{
      entries.forEach(entry=>{entry.isIntersecting?visibleActions.add(entry.target):visibleActions.delete(entry.target)});
      actionsObserved=true;refreshMobileActions();
    },{threshold:0});
    targets.forEach(target=>observer.observe(target));
  }
  document.querySelectorAll('[data-year],#year').forEach(element=>element.textContent=new Date().getFullYear());
})();
