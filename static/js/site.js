(function(){
  var b=document.querySelector('.burger'),n=document.getElementById('nav');
  if(b&&n){b.addEventListener('click',function(){var o=n.classList.toggle('open');b.setAttribute('aria-expanded',o)});
    n.addEventListener('click',function(e){if(e.target.tagName==='A')n.classList.remove('open')})}
  var tabs=document.querySelectorAll('.ft-tabs button');
  tabs.forEach(function(t){t.addEventListener('click',function(){
    tabs.forEach(function(x){x.classList.remove('on')});t.classList.add('on');var f=t.dataset.f;
    document.querySelectorAll('.post-list .card').forEach(function(c){c.style.display=(f==='all'||c.dataset.cat===f)?'':'none'})})});
})();

(function(){
  var root=document.querySelector('.hero-slider');if(!root)return;
  var today=new Date().toISOString().slice(0,10);
  var slides=[].slice.call(root.querySelectorAll('.slide')).filter(function(s){
    if(s.dataset.until&&s.dataset.until<today){s.remove();return false}return true});
  var nav=root.querySelector('.hs-nav');
  if(slides.length<2){if(nav)nav.remove();if(slides[0])slides[0].classList.add('on');return}
  var dots=root.querySelector('.hs-dots'),i=0,timer,reduce=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
  slides.forEach(function(s,k){var b=document.createElement('button');b.setAttribute('aria-label','Banner '+(k+1));b.onclick=function(){go(k);restart()};dots.appendChild(b)});
  function go(k){i=(k+slides.length)%slides.length;slides.forEach(function(s,n){var on=n===i;s.classList.toggle('on',on);s.setAttribute('aria-hidden',on?'false':'true');if(on){var im=s.querySelector('img');if(im)im.loading='eager'}});
    [].forEach.call(dots.children,function(d,n){d.classList.toggle('on',n===i)})}
  function restart(){clearInterval(timer);if(!reduce)timer=setInterval(function(){go(i+1)},7000)}
  root.querySelector('.hs-prev').onclick=function(){go(i-1);restart()};
  root.querySelector('.hs-next').onclick=function(){go(i+1);restart()};
  root.addEventListener('mouseenter',function(){clearInterval(timer)});root.addEventListener('mouseleave',restart);
  var x0=null;root.addEventListener('touchstart',function(e){x0=e.touches[0].clientX},{passive:true});
  root.addEventListener('touchend',function(e){if(x0===null)return;var dx=e.changedTouches[0].clientX-x0;if(Math.abs(dx)>40){go(i+(dx<0?1:-1));restart()}x0=null});
  go(0);restart();
})();

/* Form báo giá: gửi qua AJAX để quay về trang cảm ơn đúng ngôn ngữ của trang đang xem
   (Netlify chỉ lưu một trang đích cho mỗi tên form, nên không dùng chuyển trang mặc định). */
(function () {
  document.querySelectorAll('form.qf').forEach(function (f) {
    f.addEventListener('submit', function (e) {
      if (!window.fetch || !window.FormData || !window.URLSearchParams) return;
      e.preventDefault();
      var btn = f.querySelector('button[type="submit"]');
      if (btn) btn.disabled = true;
      var target = f.getAttribute('action');
      fetch('/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: new URLSearchParams(new FormData(f)).toString()
      }).then(function (r) {
        if (!r.ok) throw new Error(r.status);
        window.location.href = target;
      }).catch(function () {
        if (btn) btn.disabled = false;
        HTMLFormElement.prototype.submit.call(f);
      });
    });
  });
})();
