    INSERT INTO ASEGURADORA (nombre, nit, estado) VALUES
    ('Sura', '800088702', 'Activa'),
    ('Nueva EPS', '900156264', 'Activa'),
    ('Sanitas', '800251440', 'Activa'),
    ('Salud Total', '800130907', 'Activa'),
    ('Compensar', '860066942', 'Activa'),
    ('Coomeva', '805000427', 'Inactiva'),
    ('Famisanar', '830003564', 'Activa'),
    ('SOS EPS', '805001157', 'Activa'),
    ('Aliansalud', '830113831', 'Activa'),
    ('Medimas', '901097473', 'Inactiva');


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


    INSERT INTO PACIENTE
    (documento, nombres, apellidos, fecha_nac, calle, ciudad, codeudor_id)
    VALUES
    ('1111111111', 'Juan', 'Perez', '1998-05-12', 'Calle 10 # 15-20', 'Tulua', NULL),
    ('2222222222', 'Maria', 'Lopez', '2000-08-23', 'Carrera 20 # 10-15', 'Tulua', 1),
    ('3333333333', 'Carlos', 'Gomez', '1995-02-14', 'Calle 15 # 20-30', 'Buga', NULL),
    ('4444444444', 'Laura', 'Martinez', '2002-11-30', 'Carrera 12 # 8-25', 'Tulua', NULL),
    ('5555555555', 'Andres', 'Rodriguez', '1999-07-19', 'Calle 8 # 14-10', 'Buga', NULL),
    ('6666666666', 'Sofia', 'Ramirez', '2001-03-05', 'Carrera 15 # 22-18', 'Tulua', NULL),
    ('7777777777', 'Daniel', 'Torres', '1997-09-17', 'Calle 25 # 12-40', 'Andalucia', 5),
    ('8888888888', 'Valentina', 'Castro', '2003-01-25', 'Carrera 18 # 9-12', 'Tulua', NULL),
    ('9999999999', 'Sebastian', 'Moreno', '1996-06-11', 'Calle 30 # 16-22', 'Buga', 8),
    ('1010101010', 'Camila', 'Herrera', '2000-12-08', 'Carrera 10 # 5-30', 'Tulua', NULL);


    UPDATE PACIENTE SET codeudor_id = 1 WHERE id_paciente = 2;
    UPDATE PACIENTE SET codeudor_id = 3 WHERE id_paciente = 4;
    UPDATE PACIENTE SET codeudor_id = 5 WHERE id_paciente = 6;


    INSERT INTO TELEFONO_PACIENTE (id_paciente, telefono) VALUES
    (1, '3001111111'),
    (1, '3101111111'),
    (2, '3002222222'),
    (3, '3003333333'),
    (4, '3004444444'),
    (5, '3005555555'),
    (6, '3006666666'),
    (7, '3007777777'),
    (8, '3008888888'),
    (9, '3009999999'),
    (10, '3010101010');


    INSERT INTO AFILIADO
    (id_paciente, num_afiliacion, tipo_regimen, id_aseguradora)
    VALUES
    (1, 'AFI-001', 'Contributivo', 1),
    (2, 'AFI-002', 'Contributivo', 2),
    (3, 'AFI-003', 'Subsidiado', 3),
    (4, 'AFI-004', 'Contributivo', 4);


    INSERT INTO PARTICULAR (id_paciente, observaciones) VALUES
    (5, 'Paciente particular frecuente'),
    (6, 'Primera consulta'),
    (7, 'Paciente con antecedentes de consultas generales');


    INSERT INTO CONVENIO_EMPRESARIAL
    (id_paciente, id_convenio, codigo_empleado)
    VALUES
    (8, 1, 'EMP-001'),
    (9, 5, 'EMP-002'),
    (10, 4, 'EMP-003');


    INSERT INTO TIPO_CONSULTA (nombre, costo_base) VALUES
    ('General', 50000),
    ('Especializada', 100000),
    ('Odontologica', 70000),
    ('Urgencias', 120000),
    ('Pediatria', 80000),
    ('Cardiologia', 150000),
    ('Dermatologia', 110000),
    ('Oftalmologia', 90000),
    ('Ginecologia', 130000),
    ('Neurologia', 180000);


    INSERT INTO ESPECIALIDAD (nombre, estado) VALUES
    ('Medicina General', 'Activa'),
    ('Pediatria', 'Activa'),
    ('Cardiologia', 'Activa'),
    ('Dermatologia', 'Activa'),
    ('Odontologia', 'Activa'),
    ('Ginecologia', 'Activa'),
    ('Neurologia', 'Activa'),
    ('Oftalmologia', 'Activa'),
    ('Ortopedia', 'Activa'),
    ('Psiquiatria', 'Inactiva');


    INSERT INTO MEDICO
    (documento, reg_profesional, nombres, apellidos, estado, supervisor_id)
    VALUES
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
    (1, '3101110001'),
    (2, '3101110002'),
    (3, '3101110003'),
    (4, '3101110004'),
    (5, '3101110005'),
    (6, '3101110006'),
    (7, '3101110007'),
    (8, '3101110008'),
    (9, '3101110009'),
    (10, '3101110010');


    INSERT INTO MEDICO_ESPECIALIDAD (id_medico, id_especialidad) VALUES
    (1, 1),
    (2, 2),
    (3, 3),
    (4, 4),
    (5, 5),
    (6, 6),
    (7, 7),
    (8, 8),
    (9, 9),
    (10, 10),
    (1, 3),
    (3, 1),
    (5, 1),
    (10, 2);


    INSERT INTO HORARIO_MEDICO
    (id_medico, dia, hora_inicio, hora_fin)
    VALUES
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


    INSERT INTO CITA_MEDICA
    (fecha_hora_prog, hora_llegada, estado, sin_cita_previa,
    motivo_cancelacion, id_paciente, id_medico, id_tipo_consulta)
    VALUES
    ('2026-12-01 08:00:00', '07:50', 'Atendida', FALSE, NULL, 1, 1, 1),
    ('2026-12-01 09:00:00', NULL, 'Programada', FALSE, NULL, 2, 2, 2),
    ('2026-12-02 10:00:00', NULL, 'Cancelada', FALSE, 'Paciente no puede asistir', 3, 3, 3),
    ('2026-12-02 11:00:00', '10:55', 'Atendida', TRUE, NULL, 4, 4, 4),
    ('2026-12-03 08:30:00', NULL, 'Programada', FALSE, NULL, 5, 5, 5),
    ('2026-12-03 10:00:00', '09:55', 'Atendida', FALSE, NULL, 6, 6, 6),
    ('2026-12-04 14:00:00', NULL, 'Programada', FALSE, NULL, 7, 7, 7),
    ('2026-12-04 15:00:00', NULL, 'Cancelada', FALSE, 'Solicitud de cancelacion', 8, 8, 8),
    ('2026-12-05 09:00:00', '08:50', 'Atendida', FALSE, NULL, 9, 10, 9),
    ('2026-12-05 10:00:00', NULL, 'Programada', FALSE, NULL, 10, 1, 10);


    INSERT INTO SERVICIO_ADICIONAL
    (nombre, costo_unitario, estado)
    VALUES
    ('Radiografia', 80000, 'Activo'),
    ('Examen de sangre', 35000, 'Activo'),
    ('Electrocardiograma', 90000, 'Activo'),
    ('Ecografia', 120000, 'Activo'),
    ('Limpieza dental', 60000, 'Activo'),
    ('Prueba de glucosa', 20000, 'Activo'),
    ('Examen de orina', 25000, 'Activo'),
    ('Tomografia', 250000, 'Activo'),
    ('Curacion', 30000, 'Activo'),
    ('Prueba de embarazo', 40000, 'Inactivo');


    INSERT INTO FACTURA
    (fecha_emision, subtotal_consulta, descuento, estado_pago, id_cita)
    VALUES
    ('2026-12-01', 50000, 0, 'Pagada', 1),
    ('2026-12-02', 120000, 0, 'Parcial', 4),
    ('2026-12-03', 150000, 0, 'Parcial', 6),
    ('2026-12-05', 130000, 19500, 'Pagada', 9);


    INSERT INTO DETALLE_SERVICIO
    (id_factura, num_item, fecha_hora, cantidad, precio_cobrado, id_servicio)
    VALUES
    (1, 1, '2026-12-01 08:30:00', 1, 35000, 2),
    (1, 2, '2026-12-01 08:40:00', 1, 20000, 6),
    (2, 1, '2026-12-02 11:30:00', 1, 80000, 1),
    (2, 2, '2026-12-02 11:45:00', 1, 25000, 7),
    (3, 1, '2026-12-03 10:30:00', 1, 90000, 3),
    (3, 2, '2026-12-03 10:45:00', 1, 30000, 9),
    (4, 1, '2026-12-05 09:30:00', 1, 60000, 5),
    (4, 2, '2026-12-05 09:45:00', 1, 40000, 4);


    INSERT INTO PAGO
    (fecha_pago, monto_pagado, metodo_pago, id_factura)
    VALUES
    ('2026-12-01', 105000, 'Efectivo', 1),
    ('2026-12-02', 50000, 'Tarjeta', 2),
    ('2026-12-03', 100000, 'Transferencia', 3),
    ('2026-12-04', 50000, 'Efectivo', 3),
    ('2026-12-05', 210500, 'Tarjeta', 4);