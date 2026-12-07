/* Validaciones en tiempo real: inicio de sesión y registro (el servidor repite todas las reglas). */
(function () {
  'use strict';

  var RE = {
    nombre: /^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+(?:[ '\-][A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+)*$/,
    usuario: /^[A-Za-z0-9._-]+$/,
    email: /^[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)*\.[A-Za-z]{2,}$/,
    documento: /^[A-Za-z0-9]+$/,
    telefono: /^\+?\d+$/
  };
  var ETQ = {
    nombres: 'Los nombres', apellidos: 'Los apellidos', usuario: 'El usuario', email: 'El correo',
    documento: 'El documento', telefono: 'El teléfono', direccion: 'La dirección', clave: 'La contraseña'
  };

  function fb(input) { return input.parentNode.querySelector('.fb'); }

  function marcar(input, msg, ok) {
    var f = fb(input);
    input.classList.toggle('is-invalid', !!msg);
    input.classList.toggle('is-valid', !msg && ok);
    if (f) { f.textContent = msg || (ok ? 'Correcto' : ''); f.classList.toggle('ok', !msg && ok); }
  }

  /* ---------------- INICIO DE SESIÓN ---------------- */
  var login = document.getElementById('formLogin');
  if (login) {
    var u = document.getElementById('usu'), p = document.getElementById('pass2');
    var fu = document.getElementById('fb-usu'), fp = document.getElementById('fb-pass');
    function revisarUsu(tocado) {
      var v = u.value, msg = '';
      if (!v.trim()) { msg = tocado ? 'Escriba su correo electrónico o nombre de usuario.' : ''; }
      else if (v.length >= 40) { msg = 'Máximo 40 caracteres.'; }
      u.classList.toggle('is-invalid', !!msg); fu.textContent = msg; return !(tocado && !v.trim()) && v.length <= 40;
    }
    function revisarPas(tocado) {
      var v = p.value, msg = '';
      if (!v) { msg = tocado ? 'Escriba su contraseña.' : ''; }
      else if (v.length >= 64) { msg = 'Máximo 64 caracteres.'; }
      p.classList.toggle('is-invalid', !!msg); fp.textContent = msg; return !!v && v.length <= 64;
    }
    u.addEventListener('input', function () { revisarUsu(false); });
    p.addEventListener('input', function () { revisarPas(false); });
    u.addEventListener('blur', function () { if (u.value !== '') revisarUsu(true); });
    login.addEventListener('submit', function (e) {          // el botón siempre está activo: valida al pulsarlo
      var a = u.value.trim() !== '' && u.value.length <= 40, b = p.value !== '' && p.value.length <= 64;
      if (!a) { u.classList.add('is-invalid'); fu.textContent = 'Escriba su correo electrónico o nombre de usuario.'; }
      if (!b) { p.classList.add('is-invalid'); fp.textContent = 'Escriba su contraseña.'; }
      if (!a || !b) { e.preventDefault(); (a ? p : u).focus(); }
    });
    return;
  }

  /* ---------------- REGISTRO ---------------- */
  var form = document.getElementById('formRegistro');
  if (!form) { return; }
  var boton = document.getElementById('btnRegistro');
  var ayuda = document.getElementById('ayudaBoton');
  var campos = form.querySelectorAll('[data-campo]');
  var estado = {};            // campo -> true si es válido
  var tocado = {};            // campo -> el usuario ya lo modificó
  var dup = {};               // campo+valor -> {disponible}
  var temporizador = {};

  function reglas(c, v) {
    var mn = parseInt((form.elements[c] || {}).getAttribute ? form.elements[c].getAttribute('minlength') : 0, 10) || 0;
    var mx = parseInt((form.elements[c] || {}).getAttribute ? form.elements[c].getAttribute('maxlength') : 0, 10) || 0;
    if (c === 'tipo_documento') { return v ? '' : 'Seleccione el tipo de documento.'; }
    if (c === 'terminos') { return form.elements.terminos.checked ? '' : 'Debe aceptar los términos y condiciones.'; }
    if (c === 'clave') { return reqClave(v) ? '' : 'La contraseña no cumple los requisitos de seguridad.'; }
    if (c === 'clave2') {
      if (!v) { return 'Confirme la contraseña.'; }
      return v === form.elements.clave.value ? '' : 'Las contraseñas no coinciden.';
    }
    if (!v.trim()) { return ETQ[c] + ' es obligatorio.'; }
    if (v.length < mn) { return ETQ[c] + ' debe tener mínimo ' + mn + ' caracteres (lleva ' + v.length + ').'; }
    if (v.length > mx) { return ETQ[c] + ' no puede superar ' + mx + ' caracteres.'; }
    if ((c === 'nombres' || c === 'apellidos') && !RE.nombre.test(v.trim())) { return ETQ[c] + ' solo pueden tener letras y espacios.'; }
    if (c === 'usuario' && !RE.usuario.test(v)) { return 'Solo letras, números, punto, guion y guion bajo.'; }
    if (c === 'email' && !RE.email.test(v)) { return 'Escriba un correo válido, por ejemplo nombre@dominio.com.'; }
    if (c === 'documento' && !RE.documento.test(v)) { return 'Solo letras y números, sin espacios.'; }
    if (c === 'telefono' && !RE.telefono.test(v)) { return 'Solo números (y + al inicio).'; }
    return '';
  }

  function reqClave(v) {
    var mn = parseInt(form.elements.clave.getAttribute('minlength'), 10) || 10;
    var r = {
      min: v.length >= mn, minus: /[a-z]/.test(v), mayus: /[A-Z]/.test(v), num: /\d/.test(v), esp: /[^A-Za-z0-9\s]/.test(v)
    };
    var todos = true;
    document.querySelectorAll('#req li').forEach(function (li) {
      var ok = r[li.getAttribute('data-req')]; li.classList.toggle('ok', !!ok); if (!ok) { todos = false; }
    });
    var est = document.getElementById('reqEstado');
    est.textContent = todos ? '¡La contraseña cumple todos los requisitos!' : 'La contraseña aún no cumple todos los requisitos.';
    return todos;
  }

  function validar(input, mostrar) {
    var c = input.getAttribute('data-campo');
    var v = input.type === 'checkbox' ? '' : input.value;
    var msg = reglas(c, v);
    var d = input.getAttribute('data-dup');
    if (!msg && d) {                                     // usuario, correo y documento: ¿ya existe? (consulta al servidor)
      var clave = d + '|' + v;
      if (dup[clave] === false) { msg = d === 'email' ? 'Ese correo ya está registrado.' : (d === 'usuario' ? 'Ese nombre de usuario ya está en uso.' : 'Ese documento ya está registrado.'); }
      else if (dup[clave] === undefined) {
        estado[c] = false;
        clearTimeout(temporizador[c]);
        temporizador[c] = setTimeout(function () { consultar(input, d, v, clave); }, 350);
        if (mostrar) { var f = fb(input); input.classList.remove('is-invalid', 'is-valid'); if (f) { f.textContent = 'Comprobando disponibilidad…'; f.classList.remove('ok'); } }
        return;
      }
    }
    estado[c] = !msg;
    if (mostrar) { marcar(input, msg, !msg); }
    actualizarBoton();
  }

  function consultar(input, campo, valor, clave) {
    fetch('/User/disponible?campo=' + encodeURIComponent(campo) + '&valor=' + encodeURIComponent(valor), { credentials: 'same-origin' })
      .then(function (r) { return r.json(); })
      .then(function (j) {
        dup[clave] = j.disponible;
        if (input.value === valor) { validar(input, tocado[input.getAttribute('data-campo')] !== false); }
      })
      .catch(function () { dup[clave] = true; if (input.value === valor) { validar(input, true); } });
  }

  function actualizarBoton() {
    var todos = true;
    campos.forEach(function (i) { if (!estado[i.getAttribute('data-campo')]) { todos = false; } });
    boton.disabled = !todos;
    ayuda.textContent = todos ? '¡Todo listo! Ya puedes crear tu cuenta.' : 'El botón se activa cuando todos los campos son correctos.';
  }

  campos.forEach(function (i) {
    var ev = (i.type === 'checkbox' || i.tagName === 'SELECT') ? 'change' : 'input';
    i.addEventListener(ev, function () {
      tocado[i.getAttribute('data-campo')] = true;
      validar(i, true);
      if (i.getAttribute('data-campo') === 'clave' && form.elements.clave2.value) { validar(form.elements.clave2, true); }
    });
    i.addEventListener('blur', function () { tocado[i.getAttribute('data-campo')] = true; validar(i, true); });
    validar(i, false);                                  // estado inicial (si el servidor devolvió datos)
  });
  reqClave(form.elements.clave.value);

  form.addEventListener('submit', function (e) {
    var ok = true;
    campos.forEach(function (i) { validar(i, true); if (!estado[i.getAttribute('data-campo')]) { ok = false; } });
    if (!ok) { e.preventDefault(); }
  });
})();
