/* Pago de demostración: validación en tiempo real de la tarjeta y cambio de método */
(function () {
  var form = document.getElementById('formPago');
  if (!form) { return; }
  var $ = function (id) { return document.getElementById(id); };
  var radios = [].slice.call(form.querySelectorAll('input[name=metodo]'));
  var paneles = [].slice.call(form.querySelectorAll('.pago-panel'));
  var num = $('numero'), nom = $('titular'), ven = $('venc'), cvv = $('cvv'), banco = $('banco');
  var total = $('txtPagar') ? $('txtPagar').textContent.replace('Pagar ', '') : '';

  function metodo() { var r = radios.filter(function (x) { return x.checked; })[0]; return r ? r.value : ''; }

  function mostrar() {
    var m = metodo();
    paneles.forEach(function (p) { p.hidden = p.dataset.panel !== m; });
    $('txtPagar').textContent = m === 'Efectivo' ? 'Confirmar pedido (pago en efectivo)' : 'Pagar ' + total;
  }
  radios.forEach(function (r) { r.addEventListener('change', mostrar); });

  function marca(d) {
    if (/^4/.test(d)) { return 'Visa'; }
    if (/^(5[1-5]|2[2-7])/.test(d)) { return 'Mastercard'; }
    if (/^3[47]/.test(d)) { return 'American Express'; }
    return 'Tarjeta';
  }
  function marcar(el, ok, msg) {
    el.classList.toggle('is-valid', ok); el.classList.toggle('is-invalid', !ok);
    var fb = el.parentNode.querySelector('.fb'); if (fb) { fb.textContent = ok ? '' : msg; fb.classList.remove('ok'); }
    return ok;
  }

  function vNum() {
    var d = num.value.replace(/\D/g, '');
    return marcar(num, d.length >= 8 && d.length <= 19, 'Escriba un número de tarjeta (de 8 a 19 dígitos). Sirve cualquiera.');
  }
  function vNom() { return marcar(nom, /^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ' .-]{3,40}$/.test(nom.value.trim()), 'Escriba el nombre del titular (3 a 40 letras).'); }
  function vVen() { return marcar(ven, /^(0[1-9]|1[0-2])\/\d{2}$/.test(ven.value), 'Use el formato MM/AA (ej. 12/30).'); }
  function vCvv() { return marcar(cvv, /^\d{3,4}$/.test(cvv.value), 'El código tiene 3 o 4 dígitos.'); }
  function vBanco() { return marcar(banco, banco.value !== '', 'Seleccione su banco.'); }

  num.addEventListener('input', function () {
    var d = num.value.replace(/\D/g, '').slice(0, 19);
    var amex = /^3[47]/.test(d);
    var g = amex ? d.replace(/^(\d{0,4})(\d{0,6})(\d{0,5}).*/, function (_, a, b, c) { return [a, b, c].filter(Boolean).join(' '); })
                 : d.replace(/(\d{4})(?=\d)/g, '$1 ');
    num.value = g;
    $('ptNum').textContent = g || '•••• •••• •••• ••••';
    $('ptMarca').textContent = marca(d);
    vNum();
  });
  nom.addEventListener('input', function () { $('ptNom').textContent = nom.value.toUpperCase() || 'NOMBRE DEL TITULAR'; vNom(); });
  ven.addEventListener('input', function () {
    var d = ven.value.replace(/\D/g, '').slice(0, 4);
    ven.value = d.length > 2 ? d.slice(0, 2) + '/' + d.slice(2) : d;
    $('ptVen').textContent = ven.value || 'MM/AA'; vVen();
  });
  cvv.addEventListener('input', function () { cvv.value = cvv.value.replace(/\D/g, '').slice(0, 4); vCvv(); });
  banco.addEventListener('change', vBanco);

  $('rellenar').addEventListener('click', function () {
    num.value = '4242 4242 4242 4242'; nom.value = 'Cliente Demostración'; ven.value = '12/30'; cvv.value = '123';
    [num, nom, ven, cvv].forEach(function (el) { el.dispatchEvent(new Event('input')); });
  });

  // ---- Entrega ----
  var entregas = [].slice.call(form.querySelectorAll('input[name=entrega]'));
  var datosEnt = $('datosEntrega');
  var dir = $('direccion_entrega'), ciu = $('ciudad_entrega'), tel = $('telefono_contacto');
  function entrega() { var r = entregas.filter(function (x) { return x.checked; })[0]; return r ? r.value : ''; }
  function mostrarEntrega() { if (datosEnt) { datosEnt.hidden = entrega() === 'Tienda'; } }
  entregas.forEach(function (r) { r.addEventListener('change', mostrarEntrega); });
  function vDir() { var n = dir.value.trim().length; return marcar(dir, n >= +dir.minLength && n <= +dir.maxLength, 'La dirección debe tener entre ' + dir.minLength + ' y ' + dir.maxLength + ' caracteres.'); }
  function vCiu() { return marcar(ciu, /^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ' .-]{3,40}$/.test(ciu.value.trim()), 'Escriba la ciudad (3 a 40 letras).'); }
  function vTel() { var d = tel.value.replace(/[\s-]/g, ''); return marcar(tel, /^\+?\d+$/.test(d) && d.length >= +tel.minLength && d.length <= +tel.maxLength, 'El teléfono debe tener entre ' + tel.minLength + ' y ' + tel.maxLength + ' dígitos.'); }
  if (dir) { dir.addEventListener('input', vDir); ciu.addEventListener('input', vCiu); tel.addEventListener('input', vTel); }

  var enviando = false;
  form.addEventListener('submit', function (e) {
    if (enviando) { e.preventDefault(); return; }               // evita pagar dos veces con doble clic
    var m = metodo(), ok = true;
    if (dir && entrega() === 'Domicilio') { ok = [vDir(), vCiu(), vTel()].every(Boolean); }
    if (!ok) { e.preventDefault(); return; }
    if (!m) { e.preventDefault(); alert('Seleccione un método de pago.'); return; }
    if (m === 'Tarjeta') { ok = [vNom(), vNum(), vVen(), vCvv()].every(Boolean); }
    if (m === 'Transferencia') { ok = vBanco(); }
    if (!ok) { e.preventDefault(); return; }
    enviando = true;
    $('btnPagar').disabled = true;
    if (m !== 'Efectivo') {                                      // pequeña pausa para simular el procesamiento
      e.preventDefault();
      $('pagoOverlay').hidden = false;
      setTimeout(function () { form.submit(); }, 1400);
    }
  });
  mostrar();
  mostrarEntrega();
})();
