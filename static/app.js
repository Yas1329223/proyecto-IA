const CATEGORY_COLORS = {
  "Soporte Tecnico":  "#7c6cf0",
  "Facturacion":      "#d63384",
  "Consulta General": "#b048c8",
  "Queja":            "#e07aad",
  "Cancelacion":      "#9b59b6",
};

const HISTORY_KEY = "supportflow_history";
const MAX_HISTORY = 20;

// al cargar la página
document.addEventListener("DOMContentLoaded", () => {
  updateCounter();
});

// --- toasts ---

function showToast(msg, type = "success") {
  const container = document.getElementById("toast-container");
  const icon      = type === "success" ? "✦" : "⚠️";

  const toast = document.createElement("div");
  toast.className = `toast toast--${type}`;
  toast.innerHTML = `<span class="toast-icon">${icon}</span><span>${msg}</span>`;
  container.appendChild(toast);

  setTimeout(() => {
    toast.classList.add("removing");
    toast.addEventListener("animationend", () => toast.remove());
  }, 3200);
}

// --- contador del header ---

async function updateCounter() {
  try {
    const res  = await fetch("/stats");
    const data = await res.json();
    const badge = document.getElementById("counter-badge");
    document.getElementById("counter-num").textContent = data.total.toLocaleString();
    badge.style.display = "inline-flex";
  } catch {
    // si el servidor no responde, no mostramos el badge
  }
}

// --- copiar ID del ticket ---

function copyTicketId() {
  const id = document.getElementById("ticket-id").textContent;
  navigator.clipboard.writeText(id).then(() => {
    showToast(`ID ${id} copiado`);
  });
}

// --- timeline animada ---

function animateTimeline() {
  const pasos = ["tl-1", "tl-2", "tl-3", "tl-4"];

  pasos.forEach(id => {
    const el = document.getElementById(id);
    el.classList.remove("visible", "line-done");
  });

  pasos.forEach((id, i) => {
    setTimeout(() => {
      const el = document.getElementById(id);
      el.classList.add("visible");
      if (i < pasos.length - 1) {
        setTimeout(() => el.classList.add("line-done"), 150);
      }
    }, i * 420);
  });
}

// --- historial en localStorage ---

function getHistory() {
  try {
    return JSON.parse(localStorage.getItem(HISTORY_KEY)) || [];
  } catch {
    return [];
  }
}

function saveToHistory(data, subject) {
  const history = getHistory();
  history.unshift({
    id:       data.ticket_id,
    category: data.category,
    subject:  subject || "(sin asunto)",
    time:     new Date().toLocaleString("es-GT", {
                hour: "2-digit", minute: "2-digit",
                day:  "2-digit", month: "2-digit",
              }),
    color: data.color,
  });
  if (history.length > MAX_HISTORY) history.pop();
  localStorage.setItem(HISTORY_KEY, JSON.stringify(history));
}

function clearHistory() {
  localStorage.removeItem(HISTORY_KEY);
  showToast("Historial borrado");
  renderModalBody();
}

// --- modal del historial ---

function renderModalBody() {
  const history = getHistory();
  const body    = document.getElementById("modal-body");

  if (history.length === 0) {
    body.innerHTML = `<p class="history-empty">Todavía no hay solicitudes registradas.<br/>Crea tu primer ticket para verlo aquí.</p>`;
    return;
  }

  const rows = history.map((e, i) => `
    <tr class="hist-row" onclick="toggleDetail(${i})">
      <td><span class="history-id">${e.id}</span></td>
      <td><span class="history-cat-pill" style="background:${e.color}">${e.category}</span></td>
      <td class="hist-subject">${e.subject.length > 40 ? e.subject.slice(0, 40) + "…" : e.subject}</td>
      <td><span class="history-time">${e.time}</span></td>
      <td>
        <button class="hist-delete-btn" onclick="deleteTicket('${e.id}', event)" title="Eliminar">✕</button>
      </td>
    </tr>
    <tr class="hist-detail-row" id="detail-${i}" style="display:none">
      <td colspan="5">
        <div class="hist-detail-box">
          <div class="hist-detail-header">
            <span class="history-id">${e.id}</span>
            <span class="history-cat-pill" style="background:${e.color}">${e.category}</span>
            <span class="history-time">${e.time}</span>
          </div>
          <div class="hist-detail-field">
            <span class="hist-detail-label">Asunto</span>
            <span>${e.subject}</span>
          </div>
        </div>
      </td>
    </tr>`).join("");

  body.innerHTML = `
    <table class="history-table">
      <thead>
        <tr>
          <th>Ticket</th><th>Categoría</th><th>Asunto</th><th>Hora</th><th></th>
        </tr>
      </thead>
      <tbody>${rows}</tbody>
    </table>`;
}

