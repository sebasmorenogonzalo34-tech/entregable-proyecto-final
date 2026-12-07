// Portada con video ligado al scroll + menú transparente + aparición suave de secciones.
(function () {
  document.body.classList.add('home');

  // Descarga un video completo (con progreso) y devuelve una dirección local (blob) desde la que se puede saltar a cualquier punto
  function cargarVideo(url, progreso) {
    return fetch(url).then(function (r) {
      if (!r.ok) { throw new Error('video'); }
      var total = +r.headers.get('content-length') || 0;
      if (!progreso || !total || !r.body || !r.body.getReader) { return r.blob(); }
      var lector = r.body.getReader(), trozos = [], leido = 0;
      return (function leer() {
        return lector.read().then(function (x) {
          if (x.done) { return new Blob(trozos, {type: 'video/mp4'}); }
          trozos.push(x.value); leido += x.value.length; progreso(leido / total);
          return leer();
        });
      })();
    }).then(function (b) { return URL.createObjectURL(b); })
      .catch(function () { return url; });
  }

  // ---- Pantalla de carga: se espera a que lo pesado esté listo ----
  var P = window.Precarga;
  var tVideo = P ? P.tarea(12) : null;      // video de la portada
  var tEscena = P ? P.tarea(4) : null;      // video de la escena de motos
  var tImg = P ? P.tarea(3) : null;         // fondos e imágenes grandes

  // Menú: transparente arriba, oscuro al bajar
  function menu() { document.body.classList.toggle('scrolled', window.scrollY > 40); }
  window.addEventListener('scroll', menu, {passive: true}); menu();

  // ---- Fondos fijos que cambian con un fundido (según la sección que está en el centro) ----
  var hero = document.getElementById('heroScrub');
  var capas = {};
  [].slice.call(document.querySelectorAll('.fondo')).forEach(function (c) { capas[c.dataset.id] = c; });
  var bloques = [].slice.call(document.querySelectorAll('[data-fondo]'));
  var actual0 = null;
  function fondos() {
    var cy = window.innerHeight * 0.5, id = 'oscuro';
    if (hero && hero.getBoundingClientRect().bottom > cy) { id = null; }        // sobre la portada no se ve ninguno
    bloques.forEach(function (b) {
      var r = b.getBoundingClientRect();
      if (r.top <= cy && r.bottom > cy) { id = b.dataset.fondo; }
    });
    if (id === actual0) { return; }
    actual0 = id;
    Object.keys(capas).forEach(function (k) {
      if (k === 'oscuro') { return; }
      capas[k].classList.toggle('on', k === id);
      var vd = capas[k].querySelector('video');
      if (vd && vd.loop) {
        if (k === id) { var pr = vd.play(); if (pr && pr.catch) { pr.catch(function () {}); } }
        else { setTimeout(function () { if (!capas[k].classList.contains('on')) { vd.pause(); } }, 1100); }
      }
    });
  }
  window.addEventListener('scroll', fondos, {passive: true});
  window.addEventListener('resize', fondos);
  fondos();

  // ---- Video de la escena de motos: se baja completo a memoria (con progreso) y corre en bucle ----
  var vEsc = document.querySelector('.fondo-vid video');
  if (vEsc && vEsc.dataset.src) {
    cargarVideo(vEsc.dataset.src, tEscena && tEscena.progreso).then(function (u) { vEsc.src = u; if (tEscena) { tEscena.fin(); } });
  } else if (tEscena) { tEscena.fin(); }

  // ---- Imágenes grandes: fondos de las escenas y fotos de las motos destacadas ----
  var urls = [];
  [].slice.call(document.querySelectorAll('.fondo')).forEach(function (f) {
    var m = (f.getAttribute('style') || '').match(/url\(['"]?([^'")]+)/); if (m) { urls.push(m[1]); }
  });
  [].slice.call(document.querySelectorAll('.ed-img img')).forEach(function (i) { urls.push(i.currentSrc || i.src); });
  if (!urls.length) { if (tImg) { tImg.fin(); } }
  else {
    var hechas = 0;
    urls.forEach(function (u) {
      var im = new Image();
      im.onload = im.onerror = function () { hechas++; if (tImg) { tImg.progreso(hechas / urls.length); if (hechas === urls.length) { tImg.fin(); } } };
      im.src = u;
    });
  }

  // ---- Aparición suave de tarjetas y textos ----
  var rev = [].slice.call(document.querySelectorAll('.rev'));
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('vis'); io.unobserve(e.target); } });
    }, {threshold: 0.12});
    rev.forEach(function (el) { io.observe(el); });
  } else { rev.forEach(function (el) { el.classList.add('vis'); }); }

  var wrap = document.getElementById('heroScrub');
  if (!wrap) { if (tVideo) { tVideo.fin(); } return; }
  var video = document.getElementById('heroVideo');
  var caps = [].slice.call(wrap.querySelectorAll('.hero-cap'));
  var barra = document.getElementById('heroBarra');
  var simple = window.matchMedia('(prefers-reduced-motion: reduce)').matches || window.matchMedia('(max-width: 768px)').matches;

  function capitulos(p) {
    caps.forEach(function (c) {
      var d = parseFloat(c.dataset.desde), h = parseFloat(c.dataset.hasta);
      c.classList.toggle('on', p >= d && p <= h);
    });
  }

  // Celulares / movimiento reducido: video liviano en bucle, sin ligarlo al scroll
  if (simple) {
    wrap.classList.add('simple');
    video.addEventListener('loadeddata', function () { if (tVideo) { tVideo.fin(); } }, {once: true});
    video.src = video.dataset.loop; video.loop = true; video.muted = true; video.setAttribute('playsinline', '');
    var pl = video.play(); if (pl && pl.catch) { pl.catch(function () {}); }
    capitulos(0.01);
    return;
  }

  // Escritorio: el video avanza o retrocede según el scroll
  var dur = 0, listo = false, actual = 0;
  video.addEventListener('loadedmetadata', function () { dur = video.duration; listo = true; video.pause(); });
  // Se descarga el video completo a memoria: así el navegador puede saltar a cualquier segundo
  // (el servidor de desarrollo de Django no admite "rangos" y sin esto el video se queda en el 0).
  cargarVideo(video.dataset.scrub, tVideo && tVideo.progreso).then(function (u) {
    video.src = u;
    if (tVideo) { tVideo.fin(); }
    var p0 = video.play(); if (p0 && p0.then) { p0.then(function () { video.pause(); }).catch(function () {}); }  // despierta el decodificador (Safari)
  });

  function progreso() {
    var total = wrap.offsetHeight - window.innerHeight;
    return Math.min(1, Math.max(0, -wrap.getBoundingClientRect().top / total));
  }

  function tick() {
    var objetivo = progreso();
    actual += (objetivo - actual) * 0.12;                       // suavizado
    if (Math.abs(objetivo - actual) < 0.0008) { actual = objetivo; }
    if (listo && dur && !video.seeking) {
      var t = actual * (dur - 0.06);
      if (Math.abs(video.currentTime - t) > 0.012) { video.currentTime = t; }
    }
    capitulos(actual);
    barra.style.transform = 'scaleX(' + actual.toFixed(4) + ')';
    wrap.style.setProperty('--p', actual.toFixed(4));
    requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
})();
