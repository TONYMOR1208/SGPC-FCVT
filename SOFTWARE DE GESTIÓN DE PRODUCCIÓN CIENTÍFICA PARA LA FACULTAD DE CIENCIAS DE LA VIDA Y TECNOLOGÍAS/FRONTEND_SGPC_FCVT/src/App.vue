<template>
  <div id="app">
    <!-- 🔝 Muestra el Navbar en todas las rutas excepto login y registro -->
    <Navbar v-if="showNavbar" />

    <!-- 🚀 Aquí se cargan las vistas -->
    <router-view />
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import Navbar from './components/Navbar.vue'

const route = useRoute()

// Oculta el Navbar en login y registro
const showNavbar = computed(() => !['/login', '/register'].includes(route.path))
</script>

<style>
body {
  margin: 0;
  padding: 0;
  background: #f9fafc;
  font-family: 'Poppins', sans-serif;
}
</style>
