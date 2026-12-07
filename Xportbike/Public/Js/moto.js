/* Página de una moto: historia a pantalla completa (la moto + información que se desliza a la derecha) */
(function () {
  var datos = JSON.parse(document.getElementById('datos-moto').textContent);
  var visor = document.getElementById('visor');
  var tarjeta = document.getElementById('tarjeta');
  var linea = document.getElementById('linea');
  var card = document.getElementById('histCard');
  var sec = document.getElementById('hist');
  var track = document.getElementById('histTrack');
  var partes = {};
  var activa = null;
  var centro = (datos.centro || [0, 0, 0]).slice();   // se corrige al cargar con el centro real del visor

  (datos.partes || []).forEach(function (p) { partes[p.id] = p; });
  function m(v) { return v.map(function (n) { return n.toFixed(4) + 'm'; }).join(' '); }

  // ---- Pantalla de carga: se espera a que el modelo esté listo ----
  var tarea = window.Precarga ? window.Precarga.tarea(10) : null;
  var txt = document.getElementById('precargaTxt'); if (txt) { txt.textContent = 'Cargando modelo 3D…'; }
  var fin = function () {
    if (tarea) { tarea.fin(); }
    if (window.parent !== window) { window.parent.postMessage({xb: 'listo'}, location.origin); }   // la ficha abierta ya puede mostrarse
  };
  setTimeout(fin, 40000);                                  // si algo falla, no se queda atascada

  // ---- Colores: cada panel tiene el suyo y se funden al deslizar ----
  var HUE0 = datos.hue0 != null ? datos.hue0 : 4;
  var hsl2rgb = function (h, s, l) {
    s /= 100; l /= 100; var k = function (x) { return (x + h / 30) % 12; }, a = s * Math.min(l, 1 - l);
    var f = function (x) { return l - a * Math.max(-1, Math.min(k(x) - 3, Math.min(9 - k(x), 1))); };
    return [f(0) * 255, f(8) * 255, f(4) * 255];
  };
  var SAT0 = (datos.sat0 != null ? datos.sat0 : 100) / 100;      // moto negra/blanca → fondo más gris; moto de color → fondo intenso
  var tonoRGB = function (h) { return [hsl2rgb(h, 60 * SAT0, 4), hsl2rgb(h, 66 * SAT0, 11), hsl2rgb(h, 80 * SAT0, 26)]; };
  var mezcla = function (a, b, f) { return a.map(function (v, i) { return Math.round(v + (b[i] - v) * f); }); };
  var css = function (c) { return 'rgb(' + c[0] + ',' + c[1] + ',' + c[2] + ')'; };
  var paneles = [].slice.call(document.querySelectorAll('.hp'));
  var n = paneles.length;
  var cols = paneles.map(function (p) { return tonoRGB(+p.dataset.h); });
  var meta0 = cols[0].map(function (c) { return c.slice(); });    // color al que se dirige el primer panel (cambia al tocar una parte)
  function pintar(h) { meta0 = tonoRGB(h); }

  // Al cargar el modelo se colocan los puntos (se compensa cualquier desplazamiento del visor)
  if (visor) visor.addEventListener('load', function () {
    var c = visor.getBoundingBoxCenter();
    centro = [c.x, c.y, c.z];
    datos.partes.forEach(function (p) {
      p.abs = [0, 1, 2].map(function (i) { return centro[i] + (p.pos[i] - datos.centro[i]); });
      visor.updateHotspot({name: 'hotspot-' + p.id, position: m(p.abs), normal: p.normal.map(function (n) { return n + 'm'; }).join(' ')});
    });
    vistaCompleta(true);
    fin();
  });

  if (visor) visor.addEventListener('progress', function (e) {
    var t = Math.round((e.detail.totalProgress || 0) * 100);
    var pct = document.getElementById('pct'), barra = document.getElementById('barra');
    if (pct) { pct.textContent = t; }
    if (barra) { barra.style.width = t + '%'; }
    if (tarea) { tarea.progreso((e.detail.totalProgress || 0) * 0.97); }
    if (t >= 100) { document.getElementById('progreso').classList.add('oculto'); }
  });
  if (visor) visor.addEventListener('error', function () {
    document.getElementById('progreso').classList.add('oculto');
    document.getElementById('errorModelo').hidden = false;
    fin();
  });

  function objetivoInicial() {
    return [0, 1, 2].map(function (i) { return centro[i] + (datos.objetivo[i] - datos.centro[i]); });
  }

  function vistaCompleta(inmediato) {
    cerrar();
    visor.cameraTarget = m(objetivoInicial());
    visor.cameraOrbit = datos.orbita_inicial;
    if (inmediato && visor.jumpCameraToGoal) { visor.jumpCameraToGoal(); }
  }

  // Zoom animado hacia la parte + tarjeta con sus datos + la tarjeta cambia de color
  function activar(id) {
    var p = partes[id]; if (!p || !p.abs) { return; }
    activa = id;
    visor.cameraTarget = (id === 'medidas') ? m(objetivoInicial()) : m(p.abs);
    visor.cameraOrbit = p.orbita;
    document.getElementById('tIcono').className = 'bi ' + p.icono;
    document.getElementById('tTitulo').textContent = p.titulo;
    var ul = document.getElementById('tDatos'); ul.innerHTML = '';
    p.datos.forEach(function (d) {
      var li = document.createElement('li');
      var b = document.createElement('b'); b.textContent = d[0];
      var s = document.createElement('span'); s.textContent = d[1];
      li.appendChild(b); li.appendChild(s); ul.appendChild(li);
    });
    tarjeta.hidden = false;
    document.querySelectorAll('.hs, .chip-parte').forEach(function (h) { h.classList.toggle('activo', h.dataset.parte === id); });
    pintar(p.hue != null ? p.hue : HUE0);
    dibujar();
  }

  function cerrar() {
    activa = null; tarjeta.hidden = true; linea.style.display = 'none';
    document.querySelectorAll('.hs, .chip-parte').forEach(function (h) { h.classList.remove('activo'); });
    pintar(HUE0);
  }

  // La flecha va de la tarjeta al punto y se actualiza mientras se mueve la cámara
  function dibujar() {
    if (!activa) { return; }
    var info = visor.queryHotspot('hotspot-' + activa);
    if (info && info.canvasPosition && window.innerWidth > 991) {
      var vr = visor.getBoundingClientRect(), tr = tarjeta.getBoundingClientRect();
      var x2 = info.canvasPosition.x, y2 = info.canvasPosition.y;
      var x1 = tr.left - vr.left, y1 = tr.top - vr.top + 24;
      var dx = x1 - x2, dy = y1 - y2, len = Math.sqrt(dx * dx + dy * dy) || 1;
      linea.setAttribute('x1', x1); linea.setAttribute('y1', y1);
      linea.setAttribute('x2', x2 + dx / len * 16); linea.setAttribute('y2', y2 + dy / len * 16);
      linea.style.display = 'block';
    } else { linea.style.display = 'none'; }
    requestAnimationFrame(dibujar);
  }

  document.querySelectorAll('.hs, .chip-parte').forEach(function (b) {
    b.addEventListener('click', function () { activar(b.dataset.parte); });
  });
  var bCerrar = document.getElementById('cerrar'); if (bCerrar) { bCerrar.addEventListener('click', cerrar); }
  var bReset = document.getElementById('reset'); if (bReset) { bReset.addEventListener('click', function () { vistaCompleta(false); }); }
  pintar(HUE0);

  var escritorio = window.matchMedia('(min-width: 992px)');
  var act = 0;

  // "Verlo en 3D": vuelve al primer panel y acerca esa parte
  document.querySelectorAll('.gs-ver').forEach(function (a) {
    a.addEventListener('click', function (e) {
      e.preventDefault();
      var id = a.dataset.parte;
      var arriba = escritorio.matches ? sec.getBoundingClientRect().top + window.pageYOffset : paneles[0].getBoundingClientRect().top + window.pageYOffset - 80;
      window.scrollTo({top: arriba, behavior: 'smooth'});
      setTimeout(function () { activar(id); }, 900);
    });
  });

  // ---- Puntos y contador ----
  var contPuntos = document.getElementById('histPuntos'), num = document.getElementById('histNum');
  document.getElementById('histTot').textContent = (n < 10 ? '0' : '') + n;
  for (var q = 0; q < n; q++) { contPuntos.appendChild(document.createElement('i')); }
  var puntos = [].slice.call(contPuntos.children);

  if (escritorio.matches) {
    var nav = document.querySelector('.navbar-xport');
    sec.style.setProperty('--nav', (nav ? nav.offsetHeight : 0) + 'px');
    sec.style.height = (n * 100) + 'vh';
    track.style.width = (n * 100) + '%';
    paneles.forEach(function (p) { p.style.flex = '0 0 ' + (100 / n) + '%'; });
  }
  escritorio.addEventListener('change', function () { location.reload(); });

  function pintarPaneles() {
    for (var i = 0; i < 3; i++) {                           // el primer color se acerca poco a poco al de la parte elegida
      for (var c = 0; c < 3; c++) { cols[0][i][c] += (meta0[i][c] - cols[0][i][c]) * 0.08; }
    }
    var c0 = cols[0].map(function (c) { return c.map(Math.round); });
    if (!escritorio.matches) {
      paneles.forEach(function (p, k) {
        var c = k === 0 ? c0 : cols[k];
        p.style.setProperty('--c1', css(k === 0 ? c[0] : c[0])); p.style.setProperty('--c2', css(c[1])); p.style.setProperty('--c3', css(c[2]));
      });
      return;
    }
    var r = sec.getBoundingClientRect(), vh = window.innerHeight;
    if (r.bottom < -vh || r.top > vh * 2) { return; }
    var navH = parseFloat(getComputedStyle(sec).getPropertyValue('--nav')) || 0;
    var total = Math.max(1, sec.offsetHeight - (vh - navH));
    var obj = Math.min(1, Math.max(0, (navH - r.top) / total)) * (n - 1);
    act += (obj - act) * 0.12;
    if (Math.abs(obj - act) < 0.001) { act = obj; }
    track.style.transform = 'translate3d(' + (-act * 100 / n) + '%,0,0)';
    var i = Math.min(Math.max(n - 2, 0), Math.floor(act)), f = n > 1 ? act - i : 0;
    f = f * f * (3 - 2 * f);                                // transición suave entre un color y el siguiente
    var A = i === 0 ? c0 : cols[i], B = cols[Math.min(n - 1, i + 1)];
    card.style.setProperty('--c1', css(mezcla(A[0], B[0], f)));
    card.style.setProperty('--c2', css(mezcla(A[1], B[1], f)));
    card.style.setProperty('--c3', css(mezcla(A[2], B[2], f)));
    paneles.forEach(function (p, k) {
      var d = k - act, ad = Math.min(1, Math.abs(d));
      p.style.setProperty('--d', d.toFixed(3));
      p.style.setProperty('--o', (1 - ad * 0.9).toFixed(3));
    });
    var cur = Math.round(act);
    puntos.forEach(function (p, k) { p.classList.toggle('on', k === cur); });
    if (num) { num.textContent = (cur + 1 < 10 ? '0' : '') + (cur + 1); }
  }
  (function bucle() { pintarPaneles(); requestAnimationFrame(bucle); })();
})();
