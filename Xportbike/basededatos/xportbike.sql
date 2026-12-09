-- phpMyAdmin SQL Dump
-- version 5.2.3
-- https://www.phpmyadmin.net/
--
-- Servidor: 127.0.0.1
-- Tiempo de generación: 09-12-2026 a las 04:50:35
-- Versión del servidor: 10.11.16-MariaDB
-- Versión de PHP: 8.3.36

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

CREATE DATABASE IF NOT EXISTS `xportbike` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE `xportbike`;

SET FOREIGN_KEY_CHECKS=0;
DROP PROCEDURE IF EXISTS `p_consucliente`;
DROP PROCEDURE IF EXISTS `p_editarcliente`;
DROP PROCEDURE IF EXISTS `p_eliminarcliente`;
DROP PROCEDURE IF EXISTS `p_insertarcliente`;
DROP PROCEDURE IF EXISTS `p_mostrarclientes`;
DROP TABLE IF EXISTS `auth_group`;
DROP TABLE IF EXISTS `auth_group_permissions`;
DROP TABLE IF EXISTS `auth_permission`;
DROP TABLE IF EXISTS `auth_user`;
DROP TABLE IF EXISTS `auth_user_groups`;
DROP TABLE IF EXISTS `auth_user_user_permissions`;
DROP TABLE IF EXISTS `categoria`;
DROP TABLE IF EXISTS `cliente`;
DROP TABLE IF EXISTS `detalle_pedido`;
DROP TABLE IF EXISTS `django_content_type`;
DROP TABLE IF EXISTS `django_migrations`;
DROP TABLE IF EXISTS `django_session`;
DROP TABLE IF EXISTS `mensaje_contacto`;
DROP TABLE IF EXISTS `pedido`;
DROP TABLE IF EXISTS `producto`;
DROP TABLE IF EXISTS `servicio`;
DROP TABLE IF EXISTS `venta`;


--
-- Base de datos: `xportbike`
--

DELIMITER $$
--
-- Procedimientos
--
CREATE PROCEDURE `p_consucliente` (IN `p_id` INT)   BEGIN
    SELECT id, nombre, documento, telefono, email, direccion, estado
    FROM cliente WHERE id = p_id;
END$$

CREATE PROCEDURE `p_editarcliente` (IN `p_nombre` VARCHAR(100), IN `p_documento` VARCHAR(20), IN `p_telefono` VARCHAR(20), IN `p_email` VARCHAR(50), IN `p_direccion` VARCHAR(150), IN `p_id` INT)   BEGIN
    UPDATE cliente
    SET nombre = p_nombre, documento = p_documento, telefono = p_telefono,
        email = p_email, direccion = p_direccion
    WHERE id = p_id;
END$$

CREATE PROCEDURE `p_eliminarcliente` (IN `p_id` INT)   BEGIN
    DELETE FROM cliente WHERE id = p_id;
END$$

CREATE PROCEDURE `p_insertarcliente` (IN `p_nombre` VARCHAR(100), IN `p_documento` VARCHAR(20), IN `p_telefono` VARCHAR(20), IN `p_email` VARCHAR(50), IN `p_direccion` VARCHAR(150))   BEGIN
    INSERT INTO cliente (nombre, documento, telefono, email, direccion, estado)
    VALUES (p_nombre, p_documento, p_telefono, p_email, p_direccion, 'Activo');
END$$

CREATE PROCEDURE `p_mostrarclientes` ()   BEGIN
    SELECT id, nombre, documento, telefono, email, direccion, estado
    FROM cliente ORDER BY nombre;
END$$

DELIMITER ;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `auth_group`
--

