-- =====================================================================
-- Centro Médico "Salud Vital" - Datos de prueba
-- Ejecutar DESPUÉS de ddl.sql (que ya deja las tablas vacías).
-- Las fechas coinciden con HORARIO_MEDICO. "Hoy" en el demo: 21-dic-2026.
-- =====================================================================

INSERT INTO ASEGURADORA (nombre, nit, estado) VALUES
('Sura', '800088702', 'Activo'),
('Nueva EPS', '900156264', 'Activo'),
('Sanitas', '800251440', 'Activo'),
('Salud Total', '800130907', 'Activo'),
('Compensar', '860066942', 'Activo'),
('Coomeva', '805000427', 'Inactivo'),
('Famisanar', '830003564', 'Activo'),
('SOS EPS', '805001157', 'Activo'),
('Aliansalud', '830113831', 'Activo'),
('Medimas', '901097473', 'Inactivo');

INSERT INTO CONVENIO (empresa, pct_descuento, estado) VALUES
('Empresa ABC', 10.00, 'Activo'),
('Empresa XYZ', 15.00, 'Activo'),
('Empresa DEF', 20.00, 'Activo'),
('Alcaldia de Tulua', 12.00, 'Activo'),
('Universidad del Valle', 15.00, 'Activo'),
('Empresa de Transporte SAS', 8.00, 'Activo'),
('Comercializadora del Valle', 18.00, 'Activo'),
('Constructora Nacional', 10.00, 'Inactivo'),
('Servicios Integrales SAS', 25.00, 'Activo'),
('Industrias del Pacifico', 5.00, 'Activo');

-- Pacientes: 1-4 afiliados, 5-7 particulares, 8-10 convenio empresarial
INSERT INTO PACIENTE
(documento, nombres, apellidos, fecha_nac, calle, ciudad, codeudor_id) VALUES
('1111111111', 'Juan', 'Perez', '1998-05-12', 'Calle 10 # 15-20', 'Tulua', NULL),
('2222222222', 'Maria', 'Lopez', '2000-08-23', 'Carrera 20 # 10-15', 'Tulua', 1),
('3333333333', 'Carlos', 'Gomez', '1995-02-14', 'Calle 15 # 20-30', 'Buga', NULL),
('4444444444', 'Laura', 'Martinez', '2002-11-30', 'Carrera 12 # 8-25', 'Tulua', 3),
('5555555555', 'Andres', 'Rodriguez', '1999-07-19', 'Calle 8 # 14-10', 'Buga', NULL),
('6666666666', 'Sofia', 'Ramirez', '2001-03-05', 'Carrera 15 # 22-18', 'Tulua', 5),
('7777777777', 'Daniel', 'Torres', '1997-09-17', 'Calle 25 # 12-40', 'Andalucia', 5),
('8888888888', 'Valentina', 'Castro', '2003-01-25', 'Carrera 18 # 9-12', 'Tulua', NULL),
('9999999999', 'Sebastian', 'Moreno', '1996-06-11', 'Calle 30 # 16-22', 'Buga', 8),
('1010101010', 'Camila', 'Herrera', '2000-12-08', 'Carrera 10 # 5-30', 'Tulua', NULL);

INSERT INTO TELEFONO_PACIENTE (id_paciente, telefono) VALUES
(1, '3001111111'), (1, '3101111111'),
(2, '3002222222'), (3, '3003333333'), (4, '3004444444'),
(5, '3005555555'), (6, '3006666666'), (7, '3007777777'),
(8, '3008888888'), (9, '3009999999'), (10, '3010101010');

INSERT INTO AFILIADO (id_paciente, num_afiliacion, tipo_regimen, id_aseguradora) VALUES
(1, 'AFI-001', 'Contributivo', 1),
(2, 'AFI-002', 'Contributivo', 2),
(3, 'AFI-003', 'Subsidiado', 3),
(4, 'AFI-004', 'Contributivo', 4);

INSERT INTO PARTICULAR (id_paciente, observaciones) VALUES
(5, 'Paciente particular frecuente'),
(6, 'Primera consulta'),
(7, 'Paciente con antecedentes de consultas generales');

