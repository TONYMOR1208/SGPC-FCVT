<template>
  <div class="ponencia-container">
    <Navbar />

    <div class="card">
      <h2 class="title">📝 Registro de Ponencia</h2>

      <form @submit.prevent="registrarPonencia" class="form-ponencia">

        <!-- Tipo de publicación -->
        <div class="input-group">
          <label for="tipo_publicacion">Tipo de Publicación *</label>
          <input type="text" id="tipo_publicacion" v-model="form.tipo_publicacion" readonly />
        </div>

        <!-- Usuario -->
        <div class="input-group">
          <label for="usuario">Usuario *</label>
          <input type="text" id="usuario" v-model="form.usuario" readonly />
        </div>

        <!-- Carrera -->
        <div class="input-group">
          <label for="carrera">Carrera *</label>
          <select v-model="form.carrera" id="carrera" required>
            <option value="" disabled>Seleccione una carrera</option>
            <option v-for="c in carreras" :key="c.id" :value="c.id">{{ c.nombre }}</option>
          </select>
        </div>

        <!-- Proyecto -->
        <div class="input-group">
          <label for="proyecto">Proyecto *</label>
          <div class="project-select-row">
            <select v-model="form.proyecto" id="proyecto" required>
              <option value="" disabled>Seleccione un proyecto</option>
              <option v-for="p in proyectosFiltrados" :key="p.id" :value="p.id">{{ p.nombre }}</option>
            </select>
            <button
              v-if="esAdmin"
              type="button"
              class="btn-nuevo-proyecto"
              @click="abrirModalProyecto"
            >
              ➕ Nuevo
            </button>
          </div>
        </div>

        <!-- Área -->
        <div class="input-group">
          <label for="area">Área de Conocimiento *</label>
          <select v-model="form.area" id="area" required>
            <option value="" disabled>Seleccione un área</option>
            <option v-for="a in areas" :key="a.id" :value="a.id">{{ a.nombre }}</option>
          </select>
        </div>

        <!-- Subárea -->
        <div class="input-group">
          <label for="subarea">Subárea *</label>
          <select v-model="form.subarea" id="subarea" required>
            <option value="" disabled>Seleccione una subárea</option>
            <option v-for="s in subareas" :key="s.id" :value="s.id">{{ s.nombre }}</option>
          </select>
        </div>



        <!-- Fecha -->
        <div class="input-group">
          <label for="fecha">Fecha de publicación *</label>
          <input type="date" v-model="form.fecha_publicacion" id="fecha" required />
        </div>

 <!-- Evento -->
<div class="input-group">
  <label for="nombre_evento">Nombre del Evento *</label>
  <input
    type="text"
    id="nombre_evento"
    v-model="form.nombre_evento"
    required
    placeholder="Ingrese el nombre del evento"
  />
