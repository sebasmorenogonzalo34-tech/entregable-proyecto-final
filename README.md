# Xportbike – Sitio web + Panel administrativo (Python / Django)

Proyecto hecho siguiendo las presentaciones del instructor (estructura `provewill`):
app `Xportbike` dentro del proyecto, carpetas `Templates` y `Public` (Css, Img, Js, fonts),
`Inc/header.html` y `Inc/footer.html`, vistas con nombres tipo `Produinsertar`, `Produmostrar`...,
login con `authenticate/login/logout`, MySQL/MariaDB y **sin** `django.contrib.admin`.

## Módulos (NOTA4) y extras
| Módulo | Rutas | Cómo guarda |
|---|---|---|
| CLIENTES | `/Cliente/insertar, mostrar, editar/<id>, eliminar` | Procedimientos almacenados (`connection.cursor()`, como Proveedor) |
| PRODUCTOS | `/Producto/...` + `/Producto/api` (modal de detalle y PDF) | ORM + imagen en `Public/Img/productos` |
| MOTOS 3D | `/Moto/<id>` | Visor 3D del producto (campo `modelo3d`) |
| VENTAS | `/Venta/...` | ORM, descuenta/devuelve stock |
| USUARIO | `/Usuario/...` | `django.contrib.auth.User` |
| LOGIN | `/User/login`, `/User/registro`, `/User/salir` | Sesión de Django |
| SERVICIOS (extra) | `/Servicio/...` | ORM + imagen en `Public/Img/servicios`; alimenta la web pública |

Sitio público: `/` (Home con carrusel y galería), `/Servicios`, `/Productos`, `/Contactenos` y botón **Ingresar** → login → `/Panel`.
Todo lo que se cree en Servicios/Productos aparece automáticamente en la web (Nota 1).

## Roles, registro y compras (actualización de diciembre)
- **Roles** (grupos de Django): `Administrador` (todo, incluye Usuarios y roles), `Empleado` (clientes, productos, servicios, ventas, pedidos y mensajes) y `Cliente` (catálogo, carrito, sus pedidos y su perfil). El superusuario es Administrador. Rutas protegidas con `requiere_rol` (`Xportbike/seguridad.py`).
- **Registro** `/User/registro`: validaciones en tiempo real con JavaScript (`Public/Js/auth.js`): longitudes mínima/máxima, contraseña de 10+ caracteres con indicador de requisitos, confirmación, correo/usuario/documento duplicados (consulta `/User/disponible`), términos y condiciones, botón deshabilitado hasta que todo esté correcto. El servidor repite todas las reglas (`seguridad.validar_campos`).
- **Inicio de sesión** `/User/login`: con correo o usuario, validaciones en el navegador y mensaje genérico si las credenciales fallan.
- **Panel**: menú lateral fijo y dashboard (Chart.js) distinto para cada rol; `/Panel/perfil`, `/Panel/pedidos`, `/Panel/mensajes`.
- **Compras**: el cliente agrega productos o servicios al carrito (`/Carrito`) y confirma el pedido; se guarda en `pedido` y `detalle_pedido`, descuenta inventario y puede cancelarse (devuelve el stock).
- **Páginas nuevas**: `/Quienes-somos`; el formulario de contacto guarda los mensajes en la base (`mensaje_contacto`).
- Después de copiar los archivos: `python manage.py migrate` y `python manage.py crear_usuarios_demo` (usuarios `admin_demo`, `empleado_demo`, `cliente_demo`; claves en la cabecera del comando).
- La base de datos vive solo en MySQL (phpMyAdmin); el proyecto no guarda ningún archivo de base de datos. Las tablas las crea `python manage.py migrate`.

## Instalación
1. Instalar Laragon / XAMPP / WAMP y arrancar MySQL o MariaDB.
2. Crear un entorno virtual e instalar: `pip install -r requirements.txt`
   (si `mysqlclient` falla en Windows, instalar la versión wheel de PyPI).
3. Ajustar `USER` y `PASSWORD` en `Xportbike/settings.py` (DATABASES).
4. Crear la base vacía en phpMyAdmin: `CREATE DATABASE xportbike CHARACTER SET utf8mb4;`
5. `python manage.py migrate`  (crea tablas **y** los procedimientos almacenados)
6. `python manage.py createsuperuser`  (usuario para entrar al panel)
7. Opcional, datos de ejemplo: `python manage.py cargar_datos`
8. `python manage.py runserver` → http://127.0.0.1:8000/

## Motos en 3D (visor interactivo)
Cada producto puede tener un modelo 3D (`.glb`). En la web, al abrir una moto (`/Moto/<id>`) aparece el visor:
- Puntos pulsantes sobre la moto: **motor, llanta delantera/trasera, faro, suspensión, manubrio/tablero, tanque, asiento, escape y medidas**.
- Al hacer clic en un punto (o en su botón) la cámara se acerca con animación, una flecha señala la parte y se abre una tarjeta con sus datos
  (en el motor: cilindrada, tipo de motor, potencia, torque y caja; en llantas: medidas y frenos; en medidas: altura, distancia entre ejes y peso).
