-- =====================================================================
-- Centro Médico "Salud Vital" - DDL (PostgreSQL 15+)
-- Ejecutar completo desde cero: borra y recrea todo el esquema.
-- =====================================================================

-- Para guardar contraseñas con hash (login). Requiere permisos de superusuario.
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- ---------------------------------------------------------------------
-- Limpieza (orden inverso a las dependencias)
-- ---------------------------------------------------------------------
DROP TABLE IF EXISTS PAGO CASCADE;
DROP TABLE IF EXISTS DETALLE_SERVICIO CASCADE;
DROP TABLE IF EXISTS SERVICIO_ADICIONAL CASCADE;
DROP TABLE IF EXISTS FACTURA CASCADE;
DROP TABLE IF EXISTS CITA_MEDICA CASCADE;
DROP TABLE IF EXISTS HORARIO_MEDICO CASCADE;
DROP TABLE IF EXISTS MEDICO_ESPECIALIDAD CASCADE;
DROP TABLE IF EXISTS TELEFONO_MEDICO CASCADE;
DROP TABLE IF EXISTS MEDICO CASCADE;
DROP TABLE IF EXISTS ESPECIALIDAD CASCADE;
DROP TABLE IF EXISTS TIPO_CONSULTA CASCADE;
DROP TABLE IF EXISTS CONVENIO_EMPRESARIAL CASCADE;
DROP TABLE IF EXISTS PARTICULAR CASCADE;
DROP TABLE IF EXISTS AFILIADO CASCADE;
DROP TABLE IF EXISTS TELEFONO_PACIENTE CASCADE;
DROP TABLE IF EXISTS PACIENTE CASCADE;
DROP TABLE IF EXISTS CONVENIO CASCADE;
DROP TABLE IF EXISTS ASEGURADORA CASCADE;
DROP TABLE IF EXISTS USUARIO CASCADE;

-- ---------------------------------------------------------------------
-- Catálogos
-- ---------------------------------------------------------------------
CREATE TABLE ASEGURADORA (
    id_aseguradora INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL UNIQUE,
    nit VARCHAR(20) NOT NULL UNIQUE,
    estado VARCHAR(20) NOT NULL DEFAULT 'Activo'
        CHECK (estado IN ('Activo', 'Inactivo'))
);

CREATE TABLE CONVENIO (
    id_convenio INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    empresa VARCHAR(100) NOT NULL UNIQUE,
    pct_descuento NUMERIC(5,2) NOT NULL
        CHECK (pct_descuento BETWEEN 0 AND 100),
    estado VARCHAR(20) NOT NULL DEFAULT 'Activo'
        CHECK (estado IN ('Activo', 'Inactivo'))
);

CREATE TABLE TIPO_CONSULTA (
    id_tipo_consulta INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre VARCHAR(60) NOT NULL UNIQUE,
    costo_base NUMERIC(12,2) NOT NULL CHECK (costo_base > 0),
    estado VARCHAR(20) NOT NULL DEFAULT 'Activo'
        CHECK (estado IN ('Activo', 'Inactivo'))
);

CREATE TABLE ESPECIALIDAD (
    id_especialidad INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL UNIQUE,
    estado VARCHAR(20) NOT NULL DEFAULT 'Activo'
        CHECK (estado IN ('Activo', 'Inactivo'))
);

CREATE TABLE SERVICIO_ADICIONAL (
    id_servicio INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL UNIQUE,
    descripcion VARCHAR(255) NOT NULL,
    costo_unitario NUMERIC(12,2) NOT NULL CHECK (costo_unitario > 0),
    estado VARCHAR(20) NOT NULL DEFAULT 'Activo'
        CHECK (estado IN ('Activo', 'Inactivo'))
);

-- ---------------------------------------------------------------------
-- Pacientes (con jerarquía ISA)
-- ---------------------------------------------------------------------
CREATE TABLE PACIENTE (
    id_paciente INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    documento VARCHAR(20) NOT NULL UNIQUE,
    nombres VARCHAR(60) NOT NULL,
    apellidos VARCHAR(60) NOT NULL,
    fecha_nac DATE NOT NULL CHECK (fecha_nac <= CURRENT_DATE),
    calle VARCHAR(100) NOT NULL,
    ciudad VARCHAR(60) NOT NULL,
    codeudor_id INTEGER,

    FOREIGN KEY (codeudor_id) REFERENCES PACIENTE(id_paciente),
    -- Un paciente no puede ser su propio codeudor
    CHECK (codeudor_id IS NULL OR codeudor_id <> id_paciente)
);

