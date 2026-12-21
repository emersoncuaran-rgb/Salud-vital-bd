CREATE TABLE ASEGURADORA (
    id_aseguradora INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL UNIQUE,
    nit VARCHAR(20) NOT NULL UNIQUE,
    estado VARCHAR(20) NOT NULL
);

CREATE TABLE CONVENIO (
    id_convenio INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    empresa VARCHAR(100) NOT NULL,
    pct_descuento NUMERIC(5,2) NOT NULL CHECK (pct_descuento BETWEEN 0 AND 100),    
    estado VARCHAR(20) NOT NULL
);

CREATE TABLE PACIENTE (
    id_paciente INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    documento VARCHAR(20) NOT NULL UNIQUE,
    nombres VARCHAR(60) NOT NULL,
    apellidos VARCHAR(60) NOT NULL,
    fecha_nac DATE NOT NULL,
    calle VARCHAR(100) NOT NULL,
    ciudad VARCHAR(60) NOT NULL,
    codeudor_id INTEGER,

    FOREIGN KEY (codeudor_id)
        REFERENCES PACIENTE(id_paciente)
);

CREATE TABLE TELEFONO_PACIENTE (
    id_paciente INTEGER NOT NULL,
    telefono VARCHAR(20) NOT NULL,

    PRIMARY KEY (id_paciente, telefono),

    FOREIGN KEY (id_paciente)
        REFERENCES PACIENTE(id_paciente)
);


CREATE TABLE AFILIADO (
    id_paciente INTEGER PRIMARY KEY,
    num_afiliacion VARCHAR(30) NOT NULL UNIQUE,
    tipo_regimen VARCHAR(50) NOT NULL,
    id_aseguradora INTEGER NOT NULL,

    FOREIGN KEY (id_paciente)
        REFERENCES PACIENTE(id_paciente),

    FOREIGN KEY (id_aseguradora)
        REFERENCES ASEGURADORA(id_aseguradora)
);


CREATE TABLE PARTICULAR (
    id_paciente INTEGER PRIMARY KEY,
    observaciones TEXT,

    FOREIGN KEY (id_paciente)
        REFERENCES PACIENTE(id_paciente)
);


CREATE TABLE CONVENIO_EMPRESARIAL (
    id_paciente INTEGER PRIMARY KEY,
    id_convenio INTEGER NOT NULL,
    codigo_empleado VARCHAR(30) NOT NULL,

    FOREIGN KEY (id_paciente)
        REFERENCES PACIENTE(id_paciente),

    FOREIGN KEY (id_convenio)
        REFERENCES CONVENIO(id_convenio)
);


CREATE TABLE TIPO_CONSULTA (
    id_tipo_consulta INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre VARCHAR(60) NOT NULL UNIQUE,
    costo_base NUMERIC(12,2) NOT NULL CHECK (costo_base >= 0)
);



CREATE TABLE ESPECIALIDAD (
    id_especialidad INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL UNIQUE,
    estado VARCHAR(20) NOT NULL
);


CREATE TABLE MEDICO (
    id_medico INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    documento VARCHAR(20) NOT NULL UNIQUE,
    reg_profesional VARCHAR(50) NOT NULL UNIQUE,
    nombres VARCHAR(60) NOT NULL,
    apellidos VARCHAR(60) NOT NULL,
    estado VARCHAR(20) NOT NULL,
    supervisor_id INTEGER,

    FOREIGN KEY (supervisor_id)
        REFERENCES MEDICO(id_medico)
);


CREATE TABLE TELEFONO_MEDICO (
    id_medico INTEGER NOT NULL,
    telefono VARCHAR(20) NOT NULL,

    PRIMARY KEY (id_medico, telefono),

    FOREIGN KEY (id_medico)
        REFERENCES MEDICO(id_medico)
);


CREATE TABLE MEDICO_ESPECIALIDAD (
    id_medico INTEGER NOT NULL,
    id_especialidad INTEGER NOT NULL,

    PRIMARY KEY (id_medico, id_especialidad),

    FOREIGN KEY (id_medico)
        REFERENCES MEDICO(id_medico),

    FOREIGN KEY (id_especialidad)
        REFERENCES ESPECIALIDAD(id_especialidad)
);


CREATE TABLE HORARIO_MEDICO (
    id_medico INTEGER NOT NULL,
    dia VARCHAR(20) NOT NULL,
    hora_inicio TIME NOT NULL,
    hora_fin TIME NOT NULL,

    PRIMARY KEY (id_medico, dia, hora_inicio),

    FOREIGN KEY (id_medico)
        REFERENCES MEDICO(id_medico),

    CHECK (hora_fin > hora_inicio)
);


CREATE TABLE CITA_MEDICA (
    id_cita INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    fecha_hora_prog TIMESTAMP NOT NULL,
    hora_llegada TIME,
    estado VARCHAR(30) NOT NULL,
    sin_cita_previa BOOLEAN NOT NULL,
    motivo_cancelacion VARCHAR(255),

    id_paciente INTEGER NOT NULL,
    id_medico INTEGER NOT NULL,
    id_tipo_consulta INTEGER NOT NULL,

    FOREIGN KEY (id_paciente)
        REFERENCES PACIENTE(id_paciente),

    FOREIGN KEY (id_medico)
        REFERENCES MEDICO(id_medico),

    FOREIGN KEY (id_tipo_consulta)
        REFERENCES TIPO_CONSULTA(id_tipo_consulta)
);


CREATE TABLE FACTURA (
    id_factura INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    fecha_emision DATE NOT NULL,
    subtotal_consulta NUMERIC(12,2) NOT NULL CHECK (subtotal_consulta >= 0),
    descuento NUMERIC(12,2) NOT NULL CHECK (descuento >= 0),
    estado_pago VARCHAR(30) NOT NULL,
    id_cita INTEGER NOT NULL UNIQUE,

    FOREIGN KEY (id_cita)
        REFERENCES CITA_MEDICA(id_cita)
);


CREATE TABLE SERVICIO_ADICIONAL (
    id_servicio INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL UNIQUE,
    costo_unitario NUMERIC(12,2) NOT NULL CHECK (costo_unitario >= 0),
    estado VARCHAR(20) NOT NULL
);


CREATE TABLE DETALLE_SERVICIO (
    id_factura INTEGER NOT NULL,
    num_item INTEGER NOT NULL,
    fecha_hora TIMESTAMP NOT NULL,
    cantidad INTEGER NOT NULL CHECK (cantidad > 0),
    precio_cobrado NUMERIC(12,2) NOT NULL CHECK (precio_cobrado >= 0),
    id_servicio INTEGER NOT NULL,

    PRIMARY KEY (id_factura, num_item),

    FOREIGN KEY (id_factura)
        REFERENCES FACTURA(id_factura),

    FOREIGN KEY (id_servicio)
        REFERENCES SERVICIO_ADICIONAL(id_servicio)
);


CREATE TABLE PAGO (
    id_pago INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    fecha_pago DATE NOT NULL,
    monto_pagado NUMERIC(12,2) NOT NULL CHECK (monto_pagado > 0),
    metodo_pago VARCHAR(40) NOT NULL,
    id_factura INTEGER NOT NULL,

    FOREIGN KEY (id_factura)
        REFERENCES FACTURA(id_factura)
);