INSERT INTO CONVENIO_EMPRESARIAL (id_paciente, id_convenio, codigo_empleado) VALUES
(8, 1, 'EMP-001'),   -- Empresa ABC 10%
(9, 5, 'EMP-002'),   -- Univalle 15%
(10, 4, 'EMP-003');  -- Alcaldia 12%

-- Los 4 tipos de consulta del enunciado
INSERT INTO TIPO_CONSULTA (nombre, costo_base, estado) VALUES
('General', 50000, 'Activo'),
('Especializada', 100000, 'Activo'),
('Odontologica', 70000, 'Activo'),
('Urgencias', 120000, 'Activo');

INSERT INTO ESPECIALIDAD (nombre, estado) VALUES
('Medicina General', 'Activo'),
('Pediatria', 'Activo'),
('Cardiologia', 'Activo'),
('Dermatologia', 'Activo'),
('Odontologia', 'Activo'),
('Ginecologia', 'Activo'),
('Neurologia', 'Activo'),
('Oftalmologia', 'Activo'),
('Ortopedia', 'Activo'),
('Psiquiatria', 'Inactivo');

INSERT INTO MEDICO
(documento, reg_profesional, nombres, apellidos, estado, supervisor_id) VALUES
('100000001', 'RM-001', 'Andres', 'Ramirez', 'Activo', NULL),
('100000002', 'RM-002', 'Laura', 'Martinez', 'Activo', 1),
('100000003', 'RM-003', 'Pedro', 'Gonzalez', 'Activo', 1),
('100000004', 'RM-004', 'Diana', 'Castro', 'Activo', 1),
('100000005', 'RM-005', 'Camilo', 'Torres', 'Activo', 2),
('100000006', 'RM-006', 'Natalia', 'Herrera', 'Activo', 2),
('100000007', 'RM-007', 'Felipe', 'Moreno', 'Activo', 3),
('100000008', 'RM-008', 'Paula', 'Rojas', 'Activo', 3),
('100000009', 'RM-009', 'Santiago', 'Vargas', 'Inactivo', 1),
('100000010', 'RM-010', 'Valeria', 'Mendoza', 'Activo', 4);

INSERT INTO TELEFONO_MEDICO (id_medico, telefono) VALUES
(1, '3101110001'), (2, '3101110002'), (3, '3101110003'), (4, '3101110004'),
(5, '3101110005'), (6, '3101110006'), (7, '3101110007'), (8, '3101110008'),
(9, '3101110009'), (10, '3101110010');

INSERT INTO MEDICO_ESPECIALIDAD (id_medico, id_especialidad) VALUES
(1, 1), (2, 2), (3, 3), (4, 4), (5, 5),
(6, 6), (7, 7), (8, 8), (9, 9), (10, 10),
(1, 3), (3, 1), (5, 1), (10, 2);

INSERT INTO HORARIO_MEDICO (id_medico, dia, hora_inicio, hora_fin) VALUES
(1, 'Lunes', '08:00', '12:00'),
(1, 'Miercoles', '14:00', '18:00'),
(2, 'Martes', '08:00', '16:00'),
(2, 'Jueves', '08:00', '12:00'),
(3, 'Lunes', '07:00', '13:00'),
(4, 'Viernes', '09:00', '17:00'),
(5, 'Martes', '14:00', '18:00'),
(6, 'Miercoles', '08:00', '12:00'),
(7, 'Jueves', '07:00', '15:00'),
(8, 'Sabado', '08:00', '12:00'),
(10, 'Lunes', '14:00', '18:00');

-- Tipos: 1 General, 2 Especializada, 3 Odontologica, 4 Urgencias
-- Noviembre y diciembre de 2026. Cada cita cae en un día en que el médico atiende.
INSERT INTO CITA_MEDICA
(fecha_hora_prog, hora_llegada, estado, sin_cita_previa, motivo_cancelacion,
 id_paciente, id_medico, id_tipo_consulta) VALUES
