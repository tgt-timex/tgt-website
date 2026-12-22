(function(){
  var b=document.querySelector('.burger'),n=document.getElementById('nav');
  if(b&&n){b.addEventListener('click',function(){var o=n.classList.toggle('open');b.setAttribute('aria-expanded',o)});
    n.addEventListener('click',function(e){if(e.target.tagName==='A')n.classList.remove('open')})}
  var tabs=document.querySelectorAll('.ft-tabs button');
  tabs.forEach(function(t){t.addEventListener('click',function(){
    tabs.forEach(function(x){x.classList.remove('on')});t.classList.add('on');var f=t.dataset.f;
    document.querySelectorAll('.post-list .card').forEach(function(c){c.style.display=(f==='all'||c.dataset.cat===f)?'':'none'})})});
})();
