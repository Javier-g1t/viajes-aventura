
CREATE DATABASE IF NOT EXISTS Viajes_Aventura_db;

USE Viajes_Aventura_db;

-- TABLAS PRINCIPALES

CREATE TABLE usuarios (
    id_usuario INT AUTO_INCREMENT PRIMARY KEY,
    nombre_usuario VARCHAR(100) NOT NULL UNIQUE,
    contrasena_hash VARCHAR(128) NOT NULL,
    salt VARCHAR(64) NOT NULL,
    intentos_fallidos TINYINT UNSIGNED NOT NULL DEFAULT 0
    CHECK (intentos_fallidos >= 0),
    ultimo_acceso DATETIME NULL,
    bloqueado BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE roles (
    id_rol INT AUTO_INCREMENT PRIMARY KEY,
    nombre_rol VARCHAR(100) NOT NULL UNIQUE,
    descripcion_rol VARCHAR(255)
);

CREATE TABLE permisos (
    id_permiso INT AUTO_INCREMENT PRIMARY KEY,
    nombre_permiso VARCHAR(100) NOT NULL UNIQUE,
    descripcion_permiso VARCHAR(255)
);

CREATE TABLE usuario_rol (
    id_usuario INT NOT NULL,
    id_rol INT NOT NULL,
    PRIMARY KEY (id_usuario, id_rol),
    FOREIGN KEY (id_usuario)
        REFERENCES usuarios(id_usuario),
    FOREIGN KEY (id_rol)
        REFERENCES roles(id_rol)
);

CREATE TABLE rol_permiso (
    id_rol INT NOT NULL,
    id_permiso INT NOT NULL,
    PRIMARY KEY (id_rol, id_permiso),
    FOREIGN KEY (id_rol)
        REFERENCES roles(id_rol),
    FOREIGN KEY (id_permiso)
        REFERENCES permisos(id_permiso)
);

CREATE TABLE paquetes_turisticos (
    id_paquete INT AUTO_INCREMENT PRIMARY KEY,
    nombre_paquete VARCHAR(150) NOT NULL,
    fecha_inicio DATE NOT NULL,
    fecha_fin DATE  NOT NULL,
    disponibilidad BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE reservas (
    id_reserva INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario INT NOT NULL,
    id_paquete INT NOT NULL,
    fecha_reserva DATE NOT NULL,
    estado_reserva ENUM('Activo', 'Confirmada', 'Cancelada', 'Completada') 
        NOT NULL DEFAULT 'Activo',
    cantidad_personas INT NOT NULL
        CHECK (cantidad_personas >0),
    monto_total DECIMAL(12,2) NOT NULL
        CHECK (monto_total >= 0),
    FOREIGN KEY (id_usuario)
        REFERENCES usuarios(id_usuario)
        ON DELETE RESTRICT,
    FOREIGN KEY (id_paquete)
        REFERENCES paquetes_turisticos(id_paquete)
        ON DELETE RESTRICT
);

CREATE TABLE destinos (
    id_destino INT AUTO_INCREMENT PRIMARY KEY,
    nombre_destino VARCHAR(150) NOT NULL,
    costo_destino DECIMAL(12,2) NOT NULL,
    ciudad_destino VARCHAR(100) NOT NULL,
    pais_destino VARCHAR(100) NOT NULL,
    descripcion_destino TEXT,
    estado_destino BOOLEAN NOT NULL DEFAULT TRUE
);


CREATE TABLE paquete_destino (
    id_destino INT NOT NULL,
    id_paquete INT NOT NULL,
    PRIMARY KEY (id_destino, id_paquete),
    FOREIGN KEY (id_destino)
        REFERENCES destinos(id_destino),
    FOREIGN KEY (id_paquete)
        REFERENCES paquetes_turisticos(id_paquete)
);
-- no se añade constraint unique porque un destino puede estar
-- en muchos paquetes con el mismo destino, no es único


-- ==================================================
-- ROLES INICIALES
-- ==================================================

INSERT INTO roles (
    nombre_rol,
    descripcion_rol
)
VALUES
(
    'Cliente',
    'Usuario final que reserva paquetes'
),
(
    'Agente',
    'Gestiona catálogo y reservas'
),
(
    'Administrador',
    'Control total del sistema'
);


USE Viajes_Aventura_db;

-- ==================================================
-- PERMISOS DEL SISTEMA
-- ==================================================

INSERT INTO permisos (
    nombre_permiso,
    descripcion_permiso
)
VALUES
(
    'destino.crear',
    'Registrar destinos'
),
(
    'destino.editar',
    'Modificar costo'
),
(
    'destino.eliminar',
    'Eliminar y desactivar destinos'
),
(
    'destino.listar',
    'Ver destinos disponibles'
),
(
    'paquete.crear',
    'Crear paquetes y asignar/remover destinos'
),
(
    'paquete.editar',
    'Actualiza fecha de termino'
),
(
    'paquete.eliminar',
    'Eliminar paquetes'
),
(
    'paquete.consultar',
    'Ver disponibilidad y costo'
),
(
    'reserva.crear',
    'Reservar un paquete'
),
(
    'reserva.cancelar_propia',
    'Cancelar solo sus propias reservas'
),
(
    'reserva.cancelar_cualquiera',
    'Cancelar la reserva de cualquier cliente'
),
(
    'reserva.modificar_estado',
    'Cambiar estado'
),
(
    'reserva.consultar_propia',
    'Ver su propio historial'
),
(
    'reserva.consultar_todas',
    'Ver historial de todos los clientes'
),
(
    'usuario.gestionar',
    'Bloquear y desbloquear cuentas'
),
(
    'rol.gestionar',
    'Crear roles, asignar/revocar roles y permisos'
);

USE Viajes_Aventura_db;

-- ==================================================
-- PERMISOS POR ROL
-- ==================================================

-- Administrador: todos los permisos
INSERT INTO rol_permiso (id_rol, id_permiso)
SELECT r.id_rol, p.id_permiso
FROM roles r
CROSS JOIN permisos p
WHERE r.nombre_rol = 'Administrador';

-- Agente: catálogo y reservas de todos los clientes
INSERT INTO rol_permiso (id_rol, id_permiso)
SELECT r.id_rol, p.id_permiso
FROM roles r
CROSS JOIN permisos p
WHERE r.nombre_rol = 'Agente'
AND p.nombre_permiso IN (
    'destino.crear', 'destino.editar', 'destino.listar',
    'paquete.crear', 'paquete.editar', 'paquete.consultar',
    'reserva.crear', 'reserva.cancelar_cualquiera',
    'reserva.modificar_estado', 'reserva.consultar_todas'
);

-- Cliente: consultar y gestionar solo sus propias reservas
INSERT INTO rol_permiso (id_rol, id_permiso)
SELECT r.id_rol, p.id_permiso
FROM roles r
CROSS JOIN permisos p
WHERE r.nombre_rol = 'Cliente'
AND p.nombre_permiso IN (
    'destino.listar', 'paquete.consultar', 'reserva.crear',
    'reserva.cancelar_propia', 'reserva.consultar_propia'
);



-- CREAR ADMIN ==========================================
USE Viajes_Aventura_db;
INSERT INTO usuario_rol (id_usuario, id_rol)
SELECT u.id_usuario, r.id_rol
FROM usuarios u, roles r
WHERE u.nombre_usuario = 'admin' AND r.nombre_rol = 'Administrador';