('2026-11-02 08:00', '07:50', 'Finalizada', FALSE, NULL, 1, 1, 1),   -- 1
('2026-11-04 14:00', '13:55', 'Finalizada', FALSE, NULL, 2, 1, 2),   -- 2
('2026-11-10 09:00', '08:55', 'Finalizada', FALSE, NULL, 3, 2, 2),   -- 3
('2026-11-13 10:00', NULL, 'Cancelada', FALSE, 'Paciente no puede asistir', 4, 4, 2), -- 4
('2026-11-17 15:00', '14:50', 'Finalizada', FALSE, NULL, 5, 5, 3),   -- 5
('2026-11-18 09:00', '08:58', 'Finalizada', FALSE, NULL, 6, 6, 2),   -- 6
('2026-11-23 07:30', '07:30', 'Finalizada', TRUE, NULL, 7, 3, 4),    -- 7 urgencias sin cita
('2026-11-26 08:00', NULL, 'Cancelada', FALSE, 'Solicitud del paciente', 8, 7, 2), -- 8
('2026-11-28 09:00', '08:50', 'Finalizada', FALSE, NULL, 9, 8, 2),   -- 9
('2026-11-30 14:00', '13:55', 'Finalizada', FALSE, NULL, 10, 10, 2), -- 10
('2026-12-01 09:00', '08:50', 'Finalizada', FALSE, NULL, 1, 2, 2),   -- 11
('2026-12-03 08:00', '07:55', 'Finalizada', FALSE, NULL, 2, 7, 2),   -- 12
('2026-12-07 08:30', '08:25', 'Finalizada', FALSE, NULL, 3, 1, 1),   -- 13
('2026-12-09 08:00', NULL, 'Cancelada', FALSE, 'Cruce con otra cita', 4, 6, 2), -- 14
('2026-12-11 10:00', '09:55', 'Finalizada', FALSE, NULL, 5, 4, 2),   -- 15
('2026-12-12 08:00', '07:58', 'Finalizada', FALSE, NULL, 6, 8, 2),   -- 16
('2026-12-14 14:30', '14:20', 'Finalizada', FALSE, NULL, 8, 10, 2),  -- 17
('2026-12-15 15:00', '14:50', 'Finalizada', FALSE, NULL, 9, 5, 3),   -- 18
('2026-12-21 08:30', '08:25', 'En curso', FALSE, NULL, 10, 1, 1),    -- 19 hoy
('2026-12-21 09:00', '09:00', 'En curso', TRUE, NULL, 7, 3, 4),      -- 20 hoy, sin cita
('2026-12-22 09:00', NULL, 'Agendada', FALSE, NULL, 2, 2, 2),        -- 21
('2026-12-23 14:00', NULL, 'Agendada', FALSE, NULL, 4, 1, 2),        -- 22
('2026-12-22 15:00', NULL, 'Agendada', FALSE, NULL, 6, 5, 3);        -- 23

INSERT INTO SERVICIO_ADICIONAL (nombre, descripcion, costo_unitario, estado) VALUES
('Radiografia', 'Rayos X de diagnostico', 80000, 'Activo'),
('Examen de sangre', 'Hemograma completo', 35000, 'Activo'),
('Electrocardiograma', 'Registro de la actividad electrica del corazon', 90000, 'Activo'),
('Ecografia', 'Ecografia diagnostica', 120000, 'Activo'),
('Limpieza dental', 'Profilaxis dental', 60000, 'Activo'),
('Prueba de glucosa', 'Medicion de glucosa en sangre', 20000, 'Activo'),
('Examen de orina', 'Uroanalisis', 25000, 'Activo'),
('Tomografia', 'Tomografia axial computarizada', 250000, 'Activo'),
('Curacion', 'Curacion de heridas', 30000, 'Activo'),
('Prueba de embarazo', 'Prueba en sangre', 40000, 'Inactivo');

