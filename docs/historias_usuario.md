# Especificación de Requisitos Funcionales — Historias de Usuario

## Perfil: Recepcionista

### HU-01: Consultar médicos disponibles por especialidad
- **Historia:** Como recepcionista, quiero obtener un listado de los médicos disponibles filtrados por especialidad, para informar al paciente y asignar correctamente su consulta.
- **Criterios de aceptación:**
  1. El sistema permite seleccionar una especialidad desde el catálogo de especialidades.
  2. El listado muestra únicamente los médicos activos de esa especialidad junto con sus horarios disponibles.

### HU-02: Consultar costo base de una consulta
- **Historia:** Como recepcionista, quiero consultar el costo de una consulta según su tipo, para brindarle información precisa al paciente antes de agendar.
- **Criterios de aceptación:**
  1. El sistema muestra la tarifa vigente al seleccionar el tipo de consulta (general, especializada, odontológica o urgencias).
  2. La tarifa mostrada refleja automáticamente la última actualización realizada por el administrador.

### HU-03: Consultar descuentos por convenios empresariales
- **Historia:** Como recepcionista, quiero consultar los descuentos aplicables a pacientes con convenios empresariales, para validar los beneficios antes de liquidar un servicio.
- **Criterios de aceptación:**
  1. Al buscar un convenio o aseguradora, el sistema muestra el porcentaje o valor de descuento vigente y sus condiciones.
  2. El sistema indica claramente si el convenio se encuentra activo o inactivo.

### HU-04: Calcular el costo total de una consulta para un paciente
- **Historia:** Como recepcionista, quiero calcular el costo total de una consulta ingresando la identificación del paciente y el tipo de servicio, para informarle el valor exacto a pagar.
- **Criterios de aceptación:**
  1. El sistema identifica automáticamente la categoría del paciente (afiliado, particular o convenio) a partir de su número de identificación.
  2. El cálculo aplica los descuentos correspondientes según la categoría y muestra el desglose (subtotal, descuento y total a pagar).

### HU-05: Registrar un nuevo paciente
- **Historia:** Como recepcionista, quiero registrar los datos básicos y la categoría de un paciente nuevo, para poder agendarle citas y llevar su historial de atención.
- **Criterios de aceptación:**
  1. El sistema valida que el número de identificación no esté duplicado en la base de datos.
  2. Es obligatorio asignar una categoría de paciente (afiliado, particular o convenio) y, si aplica, seleccionar la aseguradora o empresa del catálogo.

### HU-06: Agendar una cita médica
- **Historia:** Como recepcionista, quiero agendar una cita especificando el paciente, el médico, el tipo de consulta, la fecha y la hora, para reservar el espacio de atención.
- **Criterios de aceptación:**
  1. El sistema impide agendar dos citas para el mismo médico en la misma fecha y hora.
  2. Al confirmarse, la cita queda registrada en estado "Agendada" y vinculada a la identificación del paciente y del médico.

### HU-07: Registrar la llegada del paciente a su cita
- **Historia:** Como recepcionista, quiero verificar la reserva de un paciente al llegar y actualizar el estado de su cita a "En curso", para notificar al médico que el paciente está listo.
- **Criterios de aceptación:**
  1. El sistema permite buscar la cita del día mediante el número de identificación del paciente.
  2. Al confirmar la llegada, el estado cambia de "Agendada" a "En curso" y se guarda la hora real de ingreso.

### HU-08: Asignar turno de atención sin cita previa
- **Historia:** Como recepcionista, quiero verificar la disponibilidad de médicos y asignar un turno a pacientes que llegan sin cita previa, para garantizar su atención oportuna.
- **Criterios de aceptación:**
  1. El sistema muestra los médicos con disponibilidad inmediata según el tipo de consulta requerida (por ejemplo, urgencias o general).
  2. Al asignar el turno, se crea el registro de atención en estado "En curso" sin requerir una reserva previa.

