-- =====================================================================
--  XPORTBIKE - Script SQL de la base de datos (MySQL / MariaDB, phpMyAdmin + XAMPP)
--  Incluye: creación de tablas, relaciones (claves primarias y foráneas), procedimientos
--  almacenados y datos de prueba.
--
--  OPCIÓN A (recomendada con Django): crear solo la base y ejecutar  python manage.py migrate
--           (Django crea estas mismas tablas) y luego  python manage.py crear_usuarios_demo
--  OPCIÓN B (solo SQL): importar este archivo completo en phpMyAdmin. Úselo en una base vacía
--           y NO ejecute migrate después (las tablas ya existirían).
--
--  Usuarios de prueba (contraseñas cifradas con PBKDF2, nunca en texto plano):
--     admin_demo / Admin2026*xp      (Administrador)
--     empleado_demo / Empleado2026*xp (Empleado)
--     cliente_demo / Cliente2026*xp   (Cliente)
-- =====================================================================
CREATE DATABASE IF NOT EXISTS xportbike CHARACTER SET utf8mb4 COLLATE utf8mb4_spanish_ci;
USE xportbike;
SET FOREIGN_KEY_CHECKS = 0;

-- ---------- Usuarios, roles y permisos (tablas de autenticación de Django) ----------
DROP TABLE IF EXISTS auth_user_groups, auth_user, auth_group;
CREATE TABLE auth_group (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(150) NOT NULL UNIQUE
) ENGINE=InnoDB;                                              -- ROLES: Administrador, Empleado, Cliente

CREATE TABLE auth_user (
  id INT AUTO_INCREMENT PRIMARY KEY,
  password VARCHAR(128) NOT NULL,
  last_login DATETIME(6) NULL,
  is_superuser TINYINT(1) NOT NULL,
  username VARCHAR(150) NOT NULL UNIQUE,
  first_name VARCHAR(150) NOT NULL,
  last_name VARCHAR(150) NOT NULL,
  email VARCHAR(254) NOT NULL,
  is_staff TINYINT(1) NOT NULL,
  is_active TINYINT(1) NOT NULL,
  date_joined DATETIME(6) NOT NULL
) ENGINE=InnoDB;                                              -- USUARIOS

