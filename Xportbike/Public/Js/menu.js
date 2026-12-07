// Panel deslizante del login (Inscribirse / Iniciar sesión).
// Si la página no tiene estos botones no hace nada.
(function () {
  var signUpButton = document.getElementById('signUp');
  var signInButton = document.getElementById('signIn');
  var container = document.getElementById('container');
  if (signUpButton && signInButton && container) {
    signUpButton.addEventListener('click', function () {
      container.classList.add('right-panel-active');
    });
    signInButton.addEventListener('click', function () {
      container.classList.remove('right-panel-active');
    });
  }
})();
