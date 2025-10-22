<template>
  <div class="libro-container">
    <Navbar />

    <div class="card">
      <h2 class="title">📚 Registro de Libro</h2>

      <form @submit.prevent="registrarLibro" class="form-libro">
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
              <option v-for="p in proyectosFiltrados" :key="p.id" :value="p.id">
                {{ p.nombre }}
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

        <!-- Fecha de publicación -->
        <div class="input-group">
          <label for="fecha">Fecha de publicación *</label>
          <input type="date" v-model="form.fecha_publicacion" id="fecha" required />
        </div>

        <!-- Extensión -->
        <div class="input-group">
          <label for="extension">Extensión *</label>
          <select v-model="form.extension" id="extension" required>
            <option value="" disabled>Seleccione una extensión</option>
            <option value="local">Local</option>
            <option value="nacional">Nacional</option>
            <option value="internacional">Internacional</option>
          </select>
        </div>

        <!-- Nombre del libro -->
        <div class="input-group">
          <label for="nombre_libro">Nombre del Libro *</label>
          <input
            type="text"
            v-model="form.nombre_libro"
            id="nombre_libro"
            required
            placeholder="Título completo del libro"
          />
        </div>

        <!-- Código ISBN -->
        <div class="input-group">
          <label for="codigo_isbn">Código ISBN</label>
          <input type="text" v-model="form.codigo_isbn" id="codigo_isbn" placeholder="Opcional" />
        </div>

        <!-- Editorial / Compilador -->
        <div class="input-group">
          <label for="editorial_compilador">Editorial / Compilador</label>
          <input type="text" v-model="form.editorial_compilador" id="editorial_compilador" />
        </div>

        <!-- Revisor por pares -->
        <div class="input-group">
          <label for="revisor_par_arbitraje">Revisor por arbitraje</label>
          <input type="text" v-model="form.revisor_par_arbitraje" id="revisor_par_arbitraje" />
        </div>

        <!-- Link del libro -->
        <div class="input-group">
          <label for="link_libro">Link del libro</label>
          <input type="url" v-model="form.link_libro" id="link_libro" placeholder="https://..." />
        </div>

        <!-- Autores -->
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
            <span>{{ autor.nombre_completo }} - {{ autor.tipo_participacion }}</span>
            <button type="button" @click="eliminarAutor(index)">✖</button>
          </div>
        </div>

        <!-- Botón Registrar -->
        <button type="submit" class="btn-submit" :disabled="loading">
          {{ loading ? "Registrando..." : "Registrar Libro" }}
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


// ✅ Rol admin
const esAdmin = localStorage.getItem("rol") === "administrador";

// -----------------------------------------------------
// 🧾 FORMULARIO PRINCIPAL
// -----------------------------------------------------
const form = ref({
  carrera: "",
  proyecto: "",
  area: "",
  subarea: "",
  fecha_publicacion: "",
  extension: "",
  nombre_libro: "",
  codigo_isbn: "",
  editorial_compilador: "",
  revisor_par_arbitraje: "",
  link_libro: "",
  autores: [],
});

// -----------------------------------------------------
// 📋 LISTAS DE DATOS
// -----------------------------------------------------
const carreras = ref([]);
const proyectos = ref([]);
const paises = ref([]); // opcional si quieres filtrar por país
const autores = ref([]);
const areas = ref([]);
const subareas = ref([]);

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
  proyectos.value.filter((p) => p.activo && p.carrera === form.value.carrera)
);

const abrirModalProyecto = () => (mostrarModalProyecto.value = true);
const cerrarModalProyecto = () => (mostrarModalProyecto.value = false);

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
    const [resCarreras, resProyectos, resAutores, resAreas, resSubareas] =
      await Promise.all([
        api.get("/carreras/"),
        api.get("/proyectos/"),
        api.get("/autores/"),
        api.get("/areas/"),
        api.get("/subareas/"),
      ]);

    carreras.value = resCarreras.data;
    proyectos.value = resProyectos.data;
    autores.value = resAutores.data;
    areas.value = resAreas.data;
    subareas.value = resSubareas.data;
  } catch {
    errorMessage.value = "No se pudieron cargar los datos.";
  }
});

// -----------------------------------------------------
// 🧾 REGISTRO DE LIBRO
// -----------------------------------------------------
const registrarLibro = async () => {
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

    const response = await api.post("/libros/registrar/", payload);

    successMessage.value =
      response.data.message || "Libro registrado correctamente.";

    form.value = {
      carrera: "",
      proyecto: "",
      area: "",
      subarea: "",
      fecha_publicacion: "",
      extension: "",
      nombre_libro: "",
      codigo_isbn: "",
      editorial_compilador: "",
      revisor_par_arbitraje: "",
      link_libro: "",
      autores: [],
    };
  } catch {
    errorMessage.value = "Error al registrar el libro.";
  } finally {
    loading.value = false;
  }
};
</script>
<style src="./LibroForm.css"></style>