CREATE TABLE auth_user_groups (                               -- relación usuario - rol
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  group_id INT NOT NULL,
  UNIQUE KEY (user_id, group_id),
  FOREIGN KEY (user_id) REFERENCES auth_user(id) ON DELETE CASCADE,
  FOREIGN KEY (group_id) REFERENCES auth_group(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ---------- Entidades del negocio ----------
DROP TABLE IF EXISTS detalle_pedido, pedido, venta, mensaje_contacto, servicio, producto, categoria, cliente;

CREATE TABLE categoria (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  nombre VARCHAR(30) NOT NULL UNIQUE
) ENGINE=InnoDB;

CREATE TABLE cliente (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  nombre VARCHAR(100) NOT NULL,
  documento VARCHAR(20) NOT NULL UNIQUE,
  telefono VARCHAR(20) NOT NULL,
  email VARCHAR(50) NOT NULL,
  direccion VARCHAR(150) NOT NULL,
  estado VARCHAR(10) NOT NULL,
  tipo_documento VARCHAR(5) NULL,
  usuario_id INT NULL UNIQUE,
  FOREIGN KEY (usuario_id) REFERENCES auth_user(id) ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE TABLE producto (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  nombre VARCHAR(60) NOT NULL,
  categoria VARCHAR(30) NOT NULL,                             -- coincide con categoria.nombre
  precio BIGINT NOT NULL,
  foto VARCHAR(100) NOT NULL,
  cantidad BIGINT NOT NULL,                                   -- inventario
  descripcion VARCHAR(250) NOT NULL,
  fecha VARCHAR(10) NOT NULL,
  modelo3d VARCHAR(80) NOT NULL DEFAULT ''
) ENGINE=InnoDB;

CREATE TABLE servicio (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  nombre VARCHAR(80) NOT NULL,
  descripcion VARCHAR(300) NOT NULL,
  precio BIGINT NOT NULL,
  foto VARCHAR(100) NOT NULL,
  fecha VARCHAR(10) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE venta (                                          -- ventas registradas por el personal
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  cliente_id BIGINT NOT NULL,
  producto_id BIGINT NOT NULL,
  usuario_id INT NULL,
  cantidad BIGINT NOT NULL,
  total BIGINT NOT NULL,
  fecha VARCHAR(10) NOT NULL,
  estado VARCHAR(10) NOT NULL,
  FOREIGN KEY (cliente_id) REFERENCES cliente(id) ON DELETE RESTRICT,
  FOREIGN KEY (producto_id) REFERENCES producto(id) ON DELETE RESTRICT,
  FOREIGN KEY (usuario_id) REFERENCES auth_user(id) ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE TABLE pedido (                                         -- compras hechas por el cliente en el sitio
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  cliente_id BIGINT NOT NULL,
  usuario_id INT NULL,
  fecha DATETIME(6) NOT NULL,
  total BIGINT NOT NULL,
  estado VARCHAR(15) NOT NULL DEFAULT 'Pendiente',            -- Pendiente, Confirmado, Enviado, Entregado, Cancelado
  FOREIGN KEY (cliente_id) REFERENCES cliente(id) ON DELETE RESTRICT,
  FOREIGN KEY (usuario_id) REFERENCES auth_user(id) ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE TABLE detalle_pedido (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  pedido_id BIGINT NOT NULL,
  producto_id BIGINT NULL,
  servicio_id BIGINT NULL,
  nombre VARCHAR(100) NOT NULL,
  cantidad BIGINT NOT NULL,
  precio BIGINT NOT NULL,
  subtotal BIGINT NOT NULL,
  FOREIGN KEY (pedido_id) REFERENCES pedido(id) ON DELETE CASCADE,
  FOREIGN KEY (producto_id) REFERENCES producto(id) ON DELETE SET NULL,
  FOREIGN KEY (servicio_id) REFERENCES servicio(id) ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE TABLE mensaje_contacto (                               -- datos de contacto (formulario del sitio)
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  nombre VARCHAR(60) NOT NULL,
  email VARCHAR(60) NOT NULL,
  asunto VARCHAR(80) NOT NULL,
  mensaje LONGTEXT NOT NULL,
  fecha DATETIME(6) NOT NULL,
  leido TINYINT(1) NOT NULL DEFAULT 0
) ENGINE=InnoDB;

SET FOREIGN_KEY_CHECKS = 1;

-- ---------- Procedimientos almacenados del módulo Clientes ----------
DELIMITER $$
DROP PROCEDURE IF EXISTS p_insertarcliente$$
CREATE PROCEDURE p_insertarcliente(
    IN p_nombre VARCHAR(100), IN p_documento VARCHAR(20), IN p_telefono VARCHAR(20),
    IN p_email VARCHAR(50), IN p_direccion VARCHAR(150))
BEGIN
    INSERT INTO cliente (nombre, documento, telefono, email, direccion, estado)
    VALUES (p_nombre, p_documento, p_telefono, p_email, p_direccion, 'Activo');
END$$

DROP PROCEDURE IF EXISTS p_mostrarclientes$$
CREATE PROCEDURE p_mostrarclientes()
BEGIN
    SELECT id, nombre, documento, telefono, email, direccion, estado
    FROM cliente ORDER BY nombre;
END$$

DROP PROCEDURE IF EXISTS p_consucliente$$
CREATE PROCEDURE p_consucliente(IN p_id INT)
BEGIN
    SELECT id, nombre, documento, telefono, email, direccion, estado
    FROM cliente WHERE id = p_id;
END$$

DROP PROCEDURE IF EXISTS p_editarcliente$$
CREATE PROCEDURE p_editarcliente(
    IN p_nombre VARCHAR(100), IN p_documento VARCHAR(20), IN p_telefono VARCHAR(20),
    IN p_email VARCHAR(50), IN p_direccion VARCHAR(150), IN p_id INT)
BEGIN
    UPDATE cliente
    SET nombre = p_nombre, documento = p_documento, telefono = p_telefono,
        email = p_email, direccion = p_direccion
    WHERE id = p_id;
END$$

DROP PROCEDURE IF EXISTS p_eliminarcliente$$
CREATE PROCEDURE p_eliminarcliente(IN p_id INT)
BEGIN
    DELETE FROM cliente WHERE id = p_id;
END$$
DELIMITER ;

-- =====================================================================
--  DATOS DE PRUEBA
-- =====================================================================
INSERT INTO auth_group (id, name) VALUES (1,'Administrador'),(2,'Empleado'),(3,'Cliente');

INSERT INTO auth_user (id, password, last_login, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined) VALUES
(1,'pbkdf2_sha256$1000000$saltAdmin0001$lB7XGRDYozrjR+Cp3mpNxBY7Chj1f6YNbZkSTwNBEIc=',NULL,1,'admin_demo','Ana','Administradora','admin_demo@xportbike.com',1,1,NOW()),
(2,'pbkdf2_sha256$1000000$saltEmple0002$lzMrBc1iRuwlYCCFFaC9PQxVEQYFY3TNKcXxCLFTIkU=',NULL,0,'empleado_demo','Eduardo','Empleado','empleado_demo@xportbike.com',0,1,NOW()),
(3,'pbkdf2_sha256$1000000$saltClien0003$9PNPTzrylmrl1m3LHTb3UAjngUyF8qtP1PSNoyfF6eE=',NULL,0,'cliente_demo','Carlos','Cliente','cliente_demo@xportbike.com',0,1,NOW());

INSERT INTO auth_user_groups (user_id, group_id) VALUES (1,1),(2,2),(3,3);

INSERT INTO categoria (nombre) VALUES ('Motos'),('Cascos'),('Indumentaria'),('Repuestos'),('Accesorios');

INSERT INTO cliente (id, nombre, documento, tipo_documento, telefono, email, direccion, estado, usuario_id) VALUES
(1,'Carlos Cliente','1000000001','CC','3001234567','cliente_demo@xportbike.com','Calle 10 # 43D-20, Medellín','Activo',3),
(2,'Laura Gómez','1000000002','CC','3109876543','laura.gomez@correo.com','Carrera 45 # 12-30, Envigado','Activo',NULL),
(3,'Andrés Restrepo','1000000003','CC','3205554433','andres.r@correo.com','Calle 50 # 80-10, Bello','Activo',NULL);

INSERT INTO producto (id, nombre, categoria, precio, foto, cantidad, descripcion, fecha, modelo3d) VALUES
(1,'Kawasaki Ninja ZX-10R 2008','Motos',32900000,'moto_2008_kawasaki_ninja_zx-10r-em.png',3,'Superdeportiva de 998 cc con ram air y chasis de aluminio.','2026-12-01','2008_kawasaki_ninja_zx-10r-em'),
(2,'Yamaha MT-09 SP 2025','Motos',45900000,'moto_2025_yamaha_mt-09_sp_v4.png',2,'Naked de 3 cilindros con suspensión premium y gran torque.','2026-12-01','2025_yamaha_mt-09_sp_v4'),
(3,'Casco integral Racing','Cascos',890000,'demo_casco_integral.svg',15,'Casco integral con visor antivaho, ventilación y certificación DOT.','2026-12-01',''),
(4,'Chaqueta Racing Pro','Indumentaria',780000,'demo_chaqueta.svg',10,'Chaqueta en cuero con protecciones en codos, hombros y espalda.','2026-12-01',''),
(5,'Guantes de pista','Indumentaria',320000,'demo_guantes.svg',4,'Guantes con protección en nudillos y palma reforzada.','2026-12-01',''),
(6,'Escape deportivo Slip-On','Repuestos',1450000,'demo_escape.svg',5,'Escape en acero inoxidable con acabado en carbono.','2026-12-01','');

INSERT INTO servicio (id, nombre, descripcion, precio, foto, fecha) VALUES
(1,'Mantenimiento y puesta a punto','Cambio de aceite, filtros, frenos, cadena y sincronización con herramienta especializada.',120000,'demo_mantenimiento.svg','2026-12-01'),
(2,'Pruebas de manejo','Agenda una prueba y siente en carretera el desempeño de nuestros modelos deportivos.',0,'demo_pruebas.svg','2026-12-01'),
(3,'Personalización y accesorios','Escapes, manubrios, asientos y protecciones instaladas por técnicos certificados.',250000,'demo_personalizacion.svg','2026-12-01'),
(4,'Asesoría personalizada','Te ayudamos a elegir la moto, el casco y el equipo ideal según tu experiencia.',0,'demo_asesoria.svg','2026-12-01');

INSERT INTO venta (cliente_id, producto_id, usuario_id, cantidad, total, fecha, estado) VALUES
(2,3,2,1,890000,'2026-12-02','Pagada'),
(3,4,2,1,780000,'2026-12-03','Pagada');

INSERT INTO pedido (id, cliente_id, usuario_id, fecha, total, estado) VALUES
(1,1,3,NOW(),1210000,'Pendiente');
INSERT INTO detalle_pedido (pedido_id, producto_id, servicio_id, nombre, cantidad, precio, subtotal) VALUES
(1,5,NULL,'Guantes de pista',1,320000,320000),
(1,3,NULL,'Casco integral Racing',1,890000,890000);

INSERT INTO mensaje_contacto (nombre, email, asunto, mensaje, fecha, leido) VALUES
('Juan Pérez','juan.perez@correo.com','Consulta por la Ninja ZX-10R','Hola, quisiera saber si la moto tiene financiación y cuándo puedo hacer la prueba de manejo.',NOW(),0);