</div>


        <!-- Nombre ponencia -->
        <div class="input-group">
          <label for="nombre_ponencia">Nombre de la Ponencia *</label>
          <input
            type="text"
            v-model="form.nombre_ponencia"
            id="nombre_ponencia"
            required
            placeholder="Título completo de la ponencia"
          />
        </div>

        <!-- País -->
        <div class="input-group">
          <label for="pais">País *</label>
          <select v-model="form.pais" id="pais" required>
            <option value="" disabled>Seleccione un país</option>
            <option v-for="p in paises" :key="p.id" :value="p.id">{{ p.nombre }}</option>
          </select>
        </div>

        <!-- Ciudad -->
        <div class="input-group">
          <label for="ciudad">Ciudad *</label>
          <select v-model="form.ciudad" id="ciudad" required>
            <option value="" disabled>Seleccione una ciudad</option>
            <option v-for="c in ciudades" :key="c.id" :value="c.id">{{ c.nombre }}</option>
          </select>
        </div>

        <!-- Código ISSN/ISBN -->
        <div class="input-group">
          <label for="codigo">Código ISSN / ISBN</label>
          <input
            type="text"
            v-model="form.codigo_issn_isbn"
            id="codigo"
            placeholder="Opcional"
          />
        </div>

        <!-- Autores y Coautores -->
        <div class="input-group">
          <label>Autores *</label>
          <button
            type="button"
            class="btn-agregar-autor"
            @click="abrirModalAutores"
          >
            ➕ Seleccionar Autor(es)
          </button>

          <div v-for="(autor, index) in form.autores" :key="index" class="autor-chip">
            <span>
              {{ autor.tipo_participacion }} – {{ autor.identificacion }} – {{ autor.nombre }} {{ autor.apellido }}
            </span>
            <button type="button" @click="eliminarAutor(index)">✖</button>
          </div>
        </div>

        <button type="submit" class="btn-submit" :disabled="loading">
          {{ loading ? "Registrando..." : "Registrar Ponencia" }}
        </button>
      </form>

      <!-- Mensajes -->
      <transition name="fade">
        <p v-if="successMessage" class="success">{{ successMessage }}</p>
      </transition>
      <transition name="fade">
        <p v-if="errorMessage" class="error">{{ errorMessage }}</p>
      </transition>
    </div>

    <!-- MODAL AUTORES -->
    <div v-if="mostrarModalAutores" class="modal-overlay" @click.self="cerrarModalAutores">
      <div class="modal-content">
        <h3>Seleccionar Autor</h3>
        <input
          type="text"
          v-model="busquedaAutor"
          placeholder="Buscar por nombre, apellido o identificación"
          class="input-busqueda"
        />
        <div class="lista-autores">
          <div
            v-for="a in autoresFiltrados"
            :key="a.id"
            class="autor-item"
            @click="seleccionarAutor(a)"
          >
            {{ a.nombre_completo }} ({{ a.identificacion }})
          </div>
        </div>
        <button @click="cerrarModalAutores" class="btn-cerrar-modal">Cerrar</button>
      </div>
    </div>

    <!-- MODAL NUEVO PROYECTO -->
    <div v-if="mostrarModalProyecto" class="modal-overlay" @click.self="cerrarModalProyecto">
      <div class="modal-content">
        <h3>Nuevo Proyecto</h3>
        <input
          type="text"
          v-model="nuevoProyecto"
          placeholder="Nombre del nuevo proyecto"
          required
        />
        <button @click="guardarProyecto" class="btn-guardar-proyecto">Guardar</button>
        <button @click="cerrarModalProyecto" class="btn-cerrar-modal cancel">Cancelar</button>
      </div>
    </div>
  </div>
</template>


<script setup>
import { ref, onMounted, watch, computed } from "vue";
import api from "../../api/axios";


// ✅ Rol y usuario
const esAdmin = localStorage.getItem("rol") === "administrador";
const nombreUsuario = localStorage.getItem("nombres");

// -----------------------------------------------------
// 🧾 FORMULARIO PRINCIPAL
// -----------------------------------------------------
const form = ref({
  tipo_publicacion: "Ponencia",
  usuario: nombreUsuario,
  carrera: "",
  proyecto: "",
  area: "",
  subarea: "",
  subarea_especifica: "",
  fecha_publicacion: "",
  nombre_evento: "",
  nombre_ponencia: "",
  pais: "",
  ciudad: "",
  codigo_issn_isbn: "",
  autores: [],
});

// -----------------------------------------------------
// 📋 LISTAS DE DATOS
// -----------------------------------------------------
const carreras = ref([]);
const proyectos = ref([]);
const paises = ref([]);
const autores = ref([]);
const areas = ref([]);
const subareas = ref([]);
const subareasEspecificas = ref([]);
const ciudades = ref([]);
const eventos = ref([]);

// -----------------------------------------------------
// 🧭 ESTADOS Y MENSAJES
// -----------------------------------------------------
const successMessage = ref("");
const errorMessage = ref("");
const loading = ref(false);

// -----------------------------------------------------
// 👥 MODAL AUTORES
// -----------------------------------------------------
const mostrarModalAutores = ref(false);
const busquedaAutor = ref("");

const autoresFiltrados = computed(() => {
  const term = busquedaAutor.value.toLowerCase();
  return autores.value.filter(
    (a) =>
      a.nombre_completo.toLowerCase().includes(term) ||
      a.identificacion.toLowerCase().includes(term)
  );
});

const abrirModalAutores = () => (mostrarModalAutores.value = true);
const cerrarModalAutores = () => (mostrarModalAutores.value = false);

const seleccionarAutor = (autor) => {
  const tipo = prompt(
    `Tipo de participación de ${autor.nombre_completo} (Autor/Coautor):`
  );
  if (tipo) {
    form.value.autores.push({
      id: autor.id,
      identificacion: autor.identificacion,
      nombre: autor.nombre,
      apellido: autor.apellido,
      tipo_participacion: tipo,
    });
  }
  cerrarModalAutores();
};

const eliminarAutor = (index) => form.value.autores.splice(index, 1);

// -----------------------------------------------------
// 🧱 MODAL PROYECTO
// -----------------------------------------------------
const mostrarModalProyecto = ref(false);
const nuevoProyecto = ref("");