### HU-09: Registrar servicios adicionales a la cuenta del paciente
- **Historia:** Como recepcionista, quiero cargar servicios adicionales (exámenes de laboratorio, rayos X, fisioterapia, vacunación, etc.) a la cuenta del paciente, para que se incluyan en su cobro final.
- **Criterios de aceptación:**
  1. Cada servicio adicional registrado guarda automáticamente la fecha, la hora y el costo del servicio.
  2. Los servicios quedan asociados a la consulta o cuenta activa del paciente y pueden consultarse antes de facturar.

### HU-10: Generar factura y registrar deudas pendientes
- **Historia:** Como recepcionista, quiero generar la factura al finalizar la consulta sumando el costo de la cita y los servicios adicionales, y registrar la deuda si el paciente no paga en el momento, para llevar el control financiero.
- **Criterios de aceptación:**
  1. La factura detalla el costo de la consulta, los descuentos aplicados, cada servicio adicional y el monto total.
  2. Si el paciente se retira sin cancelar, el sistema permite marcar la factura como "Pendiente de pago" y registra automáticamente el saldo en el historial de deudas del paciente.

### HU-21: Cancelar una cita médica agendada
- **Historia:** Como recepcionista, quiero registrar la cancelación de una cita médica previamente agendada, para liberar el espacio del médico y alimentar el registro estadístico de cancelaciones.
- **Criterios de aceptación:**
  1. Solo se pueden cancelar citas que se encuentren en estado "Agendada".
  2. Al cancelar, el estado cambia a "Cancelada", se registra la fecha/motivo de cancelación y el horario del médico vuelve a quedar disponible.

### HU-22: Registrar pago o abono de deuda y asociar codeudor
- **Historia:** Como recepcionista, quiero registrar pagos o abonos a facturas pendientes y asociar un paciente codeudor cuando exista deuda, para mantener actualizado el saldo y el respaldo financiero.
- **Criterios de aceptación:**
  1. El sistema permite registrar abonos parciales o totales a una factura pendiente y cambia su estado a "Pagada" cuando el saldo llega a cero.
  2. Si la factura queda con saldo pendiente, el sistema permite vincular a otro paciente registrado como codeudor responsable.

---

## Perfil: Administrador

### HU-11: Modificar el costo de las consultas
- **Historia:** Como administrador, quiero modificar las tarifas de las consultas según su tipo, para mantener actualizados los precios del centro médico.
- **Criterios de aceptación:**
  1. El sistema valida que el nuevo costo sea un valor numérico mayor a cero.
  2. El cambio aplica únicamente para las nuevas citas y facturaciones, sin alterar el valor de facturas ya emitidas históricamente.

### HU-12: Definir descuentos y beneficios para convenios
- **Historia:** Como administrador, quiero crear y modificar los descuentos y beneficios asociados a los convenios empresariales, para aplicar correctamente los acuerdos comerciales vigentes.
- **Criterios de aceptación:**
  1. El sistema permite asignar un porcentaje de descuento válido (entre 0% y 100%) a cada convenio.
  2. Se pueden activar o desactivar convenios sin eliminar su registro histórico en la base de datos.

### HU-13: Gestionar el catálogo de especialidades y aseguradoras
- **Historia:** Como administrador, quiero crear, editar y desactivar registros en los catálogos de especialidades médicas y aseguradoras, para estandarizar la información del sistema.
- **Criterios de aceptación:**
  1. El sistema impide registrar especialidades o aseguradoras con nombres duplicados.
  2. No se permite eliminar físicamente un elemento del catálogo si ya está asociado a médicos o pacientes; en su lugar, se permite inactivarlo.

