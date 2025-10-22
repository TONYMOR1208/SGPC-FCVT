<template>
  <div class="home-container">
    <Navbar />

    <div class="home-header">
      <h1>Panel Principal del SGPC FCVT</h1>
      <p>
        Bienvenido, <strong>{{ userName }}</strong> 👋
        <span v-if="rol === 'admin'" class="role admin">(Administrador)</span>
        <span v-else-if="rol === 'docente'" class="role profesor">(Docente)</span>
      </p>
    </div>

    <div class="dashboard-grid">
      <!-- Card de Tipos de Publicación -->
      <div class="dashboard-card" @click="goTipos">
        <div class="card-icon">📚</div>
        <h3>Tipos de Publicación</h3>
        <p>CLICK AQUÍ</p>
      </div>

<!--
  Card de Mis Proyectos
  <div class="dashboard-card">
    <div class="card-icon">📝</div>
    <h3>Mis Proyectos</h3>
    <p>Visualiza y gestiona tus proyectos activos.</p>
  </div>

  Card de Calendario
  <div class="dashboard-card">
    <div class="card-icon">📅</div>
    <h3>Calendario</h3>
    <p>Consulta fechas importantes y eventos próximos.</p>
  </div>

  Card de Notificaciones
  <div class="dashboard-card">
    <div class="card-icon">🔔</div>
    <h3>Notificaciones</h3>
    <p>Revisa avisos y mensajes pendientes.</p>
  </div>
-->

    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';

const router = useRouter();
const userName = ref('Usuario');
const rol = ref('');

onMounted(() => {
  const token = localStorage.getItem('access_token');
  if (!token) {
    router.replace('/login');
    return;
  }

  const storedName = localStorage.getItem('nombres');
  const storedRol = localStorage.getItem('rol');
  userName.value = storedName || 'Usuario';
  rol.value = storedRol || '';
});

const goTipos = () => {
  router.push('/tipos-publicacion');
};
</script>

<style src="./HomeView.css"></style>