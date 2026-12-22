(() => {
  const money = (v) => "$" + Number(v || 0).toLocaleString("es-CO", { maximumFractionDigits: 0 });

  function notify(msg, type = "ok") {
    const box = document.getElementById("adm-toast");
    if (!box) return;
    box.style.display = "flex";
    box.innerHTML = `<div class="flash ${type}">${msg}</div>`;
    setTimeout(() => { box.style.display = "none"; }, 4500);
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
  document.querySelectorAll("#adm-tabs .pill-tab").forEach((tab) => {
    tab.addEventListener("click", (e) => {
      e.preventDefault();
      document.querySelectorAll("#adm-tabs .pill-tab").forEach((t) => t.classList.remove("active"));
      tab.classList.add("active");
      const target = tab.getAttribute("data-tab");
      document.querySelectorAll(".adm-panel").forEach((p) => {
        p.style.display = p.id === target ? "block" : "none";
      });
    });
  });

  async function loadTipos() {
    const rows = await api("/api/catalogos/tipos-consulta");
    document.getElementById("adm-tabla-tipos").innerHTML = rows.map((t) => `
      <tr>
        <td><strong>${t.nombre}</strong></td>
        <td class="num">
          <input type="number" id="tc-costo-${t.id_tipo_consulta}" value="${Number(t.costo_base)}" min="0.01" step="any" style="width:120px; text-align:right;">
        </td>
        <td>
          <button class="btn btn-primary btn-sm" onclick="window.admGuardarTarifa(${t.id_tipo_consulta})">Guardar</button>
        </td>
      </tr>
    `).join("");
  }

  async function loadConvenios() {
    const rows = await api("/api/catalogos/convenios");
    document.getElementById("adm-tabla-convenios").innerHTML = rows.map((c) => {
      const nextEstado = c.estado === "Activo" ? "Inactivo" : "Activo";
      return `
        <tr>
          <td><strong>${c.empresa}</strong></td>
          <td class="num">${c.pct_descuento}%</td>
          <td><span class="badge ${c.estado === "Activo" ? "badge-ok" : "badge-muted"}">${c.estado}</span></td>
          <td style="white-space:nowrap;">
            <button class="btn btn-secondary btn-sm" onclick="window.admEditarPct(${c.id_convenio}, ${c.pct_descuento})">% Desc.</button>
            <button class="btn btn-secondary btn-sm" onclick="window.admToggle('convenios', ${c.id_convenio}, '${nextEstado}')">${nextEstado === "Activo" ? "Activar" : "Inactivar"}</button>
          </td>
        </tr>
      `;
    }).join("");
  }

  async function loadCatalogos() {
    const [esps, asegs, servs] = await Promise.all([
      api("/api/catalogos/especialidades"),
      api("/api/catalogos/aseguradoras"),
      api("/api/catalogos/servicios"),
    ]);

    document.getElementById("adm-tabla-esp").innerHTML = esps.map((e) => {
      const next = e.estado === "Activo" ? "Inactivo" : "Activo";
      return `
        <tr>
          <td>${e.nombre}</td>
          <td><span class="badge ${e.estado === "Activo" ? "badge-ok" : "badge-muted"}">${e.estado}</span></td>
          <td><button class="btn btn-secondary btn-sm" onclick="window.admToggle('especialidades', ${e.id_especialidad}, '${next}')">${next === "Activo" ? "Activar" : "Inactivar"}</button></td>
        </tr>
      `;
    }).join("");

    document.getElementById("adm-tabla-aseg").innerHTML = asegs.map((a) => {
      const next = a.estado === "Activo" ? "Inactivo" : "Activo";
      return `
        <tr>
          <td>${a.nombre}</td>
          <td>${a.nit}</td>
          <td><span class="badge ${a.estado === "Activo" ? "badge-ok" : "badge-muted"}">${a.estado}</span></td>
          <td><button class="btn btn-secondary btn-sm" onclick="window.admToggle('aseguradoras', ${a.id_aseguradora}, '${next}')">${next === "Activo" ? "Activar" : "Inactivar"}</button></td>
        </tr>
      `;
    }).join("");

    document.getElementById("adm-tabla-serv").innerHTML = servs.map((s) => {
      const next = s.estado === "Activo" ? "Inactivo" : "Activo";
      return `
        <tr>
          <td><strong>${s.nombre}</strong></td>
          <td><small style="color:var(--muted)">${s.descripcion}</small></td>
          <td class="num">${money(s.costo_unitario)}</td>
          <td><span class="badge ${s.estado === "Activo" ? "badge-ok" : "badge-muted"}">${s.estado}</span></td>
          <td style="white-space:nowrap;">
            <button class="btn btn-secondary btn-sm" onclick="window.admEditarServ(${s.id_servicio}, ${Number(s.costo_unitario)})">Tarifa</button>
            <button class="btn btn-secondary btn-sm" onclick="window.admToggle('servicios', ${s.id_servicio}, '${next}')">${next === "Activo" ? "Activar" : "Inactivar"}</button>
          </td>
        </tr>
      `;
    }).join("");
  }

  async function loadMedicos() {
    const rows = await api("/api/medicos/");
    document.getElementById("adm-med-count").textContent = `${rows.length} médicos`;

    document.getElementById("med-sup").innerHTML = `<option value="">Sin supervisor</option>` +
      rows.map((m) => `<option value="${m.id_medico}">Dr(a). ${m.nombres} ${m.apellidos}</option>`).join("");

    document.getElementById("adm-tabla-med").innerHTML = rows.map((m) => {
      const next = m.estado === "Activo" ? "Inactivo" : "Activo";
      return `
        <tr>
          <td><strong>${m.nombres} ${m.apellidos}</strong><br><small style="color:var(--muted)">${m.reg_profesional} · ${m.documento}</small></td>
          <td>${m.especialidades}</td>
          <td><small>${m.horarios}</small></td>
          <td>${m.nombre_supervisor || "—"}</td>
          <td><span class="badge ${m.estado === "Activo" ? "badge-ok" : "badge-muted"}">${m.estado}</span></td>
          <td style="white-space:nowrap;">
            <button class="btn btn-secondary btn-sm" onclick="window.admToggleMedico(${m.id_medico}, '${next}')">${next === "Activo" ? "Activar" : "Inactivar"}</button>
          </td>
        </tr>
      `;
    }).join("");
  }

  window.admGuardarTarifa = async (idTipo) => {
    const val = document.getElementById(`tc-costo-${idTipo}`).value;
    try {
      const r = await api(`/api/catalogos/tipos-consulta/${idTipo}`, {
        method: "PATCH",
        body: JSON.stringify({ costo_base: Number(val) }),
      });
      notify(`Tarifa de ${r.nombre} actualizada a ${money(r.costo_base)}.`);
      await loadTipos();
    } catch (e) { notify(e.message, "error"); }
  };

  window.admEditarPct = async (idConv, actual) => {
    const pct = window.prompt("Nuevo porcentaje de descuento (0 - 100):", actual);
    if (pct === null || !pct.trim()) return;
    try {
      await api(`/api/catalogos/convenios/${idConv}`, {
        method: "PATCH",
        body: JSON.stringify({ pct_descuento: Number(pct) }),
      });
      notify("Porcentaje de convenio actualizado.");
      await loadConvenios();
    } catch (e) { notify(e.message, "error"); }
  };

  window.admEditarServ = async (idServ, actual) => {
    const costo = window.prompt("Nueva tarifa unitaria ($):", actual);
    if (costo === null || !costo.trim()) return;
    try {
      await api(`/api/catalogos/servicios/${idServ}`, {
        method: "PATCH",
        body: JSON.stringify({ costo_unitario: Number(costo) }),
      });
      notify("Tarifa del servicio actualizada.");
      await loadCatalogos();
    } catch (e) { notify(e.message, "error"); }
  };

  window.admToggle = async (recurso, id, estado) => {
    try {
      await api(`/api/catalogos/${recurso}/${id}`, {
        method: "PATCH",
        body: JSON.stringify({ estado }),
      });
      notify(`Estado actualizado a ${estado}.`);
      await Promise.all([loadConvenios(), loadCatalogos()]);
    } catch (e) { notify(e.message, "error"); }
  };

  window.admToggleMedico = async (idMed, estado) => {
    try {
      await api(`/api/medicos/${idMed}`, {
        method: "PATCH",
        body: JSON.stringify({ estado }),
      });
      notify(`Médico #${idMed} marcado como ${estado}.`);
      await loadMedicos();
    } catch (e) { notify(e.message, "error"); }
  };

  // Create forms
  document.getElementById("form-convenio").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      await api("/api/catalogos/convenios", {
        method: "POST",
        body: JSON.stringify({
          empresa: document.getElementById("conv-emp").value,
          pct_descuento: Number(document.getElementById("conv-pct").value),
        }),
      });
      notify("Convenio creado.");
      e.target.reset();
      await loadConvenios();
    } catch (err) { notify(err.message, "error"); }
  });

  document.getElementById("form-esp").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      await api("/api/catalogos/especialidades", {
        method: "POST",
        body: JSON.stringify({ nombre: document.getElementById("esp-nom").value }),
      });
      notify("Especialidad agregada.");
      e.target.reset();
      await loadCatalogos();
    } catch (err) { notify(err.message, "error"); }
  });

  document.getElementById("form-aseg").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      await api("/api/catalogos/aseguradoras", {
        method: "POST",
        body: JSON.stringify({
          nombre: document.getElementById("aseg-nom").value,
          nit: document.getElementById("aseg-nit").value,
        }),
      });
      notify("Aseguradora agregada.");
      e.target.reset();
      await loadCatalogos();
    } catch (err) { notify(err.message, "error"); }
  });

  document.getElementById("form-serv").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      await api("/api/catalogos/servicios", {
        method: "POST",
        body: JSON.stringify({
          nombre: document.getElementById("serv-nom").value,
          descripcion: document.getElementById("serv-desc").value,
          costo_unitario: Number(document.getElementById("serv-costo").value),
        }),
      });
      notify("Servicio adicional creado.");
      e.target.reset();
      await loadCatalogos();
    } catch (err) { notify(err.message, "error"); }
  });

  document.getElementById("form-medico").addEventListener("submit", async (e) => {
    e.preventDefault();
    try {
      await api("/api/medicos/", {
        method: "POST",
        body: JSON.stringify({
          documento: document.getElementById("med-doc").value,
          reg_profesional: document.getElementById("med-reg").value,
          nombres: document.getElementById("med-nom").value,
          apellidos: document.getElementById("med-ape").value,
          telefono: document.getElementById("med-tel").value,
          especialidades: [Number(document.getElementById("med-esp").value)],
          supervisor_id: document.getElementById("med-sup").value || null,
          dia: document.getElementById("med-dia").value,
          hora_inicio: document.getElementById("med-hini").value,
          hora_fin: document.getElementById("med-hfin").value,
        }),
      });
      notify("Médico registrado con su especialidad y horario.");
      e.target.reset();
      await loadMedicos();
    } catch (err) { notify(err.message, "error"); }
  });

  Promise.all([loadTipos(), loadConvenios(), loadCatalogos(), loadMedicos()])
    .catch((err) => notify(err.message, "error"));
})();
