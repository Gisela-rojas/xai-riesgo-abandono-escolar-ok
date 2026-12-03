// Dirección del backend (FastAPI)
export const API = process.env.REACT_APP_API_URL || "http://127.0.0.1:8000";

// Trae la lista de estudiantes del backend
export async function obtenerEstudiantes() {
  const res = await fetch(`${API}/estudiantes`);
  if (!res.ok) throw new Error("No se pudo obtener la lista de estudiantes.");
  const data = await res.json();
  return Array.isArray(data) ? data : data.estudiantes || [];
}

// HU-001: envía el archivo CSV/Excel al backend para cargar los estudiantes
export async function cargarEstudiantes(archivo) {
  const formulario = new FormData();
  formulario.append("archivo", archivo);

  let res;
  try {
    res = await fetch(`${API}/estudiantes/cargar`, {
      method: "POST",
      body: formulario,
    });
  } catch {
    throw new Error("No se pudo conectar con el servidor.");
  }

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(
      typeof data.detail === "string"
        ? data.detail
        : "No se pudo cargar el archivo."
    );
  }
  return data;
}

// HU-002: pide el puntaje de riesgo de un estudiante
export async function obtenerRiesgo(idEstudiante) {
  const res = await fetch(`${API}/estudiantes/${idEstudiante}/riesgo`);
  if (res.status === 404) throw new Error("Estudiante no encontrado.");
  if (!res.ok) throw new Error("No se pudo calcular el riesgo.");

  // Responde { id_estudiante, nivel, puntaje, fecha_calculo, advertencia }
  return await res.json();
}
// HU-003: reporta que una explicación no se comprendió
export async function enviarFeedback(idEstudiante, comentario) {
  const res = await fetch(`${API}/estudiantes/${idEstudiante}/feedback`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ comentario }),
  });
  if (!res.ok) throw new Error("No se pudo enviar el reporte.");
  return await res.json();
}
// HU-003: pide la explicación del riesgo de un estudiante
export async function obtenerExplicacion(idEstudiante) {
  const res = await fetch(`${API}/estudiantes/${idEstudiante}/explicacion`);
  if (!res.ok) throw new Error("No se pudo obtener la explicación.");
  return await res.json();
}


export async function obtenerAuditoria() {
  const res = await fetch(`${API}/auditoria/sesgo`);
  if (res.status === 400) {
    const data = await res.json();
    throw new Error(data.detail || "No hay datos suficientes para auditar.");
  }
  if (!res.ok) throw new Error("No se pudo ejecutar la auditoría.");
  return await res.json();
}

// HU-008: historial de predicciones e intervenciones de un estudiante
export async function obtenerHistorial(idEstudiante) {
  const res = await fetch(`${API}/estudiantes/${idEstudiante}/historial`);
  if (!res.ok) throw new Error("No se pudo obtener el historial.");
  return await res.json();
}

// HU-008: registra una intervención de seguimiento
export async function registrarIntervencion(idEstudiante, fecha, descripcion) {
  const res = await fetch(`${API}/estudiantes/${idEstudiante}/intervenciones`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ fecha, descripcion }),
  });
  if (res.status === 400 || res.status === 404) {
    const data = await res.json();
    throw new Error(data.detail || "No se pudo registrar la intervención.");
  }
  if (!res.ok) throw new Error("No se pudo registrar la intervención.");
  return await res.json();
}

// HU-009: descarga un reporte en Excel generado por el backend
async function descargarArchivo(url, nombre) {
  const res = await fetch(url);
  if (res.status === 400 || res.status === 404) {
    const data = await res.json();
    throw new Error(data.detail || "No se pudo generar el reporte.");
  }
  if (!res.ok) throw new Error("No se pudo generar el reporte.");
  const blob = await res.blob();
  const enlace = document.createElement("a");
  enlace.href = URL.createObjectURL(blob);
  enlace.download = nombre;
  enlace.click();
  URL.revokeObjectURL(enlace.href);
}

export function descargarReporteEstudiante(id) {
  return descargarArchivo(`${API}/reportes/estudiante/${id}`, `reporte_estudiante_${id}.xlsx`);
}

export function descargarReporteAula(grado, aula) {
  const consulta = `grado=${encodeURIComponent(grado)}&aula=${encodeURIComponent(aula)}`;
  return descargarArchivo(`${API}/reportes/aula?${consulta}`, `reporte_aula_${grado}_${aula}.xlsx`);
}