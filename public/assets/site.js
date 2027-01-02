(function(){
  var d=document,$=function(s,r){return Array.prototype.slice.call((r||d).querySelectorAll(s))};
  var burger=d.getElementById('burger'),nav=d.getElementById('nav');
  function menu(open){nav.classList.toggle('open',open);burger.setAttribute('aria-expanded',open?'true':'false');burger.textContent=open?'Закрыть':'Меню'}
  burger.addEventListener('click',function(){menu(!nav.classList.contains('open'))});
  nav.addEventListener('click',function(e){if(e.target.closest('a'))menu(false)});
  d.addEventListener('keydown',function(e){if(e.key==='Escape'&&nav.classList.contains('open')){menu(false);burger.focus()}});
  d.addEventListener('click',function(e){if(nav.classList.contains('open')&&!e.target.closest('.head'))menu(false)});

  /* нижняя панель: после первого экрана, прячется рядом с блоком записи */
  var bar=d.querySelector('.bar'),ask=d.getElementById('zapis'),near=false;
  if(bar){
    var upd=function(){bar.classList.toggle('on',window.scrollY>420&&!near)};
    window.addEventListener('scroll',upd,{passive:true});
    if(ask&&'IntersectionObserver' in window)new IntersectionObserver(function(x){near=x[0].isIntersecting;upd()}).observe(ask);
    upd();
  }

  /* цели Метрики */
  function goal(n,p){try{if(window.ym&&window.ZN_YM)ym(window.ZN_YM,'reachGoal',n,p||{})}catch(e){}}
  d.addEventListener('click',function(e){
    var a=e.target.closest('[data-goal]');if(!a)return;
    var n=a.getAttribute('data-goal');goal(n);
    if(/^(telegram|whatsapp|max|phone|email)_click$/.test(n))goal('lead',{way:n});
  });

  /* запись: текст собирается в браузере и уходит только в выбранный мессенджер */
  var form=d.getElementById('ask');
  if(form){
    var note=d.getElementById('ask-note'),started=false;
    var text=function(){
      var n=form.elements.name.value.trim(),t=form.elements.about.value.trim();
      return 'Здравствуйте, Злата! Пишу с сайта.'+(n?'\nМеня зовут '+n+'.':'')+(t?'\n\n'+t:'');
    };
    /* Слова человека не кладём в href: счётчики записывают адрес внешней ссылки целиком.
       Адрес с текстом собирается только в момент клика и открывается отдельно */
    var full=function(a){
      var w=a.getAttribute('data-way'),b=a.getAttribute('data-base'),t=encodeURIComponent(text());
      return w==='email'?b+'?subject='+encodeURIComponent('Запись с сайта')+'&body='+t:w==='max'?b:b+'?text='+t;
    };
    $('[data-way]',form).forEach(function(a){
      a.href=a.getAttribute('data-base');
      a.addEventListener('click',function(e){
        e.preventDefault();var u=full(a);
        if(a.getAttribute('data-way')==='email'){location.href=u;return}
        var w=window.open(u,'_blank');if(w){try{w.opener=null}catch(x){}}else location.href=u;
      });
    });
    form.addEventListener('input',function(){if(!started){started=true;goal('form_start')}});
    form.addEventListener('submit',function(e){e.preventDefault()});
    var copy=d.getElementById('ask-copy');
    copy.addEventListener('click',function(){
      var t=text(),ok=function(){note.textContent='Текст скопирован. Вставьте его в любой мессенджер.'};
      var old=function(){var x=d.createElement('textarea');x.value=t;d.body.appendChild(x);x.select();try{d.execCommand('copy');ok()}catch(e){}x.remove()};
      if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(t).then(ok,old);else old();
    });
  }

  /* сертификаты крупно */
  $('.dip').forEach(function(a){a.addEventListener('click',function(e){
    var b=d.createElement('dialog');if(!b.showModal)return;
    e.preventDefault();b.className='box';
    var i=d.createElement('img');i.src=a.href;i.alt=a.getAttribute('data-cap');
    var p=d.createElement('p');p.textContent=a.getAttribute('data-cap');
    var c=d.createElement('button');c.className='btn';c.type='button';c.textContent='Закрыть';
    b.append(i,p,c);d.body.appendChild(b);
    b.addEventListener('click',function(){b.close()});b.addEventListener('close',function(){b.remove();a.focus()});
    b.showModal();goal('cert_open');
  })});

  /* прошедшие встречи уходят сами */
  var now=new Date();now=now.getFullYear()+'-'+('0'+(now.getMonth()+1)).slice(-2)+'-'+('0'+now.getDate()).slice(-2);
  $('.event[data-date]').forEach(function(x){if(x.getAttribute('data-date')<now)x.remove()});
  var ev=d.getElementById('events');if(ev&&!ev.querySelector('.event')){var em=d.getElementById('no-events');if(em)em.hidden=false}

  var ck=d.getElementById('cookie');
  if(ck){try{if(!localStorage.getItem('zn_cookie'))ck.hidden=false}catch(e){}
    ck.querySelector('button').addEventListener('click',function(){ck.hidden=true;try{localStorage.setItem('zn_cookie','1')}catch(e){}})}
})();