// ✅ Filtrar proyectos según carrera correctamente
const proyectosFiltrados = computed(() => {
  if (!form.value.carrera) return [];
  return proyectos.value.filter(
    (p) => p.estado && p.carrera === form.value.carrera
  );
});

const abrirModalProyecto = () => (mostrarModalProyecto.value = true);
const cerrarModalProyecto = () => (mostrarModalProyecto.value = false);

// Resetear proyecto cuando cambia la carrera
watch(() => form.value.carrera, () => {
  form.value.proyecto = "";
});

// -----------------------------------------------------
// 🌎 CARGA CIUDADES SEGÚN PAÍS
// -----------------------------------------------------
const cargarCiudadesPorPais = async (paisId) => {
  if (!paisId) {
    ciudades.value = [];
    return;
  }
  try {
    const res = await api.get(`/ciudades/?pais_id=${paisId}`);
    ciudades.value = res.data;
  } catch {
    ciudades.value = [];
  }
};

watch(() => form.value.pais, (nuevoPais) => {
  form.value.ciudad = "";
  cargarCiudadesPorPais(nuevoPais);
});

// -----------------------------------------------------
// 🌟 CARGA SUBÁREAS ESPECÍFICAS SEGÚN SUBÁREA
// -----------------------------------------------------
const cargarSubareasEspecificas = async (subareaId) => {
  if (!subareaId) {
    subareasEspecificas.value = [];
    return;
  }
  try {
    const res = await api.get(`/subareas-especificas/?subarea_id=${subareaId}`);
    subareasEspecificas.value = res.data;
  } catch {
    subareasEspecificas.value = [];
  }
};

watch(() => form.value.subarea, (nuevaSubarea) => {
  form.value.subarea_especifica = "";
  cargarSubareasEspecificas(nuevaSubarea);
});

// -----------------------------------------------------
// 🏗️ CREAR NUEVO PROYECTO
// -----------------------------------------------------
const guardarProyecto = async () => {
  if (!nuevoProyecto.value || !form.value.carrera) {
    alert("Debe ingresar un nombre y seleccionar una carrera.");
    return;
  }

  try {
    await api.post("/proyectos/", {
      nombre: nuevoProyecto.value,
      carrera: form.value.carrera,
    });

    successMessage.value = "Proyecto registrado correctamente.";
    cerrarModalProyecto();
    nuevoProyecto.value = "";

    const res = await api.get("/proyectos/");
    proyectos.value = res.data;
  } catch {
    errorMessage.value = "Error al registrar proyecto.";
  }
};

// -----------------------------------------------------
// 🚀 CARGA INICIAL DE DATOS
// -----------------------------------------------------
onMounted(async () => {
  try {
    const [
      resCarreras,
      resProyectos,
      resPaises,
      resAutores,
      resAreas,
      resSubareas,
      resEventos,
    ] = await Promise.all([
      api.get("/carreras/"),
      api.get("/proyectos/"),
      api.get("/paises/"),
      api.get("/autores/"),
      api.get("/areas/"),
      api.get("/subareas/"),
      api.get("/eventos/"),
    ]);

    carreras.value = resCarreras.data;
    proyectos.value = resProyectos.data;
    paises.value = resPaises.data;
    autores.value = resAutores.data;
    areas.value = resAreas.data;
    subareas.value = resSubareas.data;
    eventos.value = resEventos.data;
  } catch {
    errorMessage.value = "No se pudieron cargar los datos.";
  }
});

// -----------------------------------------------------
// 🧾 REGISTRO DE PONENCIA
// -----------------------------------------------------
const registrarPonencia = async () => {
  loading.value = true;
  successMessage.value = "";
  errorMessage.value = "";

  try {
    // 🔹 CORRECCIÓN: enviar 'autor_id' en lugar de 'id'
    const payload = {
      ...form.value,
      autores: form.value.autores.map((a) => ({
        autor_id: a.id,
        tipo_participacion: a.tipo_participacion,
      })),
    };

    const response = await api.post("/ponencias/registrar/", payload);

    successMessage.value =
      response.data.message || "Ponencia registrada correctamente.";

    // Reset formulario
    form.value = {
      tipo_publicacion: "Ponencia",
      usuario: nombreUsuario,
      carrera: "",
      proyecto: "",
      area: "",
      subarea: "",
    
      fecha_publicacion: "",
      nombre_evento: "",
      nombre_ponencia: "",
      pais: "",
      ciudad: "",
      codigo_issn_isbn: "",
      autores: [],
    };
  } catch {
    errorMessage.value = "Error al registrar ponencia.";
  } finally {
    loading.value = false;
  }
};

</script>

<style src="./PonenciaRegistro.css"></style>