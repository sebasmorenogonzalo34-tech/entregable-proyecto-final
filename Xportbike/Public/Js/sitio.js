/* Detalles generales del sitio */
(function () {
  // Al pasar el mouse (o tocar) una moto se empieza a descargar su modelo 3D: al abrirla ya está casi listo.
  var pedidos = {}, enCurso = false, cola = [];
  function siguiente() {
    if (enCurso || !cola.length) { return; }
    var url = cola.shift(); enCurso = true;
    fetch(url, {cache: 'force-cache'}).then(function (r) { return r.arrayBuffer(); }).catch(function () {}).then(function () { enCurso = false; siguiente(); });
  }
  function precargar(el) {
    var link = el.closest('[data-glb]'); if (!link) { return; }
    var url = link.getAttribute('data-glb');
    if (!url || pedidos[url]) { return; }
    pedidos[url] = true;
    clearTimeout(precargar.t);
    precargar.t = setTimeout(function () { cola = [url]; siguiente(); }, 180);   // solo si el mouse se queda un momento
  }
  document.addEventListener('mouseover', function (e) { precargar(e.target); });
  document.addEventListener('touchstart', function (e) { precargar(e.target); }, {passive: true});
})();

/* La ficha de una moto/producto se abre en la misma página, como en Rockstar: la tarjeta crece hasta ocupar toda la pantalla */
(function () {
  var enIframe = document.body.classList.contains('embed');

  // ---- Dentro de la ficha: "Atrás" y Esc le piden a la página que la cierre ----
  if (enIframe) {
    document.addEventListener('click', function (e) {
      if (e.target.closest('[data-cerrar]')) { e.preventDefault(); window.parent.postMessage({xb: 'cerrar'}, location.origin); }
    });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') { window.parent.postMessage({xb: 'cerrar'}, location.origin); } });
    window.addEventListener('load', function () {            // sin modelo 3D no hay nada más que esperar
      if (!document.getElementById('visor')) { window.parent.postMessage({xb: 'listo'}, location.origin); }
    });
    return;
  }

  var ov = null, origen = null, urlAntes = null;

  function recorte(r) {
    return 'inset(' + Math.max(0, r.top) + 'px ' + Math.max(0, window.innerWidth - r.right) + 'px ' + Math.max(0, window.innerHeight - r.bottom) + 'px ' + Math.max(0, r.left) + 'px round 40px)';
  }

  function abrir(a) {
    if (ov) { return; }
    var tarjeta = a.closest('.ed, .prod, .card, .mini-moto, .hp-otra') || a;
    origen = tarjeta;
    var r = tarjeta.getBoundingClientRect();
    var url = a.getAttribute('href');
    ov = document.createElement('div');
    ov.className = 'historia';
    ov.innerHTML = '<iframe class="historia-if" title="Ficha del producto"></iframe>';
    ov.style.clipPath = recorte(r);
    document.body.appendChild(ov);
    document.documentElement.classList.add('historia-abierta');
    void ov.offsetWidth;                                     // para que la animación parta de la tarjeta
    ov.classList.add('on');
    ov.style.clipPath = 'inset(0px 0px 0px 0px round 0px)';
    var f = ov.querySelector('iframe');
    setTimeout(function () { if (ov) { ov.classList.add('lista'); } }, 20000);   // por si el aviso nunca llega
    f.src = url + (url.indexOf('?') < 0 ? '?' : '&') + 'embed=1';
    urlAntes = location.pathname + location.search;
    history.pushState({historia: 1}, '', url);               // la barra muestra la moto; "atrás" del navegador cierra
  }

  function cerrar(desdeHistorial) {
    if (!ov) { return; }
    var o = ov; ov = null;
    var r = origen && origen.isConnected ? origen.getBoundingClientRect() : null;
    o.classList.remove('lista');
    o.style.clipPath = (r && r.bottom > 0 && r.top < window.innerHeight) ? recorte(r) : 'inset(50% 50% 50% 50% round 40px)';
    o.classList.add('saliendo');
    setTimeout(function () { if (o.parentNode) { o.parentNode.removeChild(o); } document.documentElement.classList.remove('historia-abierta'); }, 650);
    if (!desdeHistorial && history.state && history.state.historia) { history.back(); }
  }

  document.addEventListener('click', function (e) {
    if (e.button || e.ctrlKey || e.metaKey || e.shiftKey) { return; }
    var a = e.target.closest('a[href^="/Moto/"]');
    if (!a) { return; }
    e.preventDefault();
    abrir(a);
  });
  window.addEventListener('message', function (e) {
    if (e.origin !== location.origin || !e.data) { return; }
    if (e.data.xb === 'cerrar') { cerrar(false); }
    if (e.data.xb === 'listo' && ov) { ov.classList.add('lista'); }
  });
  window.addEventListener('popstate', function () { cerrar(true); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') { cerrar(false); } });
})();


/* Galería del inicio: filtro por tipo de moto */
(function () {
  var chips = document.getElementById('galChips'); if (!chips) return;
  var fotos = document.querySelectorAll('#galFotos .gal-foto'), vacio = document.getElementById('galVacio');
  chips.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return;
    chips.querySelectorAll('button').forEach(function (x) { x.classList.toggle('on', x === b); });
    var t = b.getAttribute('data-t'), n = 0;
    fotos.forEach(function (f) { var ok = !t || f.getAttribute('data-t') === t; f.hidden = !ok; if (ok) n++; });
    vacio.hidden = n > 0;
    document.getElementById('galFotos').scrollLeft = 0;
  });
})();
