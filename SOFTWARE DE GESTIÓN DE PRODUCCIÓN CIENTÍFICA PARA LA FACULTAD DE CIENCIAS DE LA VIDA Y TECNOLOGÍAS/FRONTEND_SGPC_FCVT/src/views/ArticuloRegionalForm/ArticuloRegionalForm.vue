<template>
  <div class="articulo-container">
    <Navbar />

    <div class="card">
      <h2 class="title">📰 Registro de Artículo Regional</h2>

      <form @submit.prevent="registrarArticuloRegional" class="form-articulo">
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

        <!-- Nombre del artículo -->
        <div class="input-group">
          <label for="nombre_articulo">Nombre del artículo *</label>
          <input
            type="text"
            v-model="form.nombre_articulo"
            id="nombre_articulo"
            placeholder="Ingrese el nombre del artículo"
            required
          />
        </div>

        <!-- Base de datos -->
        <div class="input-group">
          <label for="base_datos_indexada">Base de datos / Indexación *</label>
          <input
            type="text"
            v-model="form.base_datos_indexada"
            id="base_datos_indexada"
            placeholder="Ej: Latindex, Redalyc..."
            required
          />
        </div>

        <!-- ISSN -->
        <div class="input-group">
          <label for="codigo_issn">Código ISSN</label>
          <input type="text" v-model="form.codigo_issn" id="codigo_issn" placeholder="Opcional" />
        </div>

        <!-- Revista -->
        <div class="input-group">
          <label for="nombre_revista">Nombre de la revista</label>
          <input
            type="text"
            v-model="form.nombre_revista"
            id="nombre_revista"
            placeholder="Ingrese el nombre de la revista"
          />
        </div>

        <!-- Número de revista -->
        <div class="input-group">
          <label for="numero_revista">Número de la revista</label>
          <input
            type="text"
            v-model="form.numero_revista"
            id="numero_revista"
            placeholder="Ej: Vol. 10, No. 2"
          />
        </div>

        <!-- Link publicación -->
        <div class="input-group">
          <label for="link_publicacion">Link del artículo</label>
          <input type="url" v-model="form.link_publicacion" id="link_publicacion" placeholder="https://..." />
        </div>

        <!-- Link revista -->
        <div class="input-group">
          <label for="link_revista">Link de la revista</label>
          <input type="url" v-model="form.link_revista" id="link_revista" placeholder="https://revista.com/..." />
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

        <button type="submit" class="btn-submit" :disabled="loading">
          {{ loading ? "Registrando..." : "Registrar Artículo Regional" }}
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
import { ref, onMounted, computed } from "vue";
import api from "../../api/axios";


const esAdmin = localStorage.getItem("rol") === "administrador";

// Formulario principal
const form = ref({
  carrera: "",
  proyecto: "",
  nombre_articulo: "",
  base_datos_indexada: "",
  codigo_issn: "",
  nombre_revista: "",
  numero_revista: "",
  link_publicacion: "",
  link_revista: "",
  autores: [],
});

// Listas de datos
const carreras = ref([]);
const proyectos = ref([]);
const autores = ref([]);

// Modales
const mostrarModalAutores = ref(false);
const busquedaAutor = ref("");
const mostrarModalProyecto = ref(false);
const nuevoProyecto = ref("");

// Filtrado autores y proyectos
const autoresFiltrados = computed(() => {
  const term = busquedaAutor.value.toLowerCase();
  return autores.value.filter(
    (a) =>
      a.nombre_completo.toLowerCase().includes(term) ||
      a.identificacion.toLowerCase().includes(term)
  );
});

const proyectosFiltrados = computed(() =>
  proyectos.value.filter((p) => p.activo && p.carrera === form.value.carrera)
);

// Mensajes y loading
const successMessage = ref("");
const errorMessage = ref("");
const loading = ref(false);

// Funciones modales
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

const abrirModalProyecto = () => (mostrarModalProyecto.value = true);
const cerrarModalProyecto = () => (mostrarModalProyecto.value = false);

const guardarProyecto = async () => {
  if (!nuevoProyecto.value || !form.value.carrera) {
    alert("Debe ingresar un nombre y seleccionar una carrera.");
    return;
  }
  try {
    await api.post("/proyectos/", { nombre: nuevoProyecto.value, carrera: form.value.carrera });
    cerrarModalProyecto();
    nuevoProyecto.value = "";
    const res = await api.get("/proyectos/");
    proyectos.value = res.data;
  } catch {
    alert("Error al registrar proyecto.");
  }
};

// Carga inicial
onMounted(async () => {
  try {
    const [resCarreras, resProyectos, resAutores] = await Promise.all([
      api.get("/carreras/"),
      api.get("/proyectos/"),
      api.get("/autores/"),
    ]);
    carreras.value = resCarreras.data;
    proyectos.value = resProyectos.data;
    autores.value = resAutores.data;
  } catch {
    errorMessage.value = "No se pudieron cargar los datos.";
  }
});

// Registrar artículo regional
const registrarArticuloRegional = async () => {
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
    await api.post("/articulos-regionales/", payload);
    successMessage.value = "Artículo Regional registrado correctamente.";
    // Limpiar formulario
    form.value = {
      carrera: "",
      proyecto: "",
      nombre_articulo: "",
      base_datos_indexada: "",
      codigo_issn: "",
      nombre_revista: "",
      numero_revista: "",
      link_publicacion: "",
      link_revista: "",
      autores: [],
    };
  } catch {
    errorMessage.value = "Error al registrar artículo regional.";
  } finally {
    loading.value = false;
  }
};
</script>

<style src="./ArticuloRegionalForm.css"></style>