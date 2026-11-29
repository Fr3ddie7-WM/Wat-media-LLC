(()=>{
  'use strict';
  const config=window.WAT_SITE_CONFIG||{};
  const actionBar=document.getElementById('mobileBar');
  const visibleActions=new Set();
  let actionsObserved=false,isEditing=false;
  function refreshMobileActions(){
    if(!actionBar)return;
    const hidden=!actionsObserved||visibleActions.size>0||isEditing||document.body.classList.contains('has-open-menu');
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
  // GA4 + Meta Pixel load from the <head> tag unless the visitor opted out (window.WAT_ANALYTICS_OFF).
  const analytics=config.analytics||{};
  const OPTOUT_KEY='wat:analytics-optout';
  const track=(name,parameters={})=>{
    if(window.WAT_ANALYTICS_OFF)return;
    if(window.gtag)window.gtag('event',name,parameters);
    if(window.fbq)window.fbq('trackCustom',name,parameters);
  };
  function receipt(){
    const kind=document.body.dataset.leadType;
    if(!kind)return null;
    const data=storage.read(sessionStore,'wat:receipt:'+kind);
    return data&&data.kind===kind&&typeof data.id==='string'&&Number.isFinite(data.at)&&Date.now()>=data.at&&Date.now()-data.at<7200000?data:null;
  }
  function clearTrackingCookies(){
    const host=location.hostname.split('.');
    const domains=['',...host.map((_,i)=>host.slice(i).join('.')).filter(d=>d.includes('.'))];
    document.cookie.split(';').map(c=>c.split('=')[0].trim()).filter(n=>/^(_ga|_gid|_gat|_fbp|_fbc)/.test(n)).forEach(name=>{
      domains.forEach(domain=>{document.cookie=name+'=; Max-Age=0; path=/'+(domain?'; domain=.'+domain:'')});
    });
  }
  function optOut(){
    try{localStore?.setItem(OPTOUT_KEY,'1');localStore?.removeItem('wat:consent:v1')}catch{}
    window.WAT_ANALYTICS_OFF=true;
    if(analytics.ga4)window['ga-disable-'+analytics.ga4]=true;
    if(window.gtag)window.gtag('consent','update',{analytics_storage:'denied',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});
    if(window.fbq)window.fbq('consent','revoke');
    clearTrackingCookies();
  }
  function optIn(){
    try{localStore?.removeItem(OPTOUT_KEY);localStore?.removeItem('wat:consent:v1')}catch{}
    location.reload();
  }
  document.querySelectorAll('[data-cookie-settings]').forEach(button=>{
    button.hidden=false;button.setAttribute('aria-expanded','false');
    const panel=document.createElement('span');panel.className='analytics-choice';panel.hidden=true;panel.setAttribute('role','status');
    button.after(panel);
    function render(){
      const off=Boolean(window.WAT_ANALYTICS_OFF);
      panel.textContent=off?'Analytics and ad tracking are off in this browser. ':'This site uses Google Analytics and the Meta Pixel to measure visits and ads. ';
      const action=document.createElement('button');action.type='button';action.className='cookie-settings';
      action.textContent=off?'Turn back on':'Turn off';
      action.addEventListener('click',()=>{if(off)optIn();else{optOut();render();panel.querySelector('button').focus()}});
      panel.appendChild(action);
    }
    button.addEventListener('click',()=>{
      const open=panel.hidden;panel.hidden=!open;button.setAttribute('aria-expanded',String(open));
      if(open){render();panel.querySelector('button').focus()}
    });
  });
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
