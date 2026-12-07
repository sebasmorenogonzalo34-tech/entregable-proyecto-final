/* Pantalla de carga (intro). Se muestra hasta que todo lo pesado está listo: así la página no se "lagea".
   Uso desde otros scripts:   var t = Precarga.tarea(peso);  t.progreso(0..1);  t.fin();                    */
(function () {
  var html = document.documentElement;
  html.classList.add('cargando');

  var tareas = [], base = {peso: 3, p: 0}, cargada = false, cerrada = false, inicio = Date.now();
  tareas.push(base);
  var el, barra, pct, txt;

  function ui() {
    el = el || document.getElementById('precarga'); if (!el) { return; }
    barra = barra || document.getElementById('precargaBarra');
    pct = pct || document.getElementById('precargaPct');
    txt = txt || document.getElementById('precargaTxt');
  }
  var mostrado = 0;
  function actualizar() {
    var tot = 0, hecho = 0;
    tareas.forEach(function (t) { tot += t.peso; hecho += t.peso * t.p; });
    var v = tot ? hecho / tot : 1;
    mostrado = Math.max(mostrado, v);                       // la barra nunca retrocede
    ui(); if (!el) { return; }
    var n = Math.round(mostrado * 100);
    if (barra) { barra.style.width = n + '%'; }
    if (pct) { pct.textContent = n; }
  }
  function cerrar() {
    if (cerrada) { return; }
    cerrada = true; ui();
    mostrado = 1; actualizar();
    if (txt) { txt.textContent = 'Listo'; }
    setTimeout(function () {
      if (el) { el.classList.add('fuera'); }
      html.classList.remove('cargando');
      setTimeout(function () { if (el && el.parentNode) { el.parentNode.removeChild(el); } }, 1300);
    }, 250);
  }
  function revisar() {
    if (cerrada || !cargada) { return; }
    var pendiente = tareas.some(function (t) { return t.p < 1; });
    if (pendiente) { return; }
    var falta = (/embed=1/.test(location.search) ? 1300 : 2800) - (Date.now() - inicio);               // la intro se ve completa (logo, nombre, barra) antes de abrir la página
    setTimeout(cerrar, Math.max(0, falta));
  }

  window.Precarga = {
    tarea: function (peso) {
      var t = {peso: peso || 1, p: 0};
      tareas.push(t); actualizar();
      return {
        progreso: function (v) { t.p = Math.max(t.p, Math.min(1, v || 0)); actualizar(); },
        fin: function () { t.p = 1; actualizar(); revisar(); }
      };
    },
    cerrar: cerrar
  };

  document.addEventListener('readystatechange', function () { if (document.readyState === 'interactive') { base.p = Math.max(base.p, 0.6); actualizar(); } });
  window.addEventListener('load', function () { base.p = 1; cargada = true; actualizar(); revisar(); });
  setTimeout(cerrar, 45000);                                // seguridad: nunca se queda atascada
})();