CREATE TABLE TELEFONO_PACIENTE (
    id_paciente INTEGER NOT NULL,
    telefono VARCHAR(20) NOT NULL,

    PRIMARY KEY (id_paciente, telefono),
    FOREIGN KEY (id_paciente) REFERENCES PACIENTE(id_paciente)
);

CREATE TABLE AFILIADO (
    id_paciente INTEGER PRIMARY KEY,
    num_afiliacion VARCHAR(30) NOT NULL UNIQUE,
    tipo_regimen VARCHAR(50) NOT NULL
        CHECK (tipo_regimen IN ('Contributivo', 'Subsidiado')),
    id_aseguradora INTEGER NOT NULL,

    FOREIGN KEY (id_paciente) REFERENCES PACIENTE(id_paciente),
    FOREIGN KEY (id_aseguradora) REFERENCES ASEGURADORA(id_aseguradora)
);

CREATE TABLE PARTICULAR (
    id_paciente INTEGER PRIMARY KEY,
    observaciones TEXT,

    FOREIGN KEY (id_paciente) REFERENCES PACIENTE(id_paciente)
);

CREATE TABLE CONVENIO_EMPRESARIAL (
    id_paciente INTEGER PRIMARY KEY,
    id_convenio INTEGER NOT NULL,
    codigo_empleado VARCHAR(30) NOT NULL,

    FOREIGN KEY (id_paciente) REFERENCES PACIENTE(id_paciente),
    FOREIGN KEY (id_convenio) REFERENCES CONVENIO(id_convenio)
);

-- ---------------------------------------------------------------------
-- Médicos
-- ---------------------------------------------------------------------
CREATE TABLE MEDICO (
    id_medico INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    documento VARCHAR(20) NOT NULL UNIQUE,
    reg_profesional VARCHAR(50) NOT NULL UNIQUE,
    nombres VARCHAR(60) NOT NULL,
    apellidos VARCHAR(60) NOT NULL,
    estado VARCHAR(20) NOT NULL DEFAULT 'Activo'
        CHECK (estado IN ('Activo', 'Inactivo')),
    supervisor_id INTEGER,

    FOREIGN KEY (supervisor_id) REFERENCES MEDICO(id_medico),
    -- Un médico no puede supervisarse a sí mismo
    CHECK (supervisor_id IS NULL OR supervisor_id <> id_medico)
);

CREATE TABLE TELEFONO_MEDICO (
    id_medico INTEGER NOT NULL,
    telefono VARCHAR(20) NOT NULL,

    PRIMARY KEY (id_medico, telefono),
    FOREIGN KEY (id_medico) REFERENCES MEDICO(id_medico)
);

CREATE TABLE MEDICO_ESPECIALIDAD (
    id_medico INTEGER NOT NULL,
    id_especialidad INTEGER NOT NULL,

    PRIMARY KEY (id_medico, id_especialidad),
    FOREIGN KEY (id_medico) REFERENCES MEDICO(id_medico),
    FOREIGN KEY (id_especialidad) REFERENCES ESPECIALIDAD(id_especialidad)
);

-- OJO: esta tabla no está en el MER de la primera entrega.
-- Hay que agregarla al diagrama corregido y a la nota de cambios.
CREATE TABLE HORARIO_MEDICO (
    id_medico INTEGER NOT NULL,
    dia VARCHAR(20) NOT NULL
        CHECK (dia IN ('Lunes', 'Martes', 'Miercoles', 'Jueves',
                       'Viernes', 'Sabado', 'Domingo')),
    hora_inicio TIME NOT NULL,
    hora_fin TIME NOT NULL,

    PRIMARY KEY (id_medico, dia, hora_inicio),
    FOREIGN KEY (id_medico) REFERENCES MEDICO(id_medico),
    CHECK (hora_fin > hora_inicio)
);

