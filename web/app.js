// Dirección base de la API. Es relativa porque la web y la API salen del mismo sitio (Nginx)
const API = "/api";

let usuarios = {};   // guarda los usuarios como {id: nombre} para mostrar quién escribió cada comentario
let incidenciaActual = null;   // id de la incidencia que se está viendo

// Atajo para buscar un elemento de la página por su id
const $ = (id) => document.getElementById(id);

// Muestra un aviso durante unos segundos (verde si va bien, rojo si hay error)
function mostrarMensaje(texto, esError = false) {
  const m = $("mensaje");
  m.textContent = texto;   // textContent muestra el texto tal cual y no lo interpreta como HTML
  m.className = "mensaje " + (esError ? "error" : "ok");
  m.hidden = false;
  setTimeout(() => { m.hidden = true; }, 4000);
}

// Función general para hablar con la API: ruta, método HTTP y datos (opcionales)
async function llamarAPI(ruta, metodo = "GET", datos = null) {
  const opciones = { method: metodo, headers: {} };
  if (datos) {
    opciones.headers["Content-Type"] = "application/json";   // avisa de que enviamos JSON
    opciones.body = JSON.stringify(datos);                    // convierte el objeto a texto JSON
  }
  const resp = await fetch(API + ruta, opciones);             // hace la petición
  if (resp.status === 204) return null;                       // 204 = hecho, sin contenido
  let cuerpo;
  try {
    cuerpo = await resp.json();                               // la API responde siempre en JSON
  } catch (e) {
    // Si no es JSON (por ejemplo Nginx devuelve un 502 porque la API está caída)
    throw new Error("La API no responde (código " + resp.status + ")");
  }
  if (!resp.ok) throw new Error(cuerpo.error || "Error " + resp.status);   // errores 4xx/5xx
  return cuerpo;
}

// Carga la lista de incidencias (con el filtro de estado si hay uno elegido)
async function cargarIncidencias() {
  try {
    const filtro = $("filtro").value;
    const ruta = "/incidents" + (filtro ? "?status=" + encodeURIComponent(filtro) : "");
    const incidencias = await llamarAPI(ruta);
    const tbody = $("tabla");
    tbody.replaceChildren();                                  // vacía la tabla antes de rellenarla

    if (incidencias.length === 0) {
      const fila = document.createElement("tr");
      const celda = document.createElement("td");
      celda.colSpan = 5;
      celda.textContent = "No hay incidencias";
      fila.appendChild(celda);
      tbody.appendChild(fila);
    }

    for (const i of incidencias) {
      const fila = document.createElement("tr");
      for (const valor of [i.id, i.title, i.priority, i.status]) {
        const celda = document.createElement("td");
        celda.textContent = valor;                            // textContent evita que se ejecute código inyectado
        fila.appendChild(celda);
      }
      const celdaBoton = document.createElement("td");
      const boton = document.createElement("button");
      boton.textContent = "Ver";
      boton.addEventListener("click", () => verIncidencia(i.id));
      celdaBoton.appendChild(boton);
      fila.appendChild(celdaBoton);
      tbody.appendChild(fila);
    }
  } catch (e) {
    mostrarMensaje(e.message, true);
  }
}

// Carga los usuarios y rellena el desplegable de los comentarios
async function cargarUsuarios() {
  try {
    const lista = await llamarAPI("/users");
    usuarios = {};
    const select = $("sel-usuario");
    select.replaceChildren();
    for (const u of lista) {
      usuarios[u.id] = u.name;
      const opcion = document.createElement("option");
      opcion.value = u.id;
      opcion.textContent = u.name;
      select.appendChild(opcion);
    }
  } catch (e) {
    mostrarMensaje(e.message, true);
  }
}

// Formatea una fecha que viene de la API para mostrarla legible
function formatearFecha(texto) {
  return new Date(texto).toLocaleString("es-ES");
}

// Dibuja la lista de comentarios de la incidencia que se está viendo
function pintarComentarios(lista) {
  const ul = $("comentarios");
  ul.replaceChildren();
  if (lista.length === 0) {
    const li = document.createElement("li");
    li.textContent = "Todavía no hay comentarios";
    ul.appendChild(li);
  }
  for (const c of lista) {
    const li = document.createElement("li");
    const autor = usuarios[c.user_id] || "Usuario " + c.user_id;
    li.textContent = autor + " (" + formatearFecha(c.created_at) + "): " + c.comment;
    ul.appendChild(li);
  }
}

// Muestra el detalle de una incidencia y sus comentarios
async function verIncidencia(id) {
  try {
    const inc = await llamarAPI("/incidents/" + id);
    const comentarios = await llamarAPI("/incidents/" + id + "/comments");
    incidenciaActual = id;
    $("det-id").textContent = "#" + inc.id;
    $("det-titulo").textContent = inc.title;
    $("det-descripcion").textContent = inc.description || "(sin descripción)";
    $("det-prioridad").textContent = inc.priority;
    $("det-creada").textContent = formatearFecha(inc.created_at);
    $("det-estado").value = inc.status;
    pintarComentarios(comentarios);
    $("detalle").hidden = false;                              // muestra la sección de detalle
    $("detalle").scrollIntoView({ behavior: "smooth" });
  } catch (e) {
    mostrarMensaje(e.message, true);
  }
}

// ---------- Eventos: qué pasa cuando el usuario pulsa algo ----------

// Crear una incidencia
$("form-incidencia").addEventListener("submit", async (evento) => {
  evento.preventDefault();                                    // evita que el formulario recargue la página
  try {
    await llamarAPI("/incidents", "POST", {
      title: $("titulo").value,
      description: $("descripcion").value,
      priority: $("prioridad").value,
    });
    $("form-incidencia").reset();
    mostrarMensaje("Incidencia creada");
    cargarIncidencias();
  } catch (e) {
    mostrarMensaje(e.message, true);
  }
});

// Cambiar el estado de la incidencia que se está viendo
$("btn-estado").addEventListener("click", async () => {
  try {
    await llamarAPI("/incidents/" + incidenciaActual, "PUT", { status: $("det-estado").value });
    mostrarMensaje("Estado actualizado");
    cargarIncidencias();
  } catch (e) {
    mostrarMensaje(e.message, true);
  }
});

// Añadir un comentario
$("form-comentario").addEventListener("submit", async (evento) => {
  evento.preventDefault();
  try {
    await llamarAPI("/incidents/" + incidenciaActual + "/comments", "POST", {
      user_id: Number($("sel-usuario").value),
      comment: $("texto-comentario").value,
    });
    $("texto-comentario").value = "";
    mostrarMensaje("Comentario añadido");
    pintarComentarios(await llamarAPI("/incidents/" + incidenciaActual + "/comments"));
  } catch (e) {
    mostrarMensaje(e.message, true);
  }
});

// Crear un usuario
$("form-usuario").addEventListener("submit", async (evento) => {
  evento.preventDefault();
  try {
    await llamarAPI("/users", "POST", { name: $("nombre-usuario").value, email: $("email-usuario").value });
    $("form-usuario").reset();
    mostrarMensaje("Usuario creado");
    cargarUsuarios();
  } catch (e) {
    mostrarMensaje(e.message, true);
  }
});

// Cambiar el filtro de estado vuelve a cargar la lista
$("filtro").addEventListener("change", cargarIncidencias);

// Al abrir la página, carga usuarios e incidencias
cargarUsuarios();
cargarIncidencias();