function openHistoryModal() {
  renderModalBody();
  document.getElementById("history-modal").classList.add("open");
  document.body.style.overflow = "hidden";
}

function toggleDetail(index) {
  const row = document.getElementById(`detail-${index}`);
  const isOpen = row.style.display !== "none";
  // cerrar todos los detalles abiertos
  document.querySelectorAll(".hist-detail-row").forEach(r => r.style.display = "none");
  document.querySelectorAll(".hist-row").forEach(r => r.classList.remove("hist-row--active"));
  if (!isOpen) {
    row.style.display = "table-row";
    row.previousElementSibling.classList.add("hist-row--active");
  }
}

function deleteTicket(ticketId, event) {
  event.stopPropagation(); // evitar que abra el detalle al eliminar
  const history = getHistory().filter(e => e.id !== ticketId);
  localStorage.setItem(HISTORY_KEY, JSON.stringify(history));
  renderModalBody();
  showToast("Ticket eliminado");
}

function closeModal() {
  document.getElementById("history-modal").classList.remove("open");
  document.body.style.overflow = "";
}

// cerrar modal al hacer clic fuera
document.getElementById("history-modal").addEventListener("click", (e) => {
  if (e.target === e.currentTarget) closeModal();
});

// --- clasificar ---

async function classify() {
  const subject     = document.getElementById("subject").value.trim();
  const description = document.getElementById("description").value.trim();

  document.querySelectorAll(".error-msg").forEach(e => e.remove());

  if (!description && !subject) {
    showToast("Ingresa al menos la descripción.", "error");
    return;
  }

  document.getElementById("btn-text").style.display    = "none";
  document.getElementById("btn-loading").style.display = "inline";
  document.getElementById("btn-classify").disabled     = true;

  try {
    const res = await fetch("/classify", {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ subject, description }),
    });
    const data = await res.json();

    if (!res.ok) {
      showToast(data.error || "Error al clasificar.", "error");
      return;
    }

    showResult(data, subject, description);
    saveToHistory(data, subject);
    updateCounter();
    showToast(`Ticket ${data.ticket_id} creado`);

  } catch {
    showToast("No se pudo conectar con el servidor.", "error");
  } finally {
    document.getElementById("btn-text").style.display    = "inline";
    document.getElementById("btn-loading").style.display = "none";
    document.getElementById("btn-classify").disabled     = false;
  }
}

// --- mostrar resultado ---

function showResult(data, subject, description) {
  document.getElementById("ticket-id").textContent      = data.ticket_id;
  document.getElementById("category-icon").textContent  = data.icon;
  document.getElementById("category-name").textContent  = data.category;
  document.getElementById("result-subject").textContent = subject || "(sin asunto)";
  document.getElementById("result-description").textContent =
    description.length > 200 ? description.slice(0, 200) + "…" : description;

  document.getElementById("category-badge").style.background = data.color;

  // barras de confianza
  const barsContainer = document.getElementById("confidence-bars");
  barsContainer.innerHTML = "";
  for (const [cat, prob] of Object.entries(data.probabilities)) {
    const pct   = (prob * 100).toFixed(1);
    const color = CATEGORY_COLORS[cat] || "#6b7280";
    barsContainer.innerHTML += `
      <div class="conf-item">
        <div class="conf-label-row">
          <span>${cat}</span><span>${pct}%</span>
        </div>
        <div class="conf-bar-bg">
          <div class="conf-bar-fill" style="width:${pct}%;background:${color}"></div>
        </div>
      </div>`;
  }

  const section = document.getElementById("result-section");
  section.style.display = "block";
  section.scrollIntoView({ behavior: "smooth" });
  setTimeout(animateTimeline, 200);
}