-- ---------------------------------------------------------------------
-- Citas
-- ---------------------------------------------------------------------
CREATE TABLE CITA_MEDICA (
    id_cita INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    fecha_hora_prog TIMESTAMP NOT NULL,
    duracion_min INTEGER NOT NULL DEFAULT 30 CHECK (duracion_min > 0),
    hora_llegada TIME,
    estado VARCHAR(30) NOT NULL DEFAULT 'Agendada'
        CHECK (estado IN ('Agendada', 'En curso', 'Finalizada', 'Cancelada')),
    sin_cita_previa BOOLEAN NOT NULL DEFAULT FALSE,
    motivo_cancelacion VARCHAR(255),

    id_paciente INTEGER NOT NULL,
    id_medico INTEGER NOT NULL,
    id_tipo_consulta INTEGER NOT NULL,

    FOREIGN KEY (id_paciente) REFERENCES PACIENTE(id_paciente),
    FOREIGN KEY (id_medico) REFERENCES MEDICO(id_medico),
    FOREIGN KEY (id_tipo_consulta) REFERENCES TIPO_CONSULTA(id_tipo_consulta),

    -- Una cancelada debe tener motivo, y solo ella puede tenerlo
    CHECK ((estado = 'Cancelada') = (motivo_cancelacion IS NOT NULL)),
    -- Si está en curso o finalizada, el paciente ya llegó
    CHECK (estado NOT IN ('En curso', 'Finalizada') OR hora_llegada IS NOT NULL)
);

-- Un médico no puede tener dos citas a la misma hora,
-- pero las canceladas liberan el espacio (índice único parcial).
CREATE UNIQUE INDEX uq_cita_medico_fecha_hora
    ON CITA_MEDICA (id_medico, fecha_hora_prog)
    WHERE estado <> 'Cancelada';

CREATE INDEX idx_cita_paciente ON CITA_MEDICA (id_paciente);
CREATE INDEX idx_cita_fecha ON CITA_MEDICA (fecha_hora_prog);
CREATE INDEX idx_cita_tipo ON CITA_MEDICA (id_tipo_consulta);

-- ---------------------------------------------------------------------
-- Facturación
-- ---------------------------------------------------------------------
CREATE TABLE FACTURA (
    id_factura INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    fecha_emision DATE NOT NULL,
    subtotal_consulta NUMERIC(12,2) NOT NULL CHECK (subtotal_consulta >= 0),
    descuento NUMERIC(12,2) NOT NULL DEFAULT 0 CHECK (descuento >= 0),
    estado_pago VARCHAR(30) NOT NULL DEFAULT 'Pendiente de pago'
        CHECK (estado_pago IN ('Pendiente de pago', 'Pagada')),
    id_cita INTEGER NOT NULL UNIQUE,

    FOREIGN KEY (id_cita) REFERENCES CITA_MEDICA(id_cita),
    CHECK (descuento <= subtotal_consulta)
);

CREATE TABLE DETALLE_SERVICIO (
    id_factura INTEGER NOT NULL,
    num_item INTEGER NOT NULL CHECK (num_item > 0),
    fecha_hora TIMESTAMP NOT NULL,
    cantidad INTEGER NOT NULL CHECK (cantidad > 0),
    precio_cobrado NUMERIC(12,2) NOT NULL CHECK (precio_cobrado >= 0), -- precio unitario al momento del cobro
    id_servicio INTEGER NOT NULL,

    PRIMARY KEY (id_factura, num_item),
    FOREIGN KEY (id_factura) REFERENCES FACTURA(id_factura),
    FOREIGN KEY (id_servicio) REFERENCES SERVICIO_ADICIONAL(id_servicio)
);

CREATE INDEX idx_detalle_servicio ON DETALLE_SERVICIO (id_servicio);
CREATE INDEX idx_detalle_fecha ON DETALLE_SERVICIO (fecha_hora);

CREATE TABLE PAGO (
    id_pago INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    fecha_pago DATE NOT NULL,
    monto_pagado NUMERIC(12,2) NOT NULL CHECK (monto_pagado > 0),
    metodo_pago VARCHAR(40) NOT NULL
        CHECK (metodo_pago IN ('Efectivo', 'Tarjeta', 'Transferencia')),
    id_factura INTEGER NOT NULL,

    FOREIGN KEY (id_factura) REFERENCES FACTURA(id_factura)
);

CREATE INDEX idx_pago_factura ON PAGO (id_factura);

-- ---------------------------------------------------------------------
-- Usuarios del sistema (login, HU-23)
-- DECISIÓN PENDIENTE: el MER corregido eliminó USUARIO. HU-23 exige validar
-- credenciales contra la base de datos; si la dejan, documenten esta tabla
-- en la nota de cambios. Si no, borren este bloque y su INSERT.
-- ---------------------------------------------------------------------
CREATE TABLE USUARIO (
    id_usuario INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(100) NOT NULL,
    rol VARCHAR(20) NOT NULL
        CHECK (rol IN ('Recepcionista', 'Administrador', 'Direccion')),
    estado VARCHAR(20) NOT NULL DEFAULT 'Activo'
        CHECK (estado IN ('Activo', 'Inactivo'))
);