CREATE TABLE `auth_group` (
  `id` int(11) NOT NULL,
  `name` varchar(150) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `auth_group`
--

INSERT INTO `auth_group` (`id`, `name`) VALUES
(1, 'Administrador'),
(3, 'Cliente'),
(2, 'Empleado');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `auth_group_permissions`
--

CREATE TABLE `auth_group_permissions` (
  `id` bigint(20) NOT NULL,
  `group_id` int(11) NOT NULL,
  `permission_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `auth_permission`
--

CREATE TABLE `auth_permission` (
  `id` int(11) NOT NULL,
  `name` varchar(255) NOT NULL,
  `content_type_id` int(11) NOT NULL,
  `codename` varchar(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `auth_permission`
--

INSERT INTO `auth_permission` (`id`, `name`, `content_type_id`, `codename`) VALUES
(1, 'Can add permission', 1, 'add_permission'),
(2, 'Can change permission', 1, 'change_permission'),
(3, 'Can delete permission', 1, 'delete_permission'),
(4, 'Can view permission', 1, 'view_permission'),
(5, 'Can add group', 2, 'add_group'),
(6, 'Can change group', 2, 'change_group'),
(7, 'Can delete group', 2, 'delete_group'),
(8, 'Can view group', 2, 'view_group'),
(9, 'Can add user', 3, 'add_user'),
(10, 'Can change user', 3, 'change_user'),
(11, 'Can delete user', 3, 'delete_user'),
(12, 'Can view user', 3, 'view_user'),
(13, 'Can add content type', 4, 'add_contenttype'),
(14, 'Can change content type', 4, 'change_contenttype'),
(15, 'Can delete content type', 4, 'delete_contenttype'),
(16, 'Can view content type', 4, 'view_contenttype'),
(17, 'Can add session', 5, 'add_session'),
(18, 'Can change session', 5, 'change_session'),
(19, 'Can delete session', 5, 'delete_session'),
(20, 'Can view session', 5, 'view_session'),
(21, 'Can add cliente', 6, 'add_cliente'),
(22, 'Can change cliente', 6, 'change_cliente'),
(23, 'Can delete cliente', 6, 'delete_cliente'),
(24, 'Can view cliente', 6, 'view_cliente'),
(25, 'Can add producto', 7, 'add_producto'),
(26, 'Can change producto', 7, 'change_producto'),
(27, 'Can delete producto', 7, 'delete_producto'),
(28, 'Can view producto', 7, 'view_producto'),
(29, 'Can add servicio', 8, 'add_servicio'),
(30, 'Can change servicio', 8, 'change_servicio'),
(31, 'Can delete servicio', 8, 'delete_servicio'),
(32, 'Can view servicio', 8, 'view_servicio'),
(33, 'Can add venta', 9, 'add_venta'),
(34, 'Can change venta', 9, 'change_venta'),
(35, 'Can delete venta', 9, 'delete_venta'),
(36, 'Can view venta', 9, 'view_venta'),
(37, 'Can add categoria', 10, 'add_categoria'),
(38, 'Can change categoria', 10, 'change_categoria'),
(39, 'Can delete categoria', 10, 'delete_categoria'),
(40, 'Can view categoria', 10, 'view_categoria'),
(41, 'Can add pedido', 11, 'add_pedido'),
(42, 'Can change pedido', 11, 'change_pedido'),
(43, 'Can delete pedido', 11, 'delete_pedido'),
(44, 'Can view pedido', 11, 'view_pedido'),
(45, 'Can add detalle pedido', 12, 'add_detallepedido'),
(46, 'Can change detalle pedido', 12, 'change_detallepedido'),
(47, 'Can delete detalle pedido', 12, 'delete_detallepedido'),
(48, 'Can view detalle pedido', 12, 'view_detallepedido'),
(49, 'Can add mensaje', 13, 'add_mensaje'),
(50, 'Can change mensaje', 13, 'change_mensaje'),
(51, 'Can delete mensaje', 13, 'delete_mensaje'),
(52, 'Can view mensaje', 13, 'view_mensaje');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `auth_user`
--

CREATE TABLE `auth_user` (
  `id` int(11) NOT NULL,
  `password` varchar(128) NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `username` varchar(150) NOT NULL,
  `first_name` varchar(150) NOT NULL,
  `last_name` varchar(150) NOT NULL,
  `email` varchar(254) NOT NULL,
  `is_staff` tinyint(1) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `date_joined` datetime(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `auth_user`
--

INSERT INTO `auth_user` (`id`, `password`, `last_login`, `is_superuser`, `username`, `first_name`, `last_name`, `email`, `is_staff`, `is_active`, `date_joined`) VALUES
(1, 'pbkdf2_sha256$1000000$0ii9qq0gWddmSXHwWjwx2V$FAAF8iGJpkAIQahzkkslUJmDzxnihpuxxF/0kdfW4zI=', '2026-12-09 00:02:22.770240', 1, 'sebastian', '', '', 'sebasmorenogonzalo34@gmail.com', 1, 1, '2026-12-06 08:14:24.180138'),
(2, 'pbkdf2_sha256$1000000$tieEmHT8OEw8dBkfqghYbK$qaz2BqwIQiTYoO1CnRXo4UffNa2ZwyyOC51XmrWsukQ=', '2026-12-08 23:27:21.675712', 0, 'admin_demo', 'Ana', 'Administradora', 'admin_demo@xportbike.com', 0, 1, '2026-12-07 03:29:54.215914'),
(3, 'pbkdf2_sha256$1000000$eR8RdEEh0lLN2JtMJuHWND$gfg7++AwqrTAjZSVotvP53CPzcty3YCw3gN8KWHSomE=', '2026-12-07 03:37:23.671415', 0, 'empleado_demo', 'Eduardo', 'Empleado', 'empleado_demo@xportbike.com', 0, 1, '2026-12-07 03:29:54.398782'),
(4, 'pbkdf2_sha256$1000000$JsqTFzDNsiALr9WCsl22X2$0aciu5aI+MCwyacr35bpK2RcDoxA3gIWiO6luwqxMzE=', '2026-12-09 00:04:13.685134', 0, 'cliente_demo', 'Carlos', 'Cliente', 'cliente_demo@xportbike.com', 0, 1, '2026-12-07 03:29:54.600212'),
(5, 'pbkdf2_sha256$1000000$s2vcLjd8rW6AwID99Aup5R$vGSR0hidgFRCKxaYOTAWF/ZApKREtbX3XK+XZTQm6uc=', '2026-12-08 23:35:48.803468', 0, 'prueba_flujo', 'Prueba', 'Flujo', 'prueba_flujo@correo.com', 0, 1, '2026-12-08 23:08:35.912080');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `auth_user_groups`
--

CREATE TABLE `auth_user_groups` (
  `id` bigint(20) NOT NULL,
  `user_id` int(11) NOT NULL,
  `group_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `auth_user_groups`
--

INSERT INTO `auth_user_groups` (`id`, `user_id`, `group_id`) VALUES
(1, 2, 1),
(2, 3, 2),
(3, 4, 3),
(4, 5, 3);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `auth_user_user_permissions`
--

CREATE TABLE `auth_user_user_permissions` (
  `id` bigint(20) NOT NULL,
  `user_id` int(11) NOT NULL,
  `permission_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `categoria`
--

CREATE TABLE `categoria` (
  `id` bigint(20) NOT NULL,
  `nombre` varchar(30) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `categoria`
--

INSERT INTO `categoria` (`id`, `nombre`) VALUES
(2, 'Accesorios'),
(4, 'Cascos'),
(3, 'Indumentaria'),
(5, 'Motos'),
(1, 'Repuestos');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `cliente`
--

CREATE TABLE `cliente` (
  `id` bigint(20) NOT NULL,
  `nombre` varchar(100) NOT NULL,
  `documento` varchar(20) NOT NULL,
  `telefono` varchar(20) NOT NULL,
  `email` varchar(50) NOT NULL,
  `direccion` varchar(150) NOT NULL,
  `estado` varchar(10) NOT NULL,
  `tipo_documento` varchar(5) DEFAULT NULL,
  `usuario_id` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `cliente`
--

INSERT INTO `cliente` (`id`, `nombre`, `documento`, `telefono`, `email`, `direccion`, `estado`, `tipo_documento`, `usuario_id`) VALUES
(1, 'Carlos Gómez', '1017123456', '3001234567', 'carlos@correo.com', 'Cra 70 # 12-30, Medellín', 'Activo', NULL, NULL),
(2, 'Laura Restrepo', '43987654', '3109876543', 'laura@correo.com', 'Cl 50 # 40-15, Envigado', 'Activo', NULL, NULL),
(3, 'Carlos Cliente', '1000000001', '3001234567', 'cliente_demo@xportbike.com', 'Calle 10 # 43D-20, Medellín', 'Activo', 'CC', 4),
(4, 'Prueba Flujo', '1098765432', '3105551234', 'prueba_flujo@correo.com', 'Calle 10 # 5-20 Bogota', 'Activo', 'CC', 5);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `detalle_pedido`
--

CREATE TABLE `detalle_pedido` (
  `id` bigint(20) NOT NULL,
  `nombre` varchar(100) NOT NULL,
  `cantidad` bigint(20) NOT NULL,
  `precio` bigint(20) NOT NULL,
  `subtotal` bigint(20) NOT NULL,
  `pedido_id` bigint(20) NOT NULL,
  `producto_id` bigint(20) DEFAULT NULL,
  `servicio_id` bigint(20) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `detalle_pedido`
--

INSERT INTO `detalle_pedido` (`id`, `nombre`, `cantidad`, `precio`, `subtotal`, `pedido_id`, `producto_id`, `servicio_id`) VALUES
(1, 'Yamaha XJ6 F 2011', 1, 21900000, 21900000, 1, 2, NULL),
(2, 'Suzuki GSX-R 600 2017', 1, 36900000, 36900000, 2, 3, NULL),
(3, 'Guantes de pista', 2, 320000, 640000, 3, 16, NULL),
(4, 'Escape deportivo Slip-On', 1, 1450000, 1450000, 4, 17, NULL),
(5, 'Casco integral Racing', 1, 890000, 890000, 5, 14, NULL),
(6, 'Mantenimiento y puesta a punto', 1, 120000, 120000, 6, NULL, 1),
(7, 'Guantes de pista', 1, 320000, 320000, 7, 16, NULL),
(8, 'Guantes de pista', 1, 320000, 320000, 8, 16, NULL),
(9, 'Casco integral Racing', 1, 890000, 890000, 9, 14, NULL),
(10, 'Yamaha XJ6 F 2011', 1, 21900000, 21900000, 10, 2, NULL);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `django_content_type`
--

CREATE TABLE `django_content_type` (
  `id` int(11) NOT NULL,
  `app_label` varchar(100) NOT NULL,
  `model` varchar(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `django_content_type`
--

INSERT INTO `django_content_type` (`id`, `app_label`, `model`) VALUES
(2, 'auth', 'group'),
(1, 'auth', 'permission'),
(3, 'auth', 'user'),
(4, 'contenttypes', 'contenttype'),
(5, 'sessions', 'session'),
(10, 'Xportbike', 'categoria'),
(6, 'Xportbike', 'cliente'),
(12, 'Xportbike', 'detallepedido'),
(13, 'Xportbike', 'mensaje'),
(11, 'Xportbike', 'pedido'),
(7, 'Xportbike', 'producto'),
(8, 'Xportbike', 'servicio'),
(9, 'Xportbike', 'venta');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `django_migrations`
--

CREATE TABLE `django_migrations` (
  `id` bigint(20) NOT NULL,
  `app` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `applied` datetime(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `django_migrations`
--

INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES
(1, 'contenttypes', '0001_initial', '2026-12-06 08:13:42.518306'),
(2, 'auth', '0001_initial', '2026-12-06 08:13:42.733660'),
(3, 'Xportbike', '0001_initial', '2026-12-06 08:13:42.810198'),
(4, 'Xportbike', '0002_procedimientos_clientes', '2026-12-06 08:13:42.828186'),
(5, 'Xportbike', '0003_producto_modelo3d', '2026-12-06 08:13:42.847000'),
(6, 'contenttypes', '0002_remove_content_type_name', '2026-12-06 08:13:42.889419'),
(7, 'auth', '0002_alter_permission_name_max_length', '2026-12-06 08:13:42.910652'),
(8, 'auth', '0003_alter_user_email_max_length', '2026-12-06 08:13:42.924261'),
(9, 'auth', '0004_alter_user_username_opts', '2026-12-06 08:13:42.930041'),
(10, 'auth', '0005_alter_user_last_login_null', '2026-12-06 08:13:42.949112'),
(11, 'auth', '0006_require_contenttypes_0002', '2026-12-06 08:13:42.950266'),
(12, 'auth', '0007_alter_validators_add_error_messages', '2026-12-06 08:13:42.954340'),
(13, 'auth', '0008_alter_user_username_max_length', '2026-12-06 08:13:42.967573'),
(14, 'auth', '0009_alter_user_last_name_max_length', '2026-12-06 08:13:42.980702'),
(15, 'auth', '0010_alter_group_name_max_length', '2026-12-06 08:13:42.995470'),
(16, 'auth', '0011_update_proxy_permissions', '2026-12-06 08:13:43.001708'),
(17, 'auth', '0012_alter_user_first_name_max_length', '2026-12-06 08:13:43.015779'),
(18, 'sessions', '0001_initial', '2026-12-06 08:13:43.034099'),
(19, 'Xportbike', '0004_roles_pedidos', '2026-12-07 03:29:53.786663'),
(20, 'Xportbike', '0005_pago_pedido', '2026-12-08 23:07:08.795867'),
(21, 'Xportbike', '0006_entrega_pedido', '2026-12-08 23:56:13.596270'),
(22, 'Xportbike', '0007_servicios_fotos', '2026-12-08 23:56:13.611492'),
(23, 'Xportbike', '0008_venta_pedido_web', '2026-12-09 00:37:13.527064');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `django_session`
--

CREATE TABLE `django_session` (
  `session_key` varchar(40) NOT NULL,
  `session_data` longtext NOT NULL,
  `expire_date` datetime(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `django_session`
--


-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `mensaje_contacto`
--

CREATE TABLE `mensaje_contacto` (
  `id` bigint(20) NOT NULL,
  `nombre` varchar(60) NOT NULL,
  `email` varchar(60) NOT NULL,
  `asunto` varchar(80) NOT NULL,
  `mensaje` longtext NOT NULL,
  `fecha` datetime(6) NOT NULL,
  `leido` tinyint(1) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `pedido`
--

CREATE TABLE `pedido` (
  `id` bigint(20) NOT NULL,
  `fecha` datetime(6) NOT NULL,
  `total` bigint(20) NOT NULL,
  `estado` varchar(15) NOT NULL,
  `cliente_id` bigint(20) NOT NULL,
  `usuario_id` int(11) DEFAULT NULL,
  `metodo_pago` varchar(15) NOT NULL,
  `estado_pago` varchar(12) NOT NULL,
  `referencia_pago` varchar(30) NOT NULL,
  `detalle_pago` varchar(60) NOT NULL,
  `fecha_pago` datetime(6) DEFAULT NULL,
  `entrega` varchar(12) NOT NULL,
  `direccion_entrega` varchar(60) NOT NULL,
  `ciudad_entrega` varchar(40) NOT NULL,
  `telefono_contacto` varchar(15) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `pedido`
--

INSERT INTO `pedido` (`id`, `fecha`, `total`, `estado`, `cliente_id`, `usuario_id`, `metodo_pago`, `estado_pago`, `referencia_pago`, `detalle_pago`, `fecha_pago`, `entrega`, `direccion_entrega`, `ciudad_entrega`, `telefono_contacto`) VALUES
(1, '2026-12-07 10:49:17.285294', 21900000, 'Cancelado', 3, 4, 'Efectivo', 'Anulado', '', '', NULL, 'Domicilio', 'Calle 10 # 43D-20, Medellín', '', '3001234567'),
(2, '2026-12-07 12:07:41.994494', 36900000, 'Confirmado', 3, 4, 'Efectivo', 'Pagado', 'EFE-000002', '', '2026-12-09 00:02:30.783124', 'Domicilio', 'Calle 10 # 43D-20, Medellín', '', '3001234567'),
(3, '2026-12-08 23:09:14.601323', 640000, 'Cancelado', 4, 5, 'Tarjeta', 'Reembolsado', 'APR-D065A3A3', 'Crédito Visa **** 4242', '2026-12-08 23:09:14.601006', 'Domicilio', 'Calle 10 # 5-20 Bogota', '', '3105551234'),
(4, '2026-12-08 23:09:20.189597', 1450000, 'Cancelado', 4, 5, 'Efectivo', 'Anulado', '', 'Contra entrega o en tienda', NULL, 'Domicilio', 'Calle 10 # 5-20 Bogota', '', '3105551234'),
(5, '2026-12-08 23:09:20.297732', 890000, 'Confirmado', 4, 5, 'Transferencia', 'Pagado', 'APR-BB61C51B', 'PSE - Bancolombia', '2026-12-08 23:09:20.297483', 'Domicilio', 'Calle 10 # 5-20 Bogota', '', '3105551234'),
(6, '2026-12-08 23:09:20.395847', 120000, 'Confirmado', 4, 5, 'Tarjeta', 'Pagado', 'APR-A1360DA8', 'Débito Mastercard **** 1111', '2026-12-08 23:09:20.395659', 'Domicilio', 'Calle 10 # 5-20 Bogota', '', '3105551234'),
(7, '2026-12-08 23:23:54.944002', 320000, 'Cancelado', 3, 4, 'Efectivo', 'Reembolsado', 'EFE-000007', 'Contra entrega o en tienda', '2026-12-08 23:24:27.018459', 'Domicilio', 'Calle 10 # 43D-20, Medellín', '', '3001234567'),
(8, '2026-12-08 23:24:05.421707', 320000, 'Entregado', 4, 5, 'Efectivo', 'Pagado', 'EFE-000008', 'Contra entrega o en tienda', '2026-12-08 23:24:27.664292', 'Domicilio', 'Calle 10 # 5-20 Bogota', '', '3105551234'),
(9, '2026-12-08 23:27:41.181392', 890000, 'Confirmado', 4, 5, 'Tarjeta', 'Pagado', 'APR-F46471EF', 'Crédito Visa **** 4242', '2026-12-08 23:27:41.181129', 'Domicilio', 'Calle 10 # 5-20 Bogota', '', '3105551234'),
(10, '2026-12-09 00:02:02.214403', 21900000, 'Confirmado', 3, 4, 'Tarjeta', 'Pagado', 'APR-A0DE01EC', 'Crédito Tarjeta **** 2131', '2026-12-09 00:02:02.214035', 'Domicilio', 'Calle 10 # 43D-20, Medellín', 'medellin', '3001234567');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `producto`
--

CREATE TABLE `producto` (
  `id` bigint(20) NOT NULL,
  `nombre` varchar(60) NOT NULL,
  `categoria` varchar(30) NOT NULL,
  `precio` bigint(20) NOT NULL,
  `foto` varchar(100) NOT NULL,
  `cantidad` bigint(20) NOT NULL,
  `descripcion` varchar(250) NOT NULL,
  `fecha` varchar(10) NOT NULL,
  `modelo3d` varchar(80) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `producto`
--

INSERT INTO `producto` (`id`, `nombre`, `categoria`, `precio`, `foto`, `cantidad`, `descripcion`, `fecha`, `modelo3d`) VALUES
(1, 'Kawasaki Ninja ZX-10R 2008', 'Motos', 32900000, 'moto_2008_kawasaki_ninja_zx-10r-em.png', 3, 'Superdeportiva de 998 cc con ram air y chasis de aluminio. Un clásico de la generación 2008.', '2026-12-06', '2008_kawasaki_ninja_zx-10r-em'),
(2, 'Yamaha XJ6 F 2011', 'Motos', 21900000, 'moto_2011_yamaha_xj6f.png', 4, 'Deportiva de media cilindrada con semicarenado, cómoda y confiable para el día a día.', '2026-12-06', '2011_yamaha_xj6f'),
(3, 'Suzuki GSX-R 600 2017', 'Motos', 36900000, 'moto_2017_suzuki_gsx-r_600.png', 2, 'La 600 de pista de Suzuki: ligera, precisa y muy emocionante en curva.', '2026-12-06', '2017_suzuki_gsx-r_600'),
(4, 'Kawasaki Ninja H2R 2021', 'Motos', 289000000, 'moto_2021_kawasaki_ninja_h2r.png', 1, 'Hiperdeportiva sobrealimentada de 310 hp, de uso exclusivo en pista. Pieza de colección.', '2026-12-06', '2021_kawasaki_ninja_h2r'),
(5, 'Honda CRF1100L Africa Twin 2023', 'Motos', 73900000, 'moto_2023_honda_crf1100l_africa_twin.png', 4, 'Aventura de 1.084 cc lista para asfalto y destapado, con control de tracción y modos de conducción.', '2026-12-06', '2023_honda_crf1100l_africa_twin'),
(6, 'Ducati Streetfighter V4 S 2024', 'Motos', 148000000, 'moto_2024_ducati_streetfighter_v4_s.png', 2, 'Naked V4 de 208 hp con aerodinámica de MotoGP, suspensión Öhlins semiactiva y electrónica de punta.', '2026-12-06', '2024_ducati_streetfighter_v4_s'),
(7, 'Yamaha MT-09 SP 2025', 'Motos', 58900000, 'moto_2025_yamaha_mt-09_sp_v4.png', 4, 'Naked tricilíndrica de 890 cc con suspensión Öhlins y carácter muy ágil.', '2026-12-06', '2025_yamaha_mt-09_sp_v4'),
(8, 'Aprilia RSV4 Versión 1100', 'Motos', 135000000, 'moto_aprilia_rsv4.png', 2, 'Superbike V4 de 1.077 cc con paquete electrónico APRC, heredera directa de las carreras.', '2026-12-06', 'aprilia_rsv4'),
(9, 'BMW S 1000 RR 2019+', 'Motos', 112000000, 'moto_bmw_s1000_rr.png', 3, 'Superdeportiva de 207 hp con ShiftCam, ABS Pro y control dinámico de tracción.', '2026-12-06', 'bmw_s1000_rr'),
(10, 'Honda CBR650R 2019+', 'Motos', 39900000, 'moto_honda_cbr650r.png', 6, 'Deportiva de 4 cilindros y 649 cc, equilibrada, ágil y muy fácil de manejar.', '2026-12-06', 'honda_cbr650r'),
(11, 'Honda NR750 1994', 'Motos', 520000000, 'moto_honda_nr750_1994.png', 1, 'Edición limitada con pistones ovalados y 32 válvulas. Una joya de ingeniería de 1994.', '2026-12-06', 'honda_nr750_1994'),
(12, 'MV Agusta Brutale 1000 Serie Oro 2019', 'Motos', 175000000, 'moto_mv_agusta_brutale_1000_serie_oro_2019.png', 2, 'Naked italiana de 208 hp, edición Serie Oro con suspensiones Öhlins y frenos Brembo Stylema.', '2026-12-06', 'mv_agusta_brutale_1000_serie_oro_2019'),
(13, 'Yamaha YZF-R1 Race 2015-2019', 'Motos', 96000000, 'moto_yamaha_yzf-r1_race.png', 3, 'Superdeportiva crossplane de 200 hp con IMU de 6 ejes. Pura herencia de MotoGP.', '2026-12-06', 'yamaha_yzf-r1_race'),
(14, 'Casco integral Racing', 'Cascos', 890000, 'demo_casco_integral.svg', 13, 'Casco integral con visor antivaho, ventilación y certificación DOT.', '2026-12-06', ''),
(15, 'Chaqueta Racing Pro', 'Indumentaria', 780000, 'demo_chaqueta.svg', 10, 'Chaqueta en cuero con protecciones en codos, hombros y espalda.', '2026-12-06', ''),
(16, 'Guantes de pista', 'Indumentaria', 320000, 'demo_guantes.svg', 3, 'Guantes con protección en nudillos y palma reforzada.', '2026-12-06', ''),
(17, 'Escape deportivo Slip-On', 'Repuestos', 1450000, 'demo_escape.svg', 5, 'Escape en acero inoxidable con acabado en carbono, más potencia y mejor sonido.', '2026-12-06', ''),
(18, 'Alpinestars Supertech S-M10', 'Cascos', 1450000, 'casco_alpinestars_s-m10.webp', 5, 'Casco de motocross de competencia con carcasa de fibra de carbono, sistema MIPS y visera aerodinámica.', '2026-12-06', ''),
(19, 'AGV K1 S', 'Cascos', 1350000, 'casco_agv_k1_s.webp', 5, 'Casco integral deportivo AGV con gráfica Starline, visor amplio y ventilación frontal para uso diario y pista.', '2026-12-06', ''),
(20, 'Alpinestars Supertech R10 Carbono', 'Cascos', 2100000, 'casco_alpinestars_r10_negro.webp', 3, 'Casco integral de competencia en fibra de carbono con visor espejado, ventilación y spoiler trasero.', '2026-12-06', ''),
(21, 'Chaqueta Alpinestars Cuero Negra', 'Indumentaria', 1290000, 'chaqueta_alpinestars_cuero_negra.webp', 6, 'Chaqueta de cuero negra con protecciones en hombros y codos, ajuste deportivo y cierres de seguridad.', '2026-12-06', ''),
(22, 'Chaqueta Alpinestars GP Force', 'Indumentaria', 1590000, 'chaqueta_alpinestars_gp_force.webp', 4, 'Chaqueta de cuero de pista con paneles elásticos, protecciones certificadas y gráficas Alpinestars.', '2026-12-06', ''),
(23, 'Traje de pista Alpinestars Blanco/Rojo', 'Indumentaria', 4200000, 'traje_alpinestars_blanco_rojo.webp', 2, 'Traje de cuero de una pieza para pista, con protecciones, deslizadores y paneles elásticos.', '2026-12-06', ''),
(24, 'Traje de pista Alpinestars Rojo', 'Indumentaria', 4800000, 'traje_alpinestars_rojo.webp', 2, 'Traje de cuero de una pieza en rojo, corte aerodinámico y protecciones integradas.', '2026-12-06', ''),
(25, 'Botas Fox Instinct Blancas', 'Indumentaria', 1190000, 'botas_fox_instinct_blancas.webp', 4, 'Botas de motocross con hebillas de ajuste rápido, protección en tobillo y suela de alto agarre.', '2026-12-06', ''),
(26, 'Botas Alpinestars SMX Blanco/Negro', 'Indumentaria', 890000, 'botas_alpinestars_smx_blanco_negro.webp', 5, 'Botas de ruta deportivas con protección en tobillo, puntera reforzada y cierre de seguridad.', '2026-12-06', ''),
(27, 'Botas Alpinestars SMX Negras', 'Indumentaria', 860000, 'botas_alpinestars_smx_negras.webp', 5, 'Botas de ruta en negro con refuerzos en tobillo y talón, cómodas para el día a día.', '2026-12-06', ''),
(28, 'Botas Alpinestars SMX Amarillo', 'Indumentaria', 920000, 'botas_alpinestars_smx_amarillo.webp', 3, 'Botas deportivas negras con detalles amarillo neón, ventilación y protección en tobillo.', '2026-12-06', '');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `servicio`
--

CREATE TABLE `servicio` (
  `id` bigint(20) NOT NULL,
  `nombre` varchar(80) NOT NULL,
  `descripcion` varchar(300) NOT NULL,
  `precio` bigint(20) NOT NULL,
  `foto` varchar(100) NOT NULL,
  `fecha` varchar(10) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `servicio`
--

INSERT INTO `servicio` (`id`, `nombre`, `descripcion`, `precio`, `foto`, `fecha`) VALUES
(1, 'Mantenimiento y puesta a punto', 'Cambio de aceite, filtros, frenos, cadena y sincronización con herramienta especializada.', 120000, 'mantenimiento.jpg', '2026-12-06'),
(2, 'Pruebas de manejo', 'Agenda una prueba y siente en carretera el desempeño de nuestros modelos deportivos.', 0, 'pruebas_manejo.jpg', '2026-12-06'),
(3, 'Personalización y accesorios', 'Escapes, manubrios, asientos y protecciones instaladas por técnicos certificados.', 250000, 'personalizacion.webp', '2026-12-06');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `venta`
--

CREATE TABLE `venta` (
  `id` bigint(20) NOT NULL,
  `cantidad` bigint(20) NOT NULL,
  `total` bigint(20) NOT NULL,
  `fecha` varchar(10) NOT NULL,
  `estado` varchar(10) NOT NULL,
  `cliente_id` bigint(20) NOT NULL,
  `producto_id` bigint(20) DEFAULT NULL,
  `usuario_id` int(11) DEFAULT NULL,
  `concepto` varchar(100) NOT NULL,
  `pedido_id` bigint(20) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `venta`
--

INSERT INTO `venta` (`id`, `cantidad`, `total`, `fecha`, `estado`, `cliente_id`, `producto_id`, `usuario_id`, `concepto`, `pedido_id`) VALUES
(2, 1, 36900000, '2026-12-07', 'Pagada', 3, 3, 4, 'Suzuki GSX-R 600 2017', 2),
(3, 1, 890000, '2026-12-08', 'Pagada', 4, 14, 5, 'Casco integral Racing', 5),
(4, 1, 120000, '2026-12-08', 'Pagada', 4, NULL, 5, 'Mantenimiento y puesta a punto', 6),
(5, 1, 320000, '2026-12-08', 'Pagada', 4, 16, 5, 'Guantes de pista', 8),
(6, 1, 890000, '2026-12-08', 'Pagada', 4, 14, 5, 'Casco integral Racing', 9),
(7, 1, 21900000, '2026-12-09', 'Pagada', 3, 2, 4, 'Yamaha XJ6 F 2011', 10);

--
-- Índices para tablas volcadas
--

--
-- Indices de la tabla `auth_group`
--
ALTER TABLE `auth_group`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `name` (`name`);

--
-- Indices de la tabla `auth_group_permissions`
--
ALTER TABLE `auth_group_permissions`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` (`group_id`,`permission_id`),
  ADD KEY `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` (`permission_id`);

--
-- Indices de la tabla `auth_permission`
--
ALTER TABLE `auth_permission`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`);

--
-- Indices de la tabla `auth_user`
--
ALTER TABLE `auth_user`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `username` (`username`);

--
-- Indices de la tabla `auth_user_groups`
--
ALTER TABLE `auth_user_groups`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `auth_user_groups_user_id_group_id_94350c0c_uniq` (`user_id`,`group_id`),
  ADD KEY `auth_user_groups_group_id_97559544_fk_auth_group_id` (`group_id`);

--
-- Indices de la tabla `auth_user_user_permissions`
--
ALTER TABLE `auth_user_user_permissions`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `auth_user_user_permissions_user_id_permission_id_14a6b632_uniq` (`user_id`,`permission_id`),
  ADD KEY `auth_user_user_permi_permission_id_1fbb5f2c_fk_auth_perm` (`permission_id`);

--
-- Indices de la tabla `categoria`
--
ALTER TABLE `categoria`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `nombre` (`nombre`);

--
-- Indices de la tabla `cliente`
--
ALTER TABLE `cliente`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `documento` (`documento`),
  ADD UNIQUE KEY `usuario_id` (`usuario_id`);

--
-- Indices de la tabla `detalle_pedido`
--
ALTER TABLE `detalle_pedido`
  ADD PRIMARY KEY (`id`),
  ADD KEY `detalle_pedido_pedido_id_75d4855e_fk_pedido_id` (`pedido_id`),
  ADD KEY `detalle_pedido_producto_id_bc3adbcb_fk_producto_id` (`producto_id`),
  ADD KEY `detalle_pedido_servicio_id_bccae346_fk_servicio_id` (`servicio_id`);

--
-- Indices de la tabla `django_content_type`
--
ALTER TABLE `django_content_type`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`);

--
-- Indices de la tabla `django_migrations`
--
ALTER TABLE `django_migrations`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `django_session`
--
ALTER TABLE `django_session`
  ADD PRIMARY KEY (`session_key`),
  ADD KEY `django_session_expire_date_a5c62663` (`expire_date`);

--
-- Indices de la tabla `mensaje_contacto`
--
ALTER TABLE `mensaje_contacto`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `pedido`
--
ALTER TABLE `pedido`
  ADD PRIMARY KEY (`id`),
  ADD KEY `pedido_cliente_id_e6353bb4_fk_cliente_id` (`cliente_id`),
  ADD KEY `pedido_usuario_id_64a44bd6_fk_auth_user_id` (`usuario_id`);

--
-- Indices de la tabla `producto`
--
ALTER TABLE `producto`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `servicio`
--
ALTER TABLE `servicio`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `venta`
--
ALTER TABLE `venta`
  ADD PRIMARY KEY (`id`),
  ADD KEY `venta_cliente_id_23062742_fk_cliente_id` (`cliente_id`),
  ADD KEY `venta_usuario_id_32b9f91d_fk_auth_user_id` (`usuario_id`),
  ADD KEY `venta_producto_id_09ddca56_fk_producto_id` (`producto_id`),
  ADD KEY `venta_pedido_id_7bcbb5b1_fk_pedido_id` (`pedido_id`);

--
-- AUTO_INCREMENT de las tablas volcadas
--

--
-- AUTO_INCREMENT de la tabla `auth_group`
--
ALTER TABLE `auth_group`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT de la tabla `auth_group_permissions`
--
ALTER TABLE `auth_group_permissions`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `auth_permission`
--
ALTER TABLE `auth_permission`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=53;

--
-- AUTO_INCREMENT de la tabla `auth_user`
--
ALTER TABLE `auth_user`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

--
-- AUTO_INCREMENT de la tabla `auth_user_groups`
--
ALTER TABLE `auth_user_groups`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

--
-- AUTO_INCREMENT de la tabla `auth_user_user_permissions`
--
ALTER TABLE `auth_user_user_permissions`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `categoria`
--
ALTER TABLE `categoria`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT de la tabla `cliente`
--
ALTER TABLE `cliente`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT de la tabla `detalle_pedido`
--
ALTER TABLE `detalle_pedido`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=11;

--
-- AUTO_INCREMENT de la tabla `django_content_type`
--
ALTER TABLE `django_content_type`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=14;

--
-- AUTO_INCREMENT de la tabla `django_migrations`
--
ALTER TABLE `django_migrations`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=24;

--
-- AUTO_INCREMENT de la tabla `mensaje_contacto`
--
ALTER TABLE `mensaje_contacto`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT de la tabla `pedido`
--
ALTER TABLE `pedido`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=11;

--
-- AUTO_INCREMENT de la tabla `producto`
--
ALTER TABLE `producto`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=31;

--
-- AUTO_INCREMENT de la tabla `servicio`
--
ALTER TABLE `servicio`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT de la tabla `venta`
--
ALTER TABLE `venta`
  MODIFY `id` bigint(20) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=8;

--
-- Restricciones para tablas volcadas
--

--
-- Filtros para la tabla `auth_group_permissions`
--
ALTER TABLE `auth_group_permissions`
  ADD CONSTRAINT `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  ADD CONSTRAINT `auth_group_permissions_group_id_b120cbf9_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`);

--
-- Filtros para la tabla `auth_permission`
--
ALTER TABLE `auth_permission`
  ADD CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`);

--
-- Filtros para la tabla `auth_user_groups`
--
ALTER TABLE `auth_user_groups`
  ADD CONSTRAINT `auth_user_groups_group_id_97559544_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`),
  ADD CONSTRAINT `auth_user_groups_user_id_6a12ed8b_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`);