// --- resetear formulario ---

function resetForm() {
  document.getElementById("subject").value     = "";
  document.getElementById("description").value = "";
  document.getElementById("result-section").style.display = "none";
  window.scrollTo({ top: 0, behavior: "smooth" });
}

// --- nav: historial ---

document.getElementById("nav-historial").addEventListener("click", (e) => {
  e.preventDefault();
  openHistoryModal();
});

// --- nav: estadísticas ---

document.getElementById("nav-metrics").addEventListener("click", async (e) => {
  e.preventDefault();
  const section   = document.getElementById("metricas");
  section.style.display = "block";
  section.scrollIntoView({ behavior: "smooth" });

  const container = document.getElementById("metrics-content");
  container.innerHTML = "Cargando estadísticas…";

  try {
    const res  = await fetch("/metrics");
    const data = await res.json();
    if (!res.ok) {
      container.innerHTML = `<p style="color:var(--pink)">${data.error}</p>`;
      return;
    }
    renderMetrics(data, container);
  } catch {
    container.innerHTML = `<p style="color:var(--pink)">No se pudo cargar.</p>`;
  }
});

// --- renderizar métricas ---

function renderMetrics(data, container) {
  const { avg, classes, confusion } = data;
  const pc = avg.per_class;

  const globalHtml = `
    <div class="global-metrics">
      <div class="metric-chip">
        <div class="chip-value">${(avg.accuracy * 100).toFixed(1)}%</div>
        <div class="chip-label">Precisión global</div>
      </div>
      <div class="metric-chip">
        <div class="chip-value">${(avg.macro_f1 * 100).toFixed(1)}%</div>
        <div class="chip-label">Macro F1</div>
      </div>
    </div>`;

  const tableRows = classes.map(c => `
    <tr>
      <td>${c}</td>
      <td>${(pc[c].precision * 100).toFixed(1)}%</td>
      <td>${(pc[c].recall    * 100).toFixed(1)}%</td>
      <td>${(pc[c].f1        * 100).toFixed(1)}%</td>
    </tr>`).join("");

  const tableHtml = `
    <table>
      <thead><tr><th>Categoría</th><th>Precisión</th><th>Recall</th><th>F1-Score</th></tr></thead>
      <tbody>${tableRows}</tbody>
    </table>`;

  const cmHeader = classes.map(c => `<th>${c.substring(0,10)}</th>`).join("");
  const cmRows   = classes.map(real => {
    const cells = classes.map(pred => {
      const v  = confusion[real]?.[pred] || 0;
      const ok = real === pred;
      return `<td style="${ok ? "background:#fce7f3;font-weight:700;color:var(--pink)" : ""}">${v}</td>`;
    }).join("");
    return `<tr><td style="font-weight:600">${real.substring(0,14)}</td>${cells}</tr>`;
  }).join("");

  const cmHtml = `
    <h3 style="margin-top:1.5rem;font-size:.78rem;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);margin-bottom:.75rem">
      Matriz de Confusión
    </h3>
    <div style="overflow-x:auto">
      <table>
        <thead><tr><th>Real \\ Predicho</th>${cmHeader}</tr></thead>
        <tbody>${cmRows}</tbody>
      </table>
    </div>`;

  container.innerHTML = globalHtml + tableHtml + cmHtml;
}
