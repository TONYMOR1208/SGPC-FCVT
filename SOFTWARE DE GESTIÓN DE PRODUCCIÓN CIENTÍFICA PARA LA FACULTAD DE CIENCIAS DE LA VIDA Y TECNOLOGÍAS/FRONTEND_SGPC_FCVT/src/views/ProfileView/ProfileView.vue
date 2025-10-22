<template>
  <div class="perfil-container">
    <Navbar />

    <div v-if="loading" class="perfil-loading">
      Cargando perfil...
    </div>

    <div v-else-if="user" class="perfil-grid">
      <!-- Sidebar izquierdo -->
      <aside class="perfil-sidebar">
        <img v-if="user.avatar_url" :src="user.avatar_url" alt="Avatar" class="perfil-avatar"/>
        <h3>{{ user.nombres }} {{ user.apellidos }}</h3>
        <p class="rol">{{ user.rol }}</p>
        <p><strong>Carrera:</strong> {{ user.carrera || 'No asignada' }}</p>
        <button class="btn-logout" @click="cerrarSesion">Cerrar sesión</button>
      </aside>

      <!-- Contenido principal -->
      <main class="perfil-main">
        <div class="perfil-seccion">
          <h4>Información académica</h4>
          <p><strong>Identificación:</strong> {{ user.identificacion || 'N/A' }}</p>
          <p><strong>Fecha de registro:</strong> {{ formatFecha(user.fecha_registro) }}</p>
        </div>

        <div class="perfil-seccion">
          <h4>Actividad reciente</h4>
          <p>POR DEFINIR</p>
        </div>
      </main>
    </div>

    <div v-else class="perfil-error">
      No se pudo cargar el perfil. Por favor, inicia sesión.
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import api from "../../api/axios";



const router = useRouter();
const user = ref(null);
const loading = ref(true);

const formatFecha = (fecha) => {
  if (!fecha) return 'N/A';
  return new Date(fecha).toLocaleDateString();
};

const cerrarSesion = () => {
  localStorage.removeItem('access_token');
  localStorage.removeItem('refresh_token');
  router.replace('/login');
};

onMounted(async () => {
  const token = localStorage.getItem('access_token');
  if (!token) {
    router.replace('/login');
    return;
  }
  try {
    const response = await api.get('/auth/profile/');
    user.value = response.data;
    localStorage.setItem('nombres', response.data.nombres);
    localStorage.setItem('rol', response.data.rol);
  } catch (err) {
    console.error(err.response?.data || err);
    user.value = null;
  } finally {
    loading.value = false;
  }
});
</script>
<style src="./ProfileView.css"></style>