--
-- Filtros para la tabla `auth_user_user_permissions`
--
ALTER TABLE `auth_user_user_permissions`
  ADD CONSTRAINT `auth_user_user_permi_permission_id_1fbb5f2c_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  ADD CONSTRAINT `auth_user_user_permissions_user_id_a95ead1b_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`);

--
-- Filtros para la tabla `cliente`
--
ALTER TABLE `cliente`
  ADD CONSTRAINT `cliente_usuario_id_ff892797_fk_auth_user_id` FOREIGN KEY (`usuario_id`) REFERENCES `auth_user` (`id`);

--
-- Filtros para la tabla `detalle_pedido`
--
ALTER TABLE `detalle_pedido`
  ADD CONSTRAINT `detalle_pedido_pedido_id_75d4855e_fk_pedido_id` FOREIGN KEY (`pedido_id`) REFERENCES `pedido` (`id`),
  ADD CONSTRAINT `detalle_pedido_producto_id_bc3adbcb_fk_producto_id` FOREIGN KEY (`producto_id`) REFERENCES `producto` (`id`),
  ADD CONSTRAINT `detalle_pedido_servicio_id_bccae346_fk_servicio_id` FOREIGN KEY (`servicio_id`) REFERENCES `servicio` (`id`);

--
-- Filtros para la tabla `pedido`
--
ALTER TABLE `pedido`
  ADD CONSTRAINT `pedido_cliente_id_e6353bb4_fk_cliente_id` FOREIGN KEY (`cliente_id`) REFERENCES `cliente` (`id`),
  ADD CONSTRAINT `pedido_usuario_id_64a44bd6_fk_auth_user_id` FOREIGN KEY (`usuario_id`) REFERENCES `auth_user` (`id`);

--
-- Filtros para la tabla `venta`
--
ALTER TABLE `venta`
  ADD CONSTRAINT `venta_cliente_id_23062742_fk_cliente_id` FOREIGN KEY (`cliente_id`) REFERENCES `cliente` (`id`),
  ADD CONSTRAINT `venta_pedido_id_7bcbb5b1_fk_pedido_id` FOREIGN KEY (`pedido_id`) REFERENCES `pedido` (`id`),
  ADD CONSTRAINT `venta_producto_id_09ddca56_fk_producto_id` FOREIGN KEY (`producto_id`) REFERENCES `producto` (`id`),
  ADD CONSTRAINT `venta_usuario_id_32b9f91d_fk_auth_user_id` FOREIGN KEY (`usuario_id`) REFERENCES `auth_user` (`id`);
COMMIT;
SET FOREIGN_KEY_CHECKS=1;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;