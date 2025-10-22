<template>
  <div class="capitulo-container">
    <Navbar />

    <div class="card">
      <h2 class="title">📖 Registro de Capítulo de Libro</h2>

      <form @submit.prevent="registrarCapitulo" class="form-capitulo">
        <!-- Proyecto asociado -->
        <div class="input-group">
          <label for="proyecto">Proyecto asociado *</label>
          <div class="project-select-row">
            <select v-model="form.proyecto" id="proyecto" required>
              <option value="" disabled>Seleccione un proyecto</option>
              <option v-for="p in proyectosFiltrados" :key="p.id" :value="p.id">
                {{ p.nombre }} ({{ p.carrera_nombre }})
              </option>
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

        <!-- Nombre del capítulo -->
        <div class="input-group">
          <label for="nombre_capitulo">Nombre del capítulo *</label>
          <input
            type="text"
            v-model="form.nombre_capitulo"
            id="nombre_capitulo"
            placeholder="Ingrese el nombre del capítulo"
            required
          />
        </div>

        <!-- Nombre del libro -->
        <div class="input-group">
          <label for="nombre_libro">Nombre del libro *</label>
          <input
            type="text"
            v-model="form.nombre_libro"
            id="nombre_libro"
            placeholder="Ingrese el nombre del libro"
            required
          />
        </div>

        <!-- Código ISBN -->
        <div class="input-group">
          <label for="codigo_isbn">Código ISBN</label>
          <input
            type="text"
            v-model="form.codigo_isbn"
            id="codigo_isbn"
            placeholder="Ej: 978-3-16-148410-0"
          />
        </div>

        <!-- Editorial / Compilador -->
        <div class="input-group">
          <label for="editorial">Editorial / Compilador</label>
          <input
            type="text"
            v-model="form.editorial_compilador"
            id="editorial"
            placeholder="Ingrese la editorial o compilador"
          />
        </div>

        <!-- Autores -->
        <div class="input-group">
          <label>Autores *</label>
          <button type="button" class="btn-agregar-autor" @click="abrirModalAutores">
            ➕ Seleccionar Autor(es)
          </button>
          <div v-for="(autor, index) in form.autores" :key="index" class="autor-chip">
            <span>{{ autor.nombre_completo }} - {{ autor.tipo_participacion }}</span>
            <button type="button" @click="eliminarAutor(index)">✖</button>
          </div>
        </div>

        <!-- Link del capítulo -->
        <div class="input-group">
          <label for="link_capitulo">Link del capítulo</label>
          <input type="url" v-model="form.link_capitulo" id="link_capitulo" placeholder="https://..." />
        </div>

        <!-- Botón enviar -->
        <button type="submit" class="btn-submit" :disabled="loading">
          {{ loading ? "Registrando..." : "Registrar Capítulo" }}
        </button>

        <!-- Mensajes -->
        <transition name="fade">
          <p v-if="successMessage" class="success">{{ successMessage }}</p>
        </transition>
        <transition name="fade">
          <p v-if="errorMessage" class="error">{{ errorMessage }}</p>
        </transition>
      </form>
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
        <div class="modal-buttons">
          <button @click="guardarProyecto" class="btn-guardar-proyecto">Guardar</button>
          <button @click="cerrarModalProyecto" class="btn-cerrar-modal cancel">Cancelar</button>
        </div>
      </div>
    </div>
  </div>
</template>



<script setup>
import { ref, onMounted, computed } from "vue";
import api from "../../api/axios";


// ✅ Rol admin desde localStorage
const esAdmin = localStorage.getItem("rol") === "administrador";

// -----------------------------------------------------
// 🧾 FORMULARIO PRINCIPAL
// -----------------------------------------------------
const form = ref({
  proyecto: "",
  nombre_capitulo: "",
  nombre_libro: "",
  codigo_isbn: "",
  editor_compilador: "",
  link_capitulo: "",
  autores: [],
});

// -----------------------------------------------------
// 📋 LISTAS DE DATOS
// -----------------------------------------------------
const proyectos = ref([]);
const autores = ref([]);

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
  const tipo = prompt(`Tipo de participación de ${autor.nombre_completo}:`);
  if (tipo) {
    form.value.autores.push({
      id: autor.id,
      nombre_completo: autor.nombre_completo,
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

const proyectosFiltrados = computed(() =>
  proyectos.value.filter((p) => p.activo)
);

const abrirModalProyecto = () => (mostrarModalProyecto.value = true);
const cerrarModalProyecto = () => (mostrarModalProyecto.value = false);

const guardarProyecto = async () => {
  if (!nuevoProyecto.value) {
    alert("Debe ingresar un nombre para el proyecto.");
    return;
  }
  try {
    await api.post("/proyectos/", { nombre: nuevoProyecto.value });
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
// 🏗️ CARGA INICIAL DE DATOS
// -----------------------------------------------------
onMounted(async () => {
  try {
    const [resProyectos, resAutores] = await Promise.all([
      api.get("/proyectos/"),
      api.get("/autores/"),
    ]);
    proyectos.value = resProyectos.data;
    autores.value = resAutores.data;
  } catch {
    errorMessage.value = "No se pudieron cargar los datos.";
  }
});

// -----------------------------------------------------
// 🧾 REGISTRO DE CAPÍTULO
// -----------------------------------------------------
const registrarCapitulo = async () => {
  loading.value = true;
  successMessage.value = "";
  errorMessage.value = "";

  try {
    const payload = {
      ...form.value,
      autores: form.value.autores.map((a) => ({
        id: a.id,
        tipo_participacion: a.tipo_participacion,
      })),
    };

    const response = await api.post("/capitulos-libro/", payload);

    successMessage.value =
      response.data.message || "Capítulo registrado correctamente.";

    // Reset form
    form.value = {
      proyecto: "",
      nombre_capitulo: "",
      nombre_libro: "",
      codigo_isbn: "",
      editorial_compilador: "",
      link_capitulo: "",
      autores: [],
    };
  } catch {
    errorMessage.value = "Error al registrar el capítulo.";
  } finally {
    loading.value = false;
  }
};
</script>


<style src="./CapituloLibroForm.css"></style>