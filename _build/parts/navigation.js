      (()=>{
        const navHeader=document.getElementById('siteHeader');
        const menuButton=document.getElementById('menuToggle');
        const menu=document.getElementById('mobileMenu');
        if(!navHeader||!menuButton||!menu)return;
        const mobileViewport=window.matchMedia('(max-width: 1020px)');
        const menuIcon=menuButton.querySelector('use');
        const menuIsOpen=()=>menuButton.getAttribute('aria-expanded')==='true';
        function setMenuOpen(open,restoreFocus=false){
          const expanded=Boolean(open)&&mobileViewport.matches;
          menu.classList.toggle('is-open',expanded);
          document.body.classList.toggle('has-open-menu',expanded);
          window.WAT_REFRESH_ACTIONS?.();
          menu.inert=!expanded;
          menuButton.setAttribute('aria-expanded',String(expanded));
          menuButton.setAttribute('aria-label',expanded?'Close navigation':'Open navigation');
          if(menuIcon)menuIcon.setAttribute('href',expanded?'#close':'#menu');
          if(restoreFocus)menuButton.focus({preventScroll:true});
        }
        menuButton.addEventListener('click',()=>setMenuOpen(!menuIsOpen()));
        menu.querySelectorAll('a').forEach(link=>link.addEventListener('click',()=>setMenuOpen(false)));
        document.addEventListener('keydown',event=>{
          if(event.key==='Escape'&&menuIsOpen()){
            event.preventDefault();
            setMenuOpen(false,true);
          }
        });
        document.addEventListener('pointerdown',event=>{
          if(menuIsOpen()&&!navHeader.contains(event.target))setMenuOpen(false);
        });
        navHeader.addEventListener('focusout',()=>{
          if(menuIsOpen())requestAnimationFrame(()=>{
            if(!navHeader.contains(document.activeElement))setMenuOpen(false);
          });
        });
        const updateViewport=event=>{if(!event.matches)setMenuOpen(false)};
        if(mobileViewport.addEventListener)mobileViewport.addEventListener('change',updateViewport);
        else mobileViewport.addListener(updateViewport);
        setMenuOpen(false);
      })();
