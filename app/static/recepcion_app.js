(() => {
  const money = (v) => "$" + Number(v || 0).toLocaleString("es-CO", { maximumFractionDigits: 0 });

  function notify(msg, type = "ok") {
    const box = document.getElementById("rec-toast");
    if (!box) return;
    box.style.display = "flex";
    box.innerHTML = `<div class="flash ${type}">${msg}</div>`;
    setTimeout(() => {
      box.style.display = "none";
    }, 5000);
  }

  async function api(url, opts = {}) {
    const res = await fetch(url, {
      headers: { "Content-Type": "application/json" },
      ...opts,
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || `Error HTTP ${res.status}`);
    return data;
  }

  // Tabs
  document.querySelectorAll("#rec-tabs .pill-tab").forEach((tab) => {
    tab.addEventListener("click", (e) => {
      e.preventDefault();
      document.querySelectorAll("#rec-tabs .pill-tab").forEach((t) => t.classList.remove("active"));
      tab.classList.add("active");
      const target = tab.getAttribute("data-tab");
      document.querySelectorAll(".rec-panel").forEach((p) => {
        p.style.display = p.id === target ? "block" : "none";
      });
    });
  });

  // Dynamic patient category fields
  const catSel = document.getElementById("pac-cat");
  function syncCatFields() {
    const val = catSel.value;
    document.getElementById("campos-afiliado").style.display = val === "afiliado" ? "flex" : "none";
    document.getElementById("campos-convenio").style.display = val === "convenio" ? "flex" : "none";
    document.getElementById("campos-particular").style.display = val === "particular" ? "flex" : "none";
  }
  if (catSel) {
    catSel.addEventListener("change", syncCatFields);
    syncCatFields();
  }

  async function loadPacientes() {
    const rows = await api("/api/pacientes/");
    document.getElementById("pacientes-count").textContent = `${rows.length} pacientes`;

    const selCita = document.getElementById("cita-paciente");
    const selCod = document.getElementById("pac-codeudor");
    selCita.innerHTML = rows.map((p) => `<option value="${p.id_paciente}">${p.documento} — ${p.nombres} ${p.apellidos}</option>`).join("");
    selCod.innerHTML = `<option value="">Sin codeudor</option>` + rows.map((p) => `<option value="${p.id_paciente}">${p.documento} — ${p.nombres} ${p.apellidos}</option>`).join("");

    const tbody = document.getElementById("tabla-pacientes");
    tbody.innerHTML = rows.map((p) => `
      <tr>
        <td><strong>${p.documento}</strong></td>
        <td>${p.nombres} ${p.apellidos}</td>
        <td><span class="badge badge-info">${p.categoria}</span><br><small style="color:var(--muted)">${p.detalle_categoria}</small></td>
        <td>${p.telefonos}</td>
        <td>
          ${p.nombre_codeudor || "—"}
          <button class="btn btn-secondary btn-sm" style="margin-left:6px;" onclick="window.recAsignarCodeudor(${p.id_paciente})">Editar</button>
        </td>
      </tr>
    `).join("") || `<tr><td colspan="5" class="empty-state">Sin pacientes.</td></tr>`;
  }

  async function loadMedicosSelect() {
    const rows = await api("/api/medicos/?solo_activos=1");
    const sel = document.getElementById("cita-medico");
    sel.innerHTML = rows.map((m) => `<option value="${m.id_medico}">Dr(a). ${m.nombres} ${m.apellidos} (${m.horarios})</option>`).join("");
  }

  async function loadCitas() {
    const rows = await api("/api/citas/");
    document.getElementById("citas-count").textContent = `${rows.length} citas`;
    const tbody = document.getElementById("tabla-citas");
    tbody.innerHTML = rows.map((c) => {
      const badgeClass =
        c.estado === "Finalizada" ? "badge-ok" :
        c.estado === "Cancelada" ? "badge-err" :
        c.estado === "En curso" ? "badge-warn" : "badge-info";

      let actions = "—";
      if (c.estado === "Agendada") {
        actions = `
          <button class="btn btn-primary btn-sm" onclick="window.recCambiarEstado(${c.id_cita}, 'En curso')">Llegada</button>
          <button class="btn btn-secondary btn-sm" onclick="window.recCancelarCita(${c.id_cita})">Cancelar</button>
        `;
      } else if (c.estado === "En curso") {
        actions = `
          <button class="btn btn-primary btn-sm" onclick="window.recFacturarCita(${c.id_cita})">Finalizar y Facturar</button>
        `;
      } else if (c.estado === "Finalizada" && !c.id_factura) {
        actions = `
          <button class="btn btn-secondary btn-sm" onclick="window.recFacturarCita(${c.id_cita})">Generar factura</button>
        `;
      } else if (c.id_factura) {
        actions = `<small style="color:var(--muted)">Factura #${c.id_factura}</small>`;
      }

      return `
        <tr>
          <td>#${c.id_cita}</td>
          <td>${c.fecha_hora_prog}<br><small style="color:var(--muted)">${c.sin_cita_previa ? "Sin cita" : "Programada"}</small></td>
          <td>${c.nombre_paciente}<br><small style="color:var(--muted)">${c.doc_paciente}</small></td>
          <td>${c.nombre_medico}</td>
          <td>${c.tipo_consulta}</td>
          <td><span class="badge ${badgeClass}">${c.estado}</span></td>
          <td style="white-space:nowrap;">${actions}</td>
        </tr>
      `;
    }).join("") || `<tr><td colspan="7" class="empty-state">Sin citas registradas.</td></tr>`;
  }

  async function loadFacturas() {
    const rows = await api("/api/facturacion/facturas");
    document.getElementById("facturas-count").textContent = `${rows.length} facturas`;

    const pendientes = rows.filter((f) => f.estado_pago !== "Pagada");
    const optsPend = pendientes.length
      ? pendientes.map((f) => `<option value="${f.id_factura}">Factura #${f.id_factura} — ${f.nombre_paciente} (Saldo: ${money(f.saldo_pendiente)})</option>`).join("")
      : `<option value="">Sin facturas pendientes</option>`;

    document.getElementById("sf-factura").innerHTML = optsPend;
    document.getElementById("pg-factura").innerHTML = optsPend;

    const tbody = document.getElementById("tabla-facturas");
    tbody.innerHTML = rows.map((f) => `
      <tr>
        <td><strong>#${f.id_factura}</strong></td>
        <td>${f.fecha_emision}</td>
        <td>${f.nombre_paciente}</td>
        <td>${f.nombre_codeudor || "—"}</td>
        <td class="num">${money(f.subtotal_consulta - f.descuento)}</td>
        <td class="num">${money(f.total_servicios)}</td>
        <td class="num"><strong>${money(f.total_factura)}</strong></td>
        <td class="num">${money(f.total_pagado)}</td>
        <td class="num" style="color:${Number(f.saldo_pendiente) > 0 ? "var(--accent-2)" : "var(--accent)"};"><strong>${money(f.saldo_pendiente)}</strong></td>
        <td><span class="badge ${f.estado_pago === "Pagada" ? "badge-ok" : "badge-warn"}">${f.estado_pago}</span></td>
      </tr>
    `).join("") || `<tr><td colspan="10" class="empty-state">Sin facturas registradas.</td></tr>`;
  }

  async function loadDisponibilidad() {
    const esp = document.getElementById("disp-esp").value;
    const fh = document.getElementById("disp-fecha").value;
    const qs = new URLSearchParams();
    if (esp) qs.set("id_especialidad", esp);
    if (fh) qs.set("fecha_hora", fh);
    const rows = await api(`/api/citas/disponibilidad?${qs.toString()}`);
    const tbody = document.getElementById("tabla-disp");
    tbody.innerHTML = rows.map((m) => {
      let badge = `<span class="badge badge-ok">Activo</span>`;
      if (typeof m.disponible_en_fecha === "boolean") {
        badge = m.disponible_en_fecha
          ? `<span class="badge badge-ok">Disponible</span>`
          : `<span class="badge badge-err">No disponible</span>`;
      }
      return `
        <tr>
          <td><strong>${m.nombre_medico}</strong></td>
          <td>${m.especialidades}</td>
          <td><small>${m.horarios}</small></td>
          <td>${badge}</td>
        </tr>
      `;
    }).join("") || `<tr><td colspan="4" class="empty-state">No hay médicos activos para esa especialidad.</td></tr>`;
  }

  // Global action handlers
  window.recCambiarEstado = async (idCita, estado) => {
    try {
      await api(`/api/citas/${idCita}/estado`, {
        method: "PATCH",
        body: JSON.stringify({ estado }),
      });
      notify(`Cita #${idCita} actualizada a '${estado}'.`);
      await loadCitas();
    } catch (e) {
      notify(e.message, "error");
    }
  };

  window.recCancelarCita = async (idCita) => {
    const motivo = window.prompt("Motivo de cancelación (obligatorio):");
    if (!motivo || !motivo.trim()) return;
    try {
      await api(`/api/citas/${idCita}/estado`, {
        method: "PATCH",
        body: JSON.stringify({ estado: "Cancelada", motivo_cancelacion: motivo.trim() }),
      });
      notify(`Cita #${idCita} cancelada correctamente.`);
      await loadCitas();
    } catch (e) {
      notify(e.message, "error");
    }
  };

  window.recFacturarCita = async (idCita) => {
    try {
      const f = await api("/api/facturacion/facturas", {
        method: "POST",
        body: JSON.stringify({ id_cita: idCita }),
      });
      notify(`Factura #${f.id_factura} generada automáticamente (consulta ${money(f.subtotal_consulta)}, descuento ${money(f.descuento)}).`);
      await Promise.all([loadCitas(), loadFacturas()]);
    } catch (e) {
      notify(e.message, "error");
    }
  };

  window.recAsignarCodeudor = async (idPaciente) => {
    const cod = window.prompt("Ingresa el ID del paciente codeudor (o déjalo vacío para quitar):");
    if (cod === null) return;
    try {
      await api(`/api/pacientes/${idPaciente}/codeudor`, {
        method: "PATCH",
        body: JSON.stringify({ codeudor_id: cod.trim() ? Number(cod.trim()) : null }),
      });
      notify(`Codeudor actualizado para paciente #${idPaciente}.`);
      await Promise.all([loadPacientes(), loadFacturas()]);
    } catch (e) {
      notify(e.message, "error");
    }
  };

  // Form bindings
  document.getElementById("form-cita").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const res = await api("/api/citas/", {
        method: "POST",
        body: JSON.stringify({
          id_paciente: Number(document.getElementById("cita-paciente").value),
          id_medico: Number(document.getElementById("cita-medico").value),
          id_tipo_consulta: Number(document.getElementById("cita-tipo").value),
          fecha_hora_prog: document.getElementById("cita-fecha").value,
          sin_cita_previa: document.getElementById("cita-modalidad").value === "true",
        }),
      });
      notify(`Cita #${res.id_cita} creada en estado '${res.estado}'.`);
      await loadCitas();
    } catch (err) {
      notify(err.message, "error");
    }
  });

  document.getElementById("form-paciente").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      const payload = {
        documento: document.getElementById("pac-doc").value,
        categoria: document.getElementById("pac-cat").value,
        nombres: document.getElementById("pac-nom").value,
        apellidos: document.getElementById("pac-ape").value,
        fecha_nac: document.getElementById("pac-fnac").value,
        telefono: document.getElementById("pac-tel").value,
        calle: document.getElementById("pac-calle").value,
        ciudad: document.getElementById("pac-ciudad").value,
        codeudor_id: document.getElementById("pac-codeudor").value || null,
        num_afiliacion: document.getElementById("pac-num-afi").value,
        tipo_regimen: document.getElementById("pac-regimen").value,
        id_aseguradora: document.getElementById("pac-aseg").value,
        id_convenio: document.getElementById("pac-conv").value,
        codigo_empleado: document.getElementById("pac-cod-emp").value,
        observaciones: document.getElementById("pac-obs").value,
      };
      const p = await api("/api/pacientes/", { method: "POST", body: JSON.stringify(payload) });
      notify(`Paciente ${p.nombres} ${p.apellidos} registrado (#${p.id_paciente}).`);
      e.target.reset();
      syncCatFields();
      await loadPacientes();
    } catch (err) {
      notify(err.message, "error");
    }
  });

  document.getElementById("form-serv-factura").addEventListener("submit", async (e) => {
    e.preventDefault();
    const idFact = document.getElementById("sf-factura").value;
    if (!idFact) return notify("No hay una factura pendiente seleccionada.", "error");
    try {
      const item = await api(`/api/facturacion/facturas/${idFact}/servicios`, {
        method: "POST",
        body: JSON.stringify({
          id_servicio: Number(document.getElementById("sf-servicio").value),
          cantidad: Number(document.getElementById("sf-cantidad").value),
        }),
      });
      notify(`Ítem #${item.num_item} agregado a factura #${idFact} con tarifa oficial (${money(item.precio_cobrado)}).`);
      await loadFacturas();
    } catch (err) {
      notify(err.message, "error");
    }
  });

  document.getElementById("form-pago").addEventListener("submit", async (e) => {
    e.preventDefault();
    const idFact = document.getElementById("pg-factura").value;
    if (!idFact) return notify("No hay una factura pendiente seleccionada.", "error");
    try {
      const r = await api(`/api/facturacion/facturas/${idFact}/pagos`, {
        method: "POST",
        body: JSON.stringify({
          monto_pagado: Number(document.getElementById("pg-monto").value),
          metodo_pago: document.getElementById("pg-metodo").value,
        }),
      });
      notify(`Pago registrado. Nuevo saldo: ${money(r.saldo_pendiente)} (${r.estado_pago}).`);
      e.target.reset();
      await loadFacturas();
    } catch (err) {
      notify(err.message, "error");
    }
  });

  document.getElementById("form-calc").addEventListener("submit", async (e) => {
    e.preventDefault();
    const doc = document.getElementById("calc-doc").value.trim();
    const tipo = document.getElementById("calc-tipo").value;
    try {
      const c = await api(`/api/facturacion/calcular-costo?documento=${encodeURIComponent(doc)}&id_tipo_consulta=${tipo}`);
      document.getElementById("calc-resultado").innerHTML = `
        <div class="kpi-card">
          <div class="kpi-label">${c.nombre_paciente} · ${c.categoria} ${c.convenio_empresa ? `(${c.convenio_empresa})` : ""}</div>
          <div class="kpi-value accent">${money(c.total_consulta)}</div>
          <div class="kpi-sub">
            Consulta ${c.tipo_consulta}: ${money(c.subtotal_consulta)} · Descuento (${c.pct_descuento}%): -${money(c.descuento)}
          </div>
        </div>
      `;
    } catch (err) {
      notify(err.message, "error");
    }
  });

  document.getElementById("form-disp").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      await loadDisponibilidad();
    } catch (err) {
      notify(err.message, "error");
    }
  });

  Promise.all([loadPacientes(), loadMedicosSelect(), loadCitas(), loadFacturas(), loadDisponibilidad()])
    .catch((err) => notify(err.message, "error"));
})();
