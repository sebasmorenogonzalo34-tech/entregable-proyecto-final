"""
Procedimientos almacenados del módulo CLIENTES (mismo patrón que el módulo
Proveedor de las presentaciones: connection.cursor() + call p_...).
Los parámetros llevan prefijo p_ para que no choquen con los nombres de las columnas.
"""

PROCEDIMIENTOS = {
    'p_insertarcliente': """
CREATE PROCEDURE p_insertarcliente(
    IN p_nombre VARCHAR(100), IN p_documento VARCHAR(20), IN p_telefono VARCHAR(20),
    IN p_email VARCHAR(50), IN p_direccion VARCHAR(150))
BEGIN
    INSERT INTO cliente (nombre, documento, telefono, email, direccion, estado)
    VALUES (p_nombre, p_documento, p_telefono, p_email, p_direccion, 'Activo');
END""",
    'p_mostrarclientes': """
CREATE PROCEDURE p_mostrarclientes()
BEGIN
    SELECT id, nombre, documento, telefono, email, direccion, estado
    FROM cliente ORDER BY nombre;
END""",
    'p_consucliente': """
CREATE PROCEDURE p_consucliente(IN p_id INT)
BEGIN
    SELECT id, nombre, documento, telefono, email, direccion, estado
    FROM cliente WHERE id = p_id;
END""",
    'p_editarcliente': """
CREATE PROCEDURE p_editarcliente(
    IN p_nombre VARCHAR(100), IN p_documento VARCHAR(20), IN p_telefono VARCHAR(20),
    IN p_email VARCHAR(50), IN p_direccion VARCHAR(150), IN p_id INT)
BEGIN
    UPDATE cliente
    SET nombre = p_nombre, documento = p_documento, telefono = p_telefono,
        email = p_email, direccion = p_direccion
    WHERE id = p_id;
END""",
    'p_eliminarcliente': """
CREATE PROCEDURE p_eliminarcliente(IN p_id INT)
BEGIN
    DELETE FROM cliente WHERE id = p_id;
END""",
}