- Los datos solo aparecen al hacer clic. Son valores de referencia (aprox.); confirme con el fabricante.
- Desde el panel (Productos → insertar/editar) se elige el modelo 3D de cada producto.

Pasos para activarlo:
1. Copie los 13 archivos `.glb` en `Xportbike/Public/Modelos/` (ver `LEEME.txt` en esa carpeta).
   Si pesan mucho, ejecute `python optimizar_modelos.py "C:\carpeta\donde\estan\los\glb"`: reduce las texturas y deja los archivos livianos
   en `Public/Modelos` (los originales no se tocan). La geometría no se modifica.
2. `python manage.py migrate` (agrega el campo `modelo3d` a Producto).
3. `python manage.py cargar_datos` (crea las 13 motos con su modelo 3D, precio y stock editables desde el panel).
4. `python manage.py runserver` y abra http://127.0.0.1:8000/Productos

El visor usa `<model-viewer>` (Google) por CDN; para trabajar sin internet, `python descargar_librerias.py` y `USAR_CDN = False`.
Los datos de cada moto (puntos, cámaras y fichas) están en `Xportbike/modelos3d.py`.

## Portada con video (scroll)
La página de inicio abre con un video a pantalla completa que avanza o retrocede según el scroll (`Public/Video/hero_scrub.mp4`, `Js/hero.js`).
En celulares o con "reducir movimiento" se usa una versión liviana en bucle (`hero_loop.mp4`).
Para cambiar el video, recodifíquelo con un fotograma clave en cada cuadro:
`ffmpeg -i entrada.mp4 -an -vf scale=1280:720 -c:v libx264 -crf 24 -g 1 -pix_fmt yuv420p -movflags +faststart hero_scrub.mp4`
Nota de derechos: el video actual es material promocional de Kawasaki; úselo solo con fines académicos o reemplácelo por uno propio o libre de derechos.

## Librerías (Bootstrap, jQuery, SweetAlert2, jsPDF, Font Awesome)
Por defecto se cargan por CDN (`USAR_CDN = True`). Para trabajar sin internet ejecute una vez
`python descargar_librerias.py` y ponga `USAR_CDN = False`; las plantillas usarán `Public/Css`, `Public/Js` y `Public/fonts`.

## Entrega (NOTA3 y NOTA5)
Entrega final: 7 de diciembre de 2026. Si la presentación 5 pide separar por módulo/aplicación,
cada módulo (Cliente, Producto, Servicio, Venta, Usuario) se separa en su propia app moviendo sus vistas, plantillas y rutas.


## Fotos de las motos

Cada moto tiene su carpeta en `Xportbike/Public/Img/motos/<modelo>/` (lista completa en `LEEME.txt`).
Copia ahí sus fotos como `1.jpg` (portada del inicio y de Productos), `2.jpg`, `3.jpg`... (galería en la página de la moto).
Si una moto no tiene fotos, el inicio muestra su marca en una tarjeta de color en vez del render 3D.
También puedes subir una foto desde el panel (Productos → editar): se usa cuando no hay fotos en la carpeta.

## Videos que avanzan con el scroll

`hero.js` descarga el video completo a memoria antes de usarlo. Es necesario porque el servidor de desarrollo de Django
no admite peticiones por rangos y, sin eso, el navegador no puede saltar a otro segundo del video (se queda en el 0).


## Subir un modelo 3D propio (.glb)

En **Productos > Agregar / Editar** hay un campo "O sube tu propio modelo 3D (archivo .glb, máx. 30 MB)".
El archivo se valida (extensión, tamaño y formato GLB) y se guarda en `Xportbike/Public/Modelos/subidos/`.
La moto aparece en "Explora en 3D" y su ficha usa el visor con información básica (nombre, precio, descripción y fotos).
Al reemplazar el modelo o eliminar el producto, el archivo anterior se borra. No requiere migraciones.


## Pagos de demostración y stock

- Flujo del cliente: Carrito > **Continuar al pago** > elegir **Tarjeta**, **Transferencia (PSE)** o **Efectivo** > confirmar.
- **No se cobra nada.** En la tarjeta sirve cualquier número (8 a 19 dígitos), un vencimiento MM/AA y un CVV de 3 o 4 dígitos; hay un botón "Rellenar con datos de prueba". Del número solo se guarda la marca y los últimos 4 dígitos; el CVV nunca se guarda.
- Tarjeta y transferencia: pago **Pagado** al instante y pedido **Confirmado**. Efectivo: pago **Pendiente** hasta que el personal pulse "Registrar pago recibido" (o marque el pedido como Entregado).
- Stock: al confirmar se descuenta en una transacción con bloqueo de filas; si otro cliente compró antes, la compra se rechaza y el carrito se ajusta. Cancelar un pedido devuelve las unidades (no se puede cancelar uno ya entregado). Un producto agotado no se puede agregar al carrito.
- Reporte al administrador: **Pedidos web** (con método, estado de pago y referencia; insignia con los pedidos nuevos), filtro **Por cobrar** y el dashboard (por cobrar, ingresos, gráfico por método de pago).
- Comando para las fotos de servicios: `python manage.py fotos_servicios` (la foto del escape se ve sola).
- Después de copiar los archivos: `python manage.py migrate` (migración 0005).