-- Facturas solo para citas finalizadas.
-- Total = subtotal_consulta - descuento + SUM(cantidad * precio_cobrado)
INSERT INTO FACTURA
(fecha_emision, subtotal_consulta, descuento, estado_pago, id_cita) VALUES
('2026-11-02',  50000,     0, 'Pagada',            1),   -- F1  total 105000
('2026-11-04', 100000,     0, 'Pagada',            2),   -- F2  total 190000
('2026-11-10', 100000,     0, 'Pendiente de pago', 3),   -- F3  total 180000
('2026-11-17',  70000,     0, 'Pagada',            5),   -- F4  total 130000
('2026-11-18', 100000,     0, 'Pendiente de pago', 6),   -- F5  total 160000
('2026-11-23', 120000,     0, 'Pagada',            7),   -- F6  total 150000
('2026-11-28', 100000, 15000, 'Pagada',            9),   -- F7  total 205000
('2026-11-30', 100000, 12000, 'Pagada',           10),   -- F8  total 108000
('2026-12-01', 100000,     0, 'Pagada',           11),   -- F9  total 170000
('2026-12-03', 100000,     0, 'Pendiente de pago', 12),  -- F10 total 180000
('2026-12-07',  50000,     0, 'Pagada',           13),   -- F11 total 75000
('2026-12-11', 100000,     0, 'Pagada',           15),   -- F12 total 190000
('2026-12-12', 100000,     0, 'Pendiente de pago', 16),  -- F13 total 350000
('2026-12-14', 100000, 10000, 'Pagada',           17),   -- F14 total 125000
('2026-12-15',  70000,     0, 'Pagada',           18);   -- F15 total 130000

INSERT INTO DETALLE_SERVICIO
(id_factura, num_item, fecha_hora, cantidad, precio_cobrado, id_servicio) VALUES
(1, 1, '2026-11-02 08:30', 1, 35000, 2),
(1, 2, '2026-11-02 08:40', 1, 20000, 6),
(2, 1, '2026-11-04 14:30', 1, 90000, 3),
(3, 1, '2026-11-10 09:30', 1, 80000, 1),
(4, 1, '2026-11-17 15:30', 1, 60000, 5),
(5, 1, '2026-11-18 09:30', 1, 35000, 2),
(5, 2, '2026-11-18 09:45', 1, 25000, 7),
(6, 1, '2026-11-23 08:00', 1, 30000, 9),
(7, 1, '2026-11-28 09:30', 1, 120000, 4),
(8, 1, '2026-11-30 14:30', 1, 20000, 6),
(9, 1, '2026-12-01 09:30', 2, 35000, 2),
(10, 1, '2026-12-03 08:30', 1, 80000, 1),
(11, 1, '2026-12-07 09:00', 1, 25000, 7),
(12, 1, '2026-12-11 10:30', 1, 90000, 3),
(13, 1, '2026-12-12 08:30', 1, 250000, 8),
(14, 1, '2026-12-14 15:00', 1, 35000, 2),
(15, 1, '2026-12-15 15:30', 1, 60000, 5);

-- Pagos: las facturas "Pagada" suman su total; las pendientes tienen saldo > 0
-- (F3 saldo 100000, F5 saldo 160000 sin abonos, F10 saldo 80000, F13 saldo 200000)
INSERT INTO PAGO (fecha_pago, monto_pagado, metodo_pago, id_factura) VALUES
('2026-11-02', 105000, 'Efectivo', 1),
('2026-11-04', 190000, 'Tarjeta', 2),
('2026-11-10',  80000, 'Efectivo', 3),
('2026-11-17', 130000, 'Transferencia', 4),
('2026-11-23', 150000, 'Efectivo', 6),
('2026-11-28', 205000, 'Tarjeta', 7),
('2026-11-30', 108000, 'Transferencia', 8),
('2026-12-01', 170000, 'Efectivo', 9),
('2026-12-03', 100000, 'Tarjeta', 10),
('2026-12-07',  75000, 'Efectivo', 11),
('2026-12-11', 190000, 'Tarjeta', 12),
('2026-12-13', 150000, 'Efectivo', 13),
('2026-12-14', 125000, 'Transferencia', 14),
('2026-12-15', 130000, 'Efectivo', 15);

-- Usuarios de prueba (contraseña = 'clave123'). Se verifica con:
--   password_hash = crypt(<clave ingresada>, password_hash)
INSERT INTO USUARIO (username, password_hash, rol, estado) VALUES
('recepcion', crypt('clave123', gen_salt('bf')), 'Recepcionista', 'Activo'),
('admin',     crypt('clave123', gen_salt('bf')), 'Administrador', 'Activo'),
('direccion', crypt('clave123', gen_salt('bf')), 'Direccion', 'Activo');