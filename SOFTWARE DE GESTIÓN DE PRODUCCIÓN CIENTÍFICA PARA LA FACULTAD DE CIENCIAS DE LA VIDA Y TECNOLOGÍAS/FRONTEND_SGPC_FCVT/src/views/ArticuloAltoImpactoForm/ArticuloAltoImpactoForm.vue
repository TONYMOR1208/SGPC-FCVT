<template>
  <div class="articulo-container">
    <Navbar />

    <div class="card">
      <h2 class="title">📄 Registro de Artículo de Alto Impacto</h2>

      <form @submit.prevent="registrarArticuloAltoImpacto" class="form-articulo">
        <!-- Proyecto -->
        <div class="input-group">
          <label for="proyecto">Proyecto asociado *</label>
          <div class="project-select-row">
            <select v-model="form.proyecto" id="proyecto" required>
              <option disabled value="">Seleccione un proyecto</option>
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

        <!-- Tipo de publicación -->
        <div class="input-group">
          <label>Tipo de publicación</label>
          <input type="text" value="Artículo de alto impacto" disabled class="input-disabled" />
        </div>

        <!-- Nombre artículo -->
        <div class="input-group">
          <label for="nombre_articulo">Nombre del artículo *</label>
          <input
            v-model="form.nombre_articulo"
            type="text"
            id="nombre_articulo"
            placeholder="Ingrese el nombre del artículo"
            required
          />
        </div>

        <!-- Base de datos indexada -->
        <div class="input-group">
          <label for="base_datos_indexada">Base de datos indexada *</label>
          <input
            v-model="form.base_datos_indexada"
            type="text"
            id="base_datos_indexada"
            placeholder="Ej: Scopus, WoS..."
            required
          />
        </div>

        <!-- DOI -->
        <div class="input-group">
          <label for="codigo_doi">DOI</label>
          <input v-model="form.codigo_doi" type="text" id="codigo_doi" placeholder="Ej: 10.1234/example.doi" />
        </div>

        <!-- ISSN -->
        <div class="input-group">
          <label for="codigo_issn">ISSN</label>
          <input v-model="form.codigo_issn" type="text" id="codigo_issn" placeholder="Ej: 2345-6789" />
        </div>

        <!-- Revista -->
        <div class="input-group">
          <label for="nombre_revista">Nombre de la revista</label>
          <input v-model="form.nombre_revista" type="text" id="nombre_revista" placeholder="Ingrese el nombre de la revista" />
        </div>

        <!-- Número de revista -->
        <div class="input-group">
          <label for="numero_revista">Número de la revista</label>
          <input v-model="form.numero_revista" type="text" id="numero_revista" placeholder="Ej: Vol. 25, No. 3" />
        </div>

        <!-- Link publicación -->
        <div class="input-group">
          <label for="link_publicacion">Link de la publicación</label>
          <input v-model="form.link_publicacion" type="url" id="link_publicacion" placeholder="https://..." />
        </div>

        <!-- Factor de impacto -->
        <div class="input-group">
          <label for="factor_impacto">Factor de Impacto</label>
          <input v-model="form.factor_impacto" type="text" id="factor_impacto" placeholder="Ej: 3.25" />
        </div>

        <!-- Cuartil -->
        <div class="input-group">
          <label for="cuartil">Cuartil</label>
          <input v-model="form.cuartil" type="text" id="cuartil" placeholder="Ej: Q1, Q2, Q3, Q4" />
        </div>

        <!-- SJR -->
        <div class="input-group">
          <label for="sjr">SJR</label>
          <input v-model="form.sjr" type="text" id="sjr" placeholder="Ej: 0.789" />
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

        <!-- Botón enviar -->
        <button type="submit" class="btn-submit" :disabled="loading">
          {{ loading ? "Registrando..." : "Registrar Artículo" }}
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
          placeholder="Buscar por nombre o identificación"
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


// ✅ Rol admin desde localStorage
const esAdmin = localStorage.getItem("rol") === "administrador";

// -----------------------------------------------------
// 🧾 FORMULARIO PRINCIPAL
// -----------------------------------------------------
const form = ref({
  proyecto: "",
  nombre_articulo: "",
  base_datos_indexada: "",
  codigo_doi: "",
  codigo_issn: "",
  nombre_revista: "",
  numero_revista: "",
  link_publicacion: "",
  factor_impacto: "",
  cuartil: "",
  sjr: "",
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
// 🧾 REGISTRO DE ARTÍCULO ALTO IMPACTO
// -----------------------------------------------------
const registrarArticuloAltoImpacto = async () => {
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
      tipo: "Artículo de alto impacto",
    };

    const res = await api.post("/articulos-alto-impacto/", payload);

    successMessage.value = res.data.message || "Artículo registrado correctamente.";

    // Reset form
    form.value = {
      proyecto: "",
      nombre_articulo: "",
      base_datos_indexada: "",
      codigo_doi: "",
      codigo_issn: "",
      nombre_revista: "",
      numero_revista: "",
      link_publicacion: "",
      factor_impacto: "",
      cuartil: "",
      sjr: "",
      autores: [],
    };
  } catch (error) {
    console.error(error);
    errorMessage.value = "Error al registrar el artículo. Revise los campos.";
  } finally {
    loading.value = false;
  }
};
</script>

  <style src="./ArticuloAltoImpactoForm.css"></style>