### HU-14: Gestionar el registro de médicos y su supervisión
- **Historia:** Como administrador, quiero registrar, actualizar, asignar médico supervisor y cambiar el estado de los médicos del centro, para mantener al día la planta profesional y la jerarquía operativa.
- **Criterios de aceptación:**
  1. Todo médico registrado debe tener al menos una especialidad seleccionada del catálogo, un documento de identificación único y la opción de asignar un médico supervisor.
  2. Un médico marcado como "Inactivo" deja de aparecer en las búsquedas de disponibilidad para agendar nuevas citas.

### HU-15: Gestionar el catálogo de servicios adicionales
- **Historia:** Como administrador, quiero crear y actualizar el catálogo de servicios adicionales (laboratorio, rayos X, vacunación, etc.) con sus respectivas tarifas, para que la recepción pueda cargarlos correctamente.
- **Criterios de aceptación:**
  1. Cada servicio adicional requiere un nombre único, descripción y costo unitario positivo.
  2. Los cambios de tarifa se reflejan de inmediato al momento de cargar nuevos servicios a un paciente.

---

## Perfil: Dirección

### HU-16: Consultar listado detallado de servicios y especialidades
- **Historia:** Como director, quiero generar un listado detallado de todos los servicios y especialidades médicas disponibles con sus tarifas, para revisar el portafolio actual del centro médico.
- **Criterios de aceptación:**
  1. El informe agrupa claramente las especialidades médicas, los tipos de consulta y los servicios adicionales activos.
  2. El reporte incluye el costo vigente de cada servicio y permite filtrar por estado (activo/inactivo).

### HU-17: Generar informe de citas agendadas por paciente
- **Historia:** Como director, quiero consultar el informe histórico de citas agendadas por un paciente específico, para hacer seguimiento a su frecuencia de atención y cumplimiento.
- **Criterios de aceptación:**
  1. El sistema permite buscar al paciente por su número de identificación o nombre completo.
  2. El informe muestra fecha, hora, médico tratante, tipo de consulta y estado final de cada cita (finalizada, agendada, cancelada).

### HU-18: Consultar consolidado mensual de ingresos por servicios adicionales
- **Historia:** Como director, quiero obtener un consolidado mensual de los ingresos generados por servicios adicionales, para evaluar la rentabilidad de estas áreas de apoyo.
- **Criterios de aceptación:**
  1. El reporte permite seleccionar el mes y el año a consultar.
  2. Muestra el total facturado desglosado por cada tipo de servicio adicional y la suma total consolidada del periodo.

### HU-19: Consultar estadísticas de ocupación de médicos y servicios más solicitados
- **Historia:** Como director, quiero visualizar el porcentaje de ocupación de los médicos y el ranking de servicios más solicitados, para optimizar la asignación de horarios y recursos.
- **Criterios de aceptación:**
  1. El sistema calcula el porcentaje de ocupación comparando las horas con citas atendidas frente a las horas disponibles de cada médico en un rango de fechas.
  2. El listado de servicios más solicitados se ordena de mayor a menor según la cantidad de veces que fueron prestados.

### HU-20: Consultar la tasa de cancelación de citas
- **Historia:** Como director, quiero conocer la tasa de cancelación de citas en un periodo determinado, para identificar problemas de ausentismo y tomar medidas correctivas.
- **Criterios de aceptación:**
  1. El sistema permite filtrar el cálculo por un rango de fechas (fecha inicio y fecha fin).
  2. El informe muestra el total de citas programadas, el número de citas canceladas y el porcentaje exacto de cancelación resultante.

---

## Seguridad y Acceso (Todos los perfiles)

### HU-23: Iniciar sesión según perfil de usuario
- **Historia:** Como usuario del sistema (recepcionista, administrador o director), quiero autenticarme con mis credenciales, para acceder únicamente a las funcionalidades autorizadas para mi rol.
- **Criterios de aceptación:**
  1. El sistema valida usuario y contraseña contra la base de datos y redirige al panel correspondiente al rol asignado.
  2. Un usuario sin permisos no puede acceder a rutas o acciones de otro perfil (por ejemplo, un recepcionista no puede modificar tarifas de consulta).
