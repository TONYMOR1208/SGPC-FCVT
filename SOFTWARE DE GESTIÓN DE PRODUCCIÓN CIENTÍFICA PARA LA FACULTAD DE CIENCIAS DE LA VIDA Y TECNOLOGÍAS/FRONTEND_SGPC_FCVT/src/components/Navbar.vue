<template>
  <nav class="navbar">
    <h1 class="navbar-logo" @click="$router.push('/')">
      <span class="logo-highlight">SGPC</span> FCVT
    </h1>

    <div class="navbar-links">
      <template v-if="!isAuthenticated">
        <button @click="$router.push('/login')" class="btn-link">🔐 Iniciar Sesión</button>
        <button @click="$router.push('/register')" class="btn-register">📝 Registro</button>
      </template>

      <template v-else>
        <span class="welcome">👋 {{ userName }}</span>
        <button @click="goProfile" class="btn-link">👤 Perfil</button>
        <button @click="logout" class="btn-link">🚪 Cerrar sesión</button>
      </template>
    </div>
  </nav>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import api from '../api/axios';

const router = useRouter();
const isAuthenticated = ref(!!localStorage.getItem('access_token'));
const userName = ref(localStorage.getItem('nombres') || '');

onMounted(async () => {
  const token = localStorage.getItem('access_token');
  if (!token) return;

  try {
    const response = await api.get('auth/profile/');
    isAuthenticated.value = true;
    userName.value = response.data.nombres;
    localStorage.setItem('nombres', response.data.nombres);
  } catch {
    isAuthenticated.value = false;
  }
});

const logout = () => {
  localStorage.removeItem('access_token');
  localStorage.removeItem('refresh_token');
  localStorage.removeItem('rol');
  localStorage.removeItem('nombres');
  isAuthenticated.value = false;
  router.push('/login');
};

const goProfile = () => {
  router.push('/profile');
};
</script>

<style scoped>
@import url("https://fonts.googleapis.com/css2?family=Poppins:wght@600;700&display=swap");

.navbar {
  position: sticky;
  top: 0;
  z-index: 100;
  width: 100%;
  display: flex;
  justify-content: space-between; /* logo izquierda / botones derecha */
  align-items: center;
  padding: 1rem 2rem;
  background: linear-gradient(135deg, #6a11cb, #2575fc, #43cea2);
  color: #fff;
  font-family: "Poppins", sans-serif;
  border-radius: 0;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.12);
  backdrop-filter: blur(8px) saturate(150%);
  background-size: 200% 200%;
  animation: gradientFlow 12s ease infinite, fadeInNav 0.8s ease-out;
}

@keyframes fadeInNav {
  from { opacity: 0; transform: translateY(-20px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes gradientFlow {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}

.navbar-logo {
  font-size: 1.8rem;
  font-weight: 700;
  cursor: pointer;
  letter-spacing: 1px;
  transition: all 0.4s ease;
}

.logo-highlight {
  background: linear-gradient(90deg, #ff8c00, #ffb703, #ffd166);
  background-clip: text;
  -webkit-background-clip: text;
  color: transparent;
  -webkit-text-fill-color: transparent;
}

.navbar-logo:hover {
  transform: scale(1.05);
  text-shadow: 0 0 12px rgba(255, 255, 255, 0.45);
}

.navbar-links {
  display: flex;
  align-items: center;
  gap: 1rem;
  margin-right: 3cm; /* 👈 se separa del borde derecho 3 centímetros */
}

.btn-link,
.btn-register {
  padding: 0.55rem 1.2rem;
  border-radius: 9999px;
  font-weight: 600;
  border: none;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  gap: 0.3rem;
}

.btn-link {
  background: rgba(255, 255, 255, 0.15);
  color: #fff;
  border: 1px solid rgba(255, 255, 255, 0.25);
}
.btn-link:hover {
  background: rgba(255, 255, 255, 0.3);
  box-shadow: 0 0 12px rgba(255, 255, 255, 0.25);
  transform: translateY(-3px);
}

.btn-register {
  background: linear-gradient(135deg, #ffb703, #ffd166);
  color: #1a1a2e;
  font-weight: 700;
}
.btn-register:hover {
  background: linear-gradient(135deg, #ffe17a, #ffb703);
  box-shadow: 0 0 15px rgba(255, 215, 0, 0.6);
  transform: translateY(-3px);
}

@media (max-width: 768px) {
  .navbar {
    flex-direction: column;
    gap: 0.8rem;
    text-align: center;
    padding: 1rem 1.5rem;
  }

  .navbar-links {
    flex-wrap: wrap;
    justify-content: center;
    gap: 0.7rem;
    margin-right: 0; /* sin margen extra en pantallas pequeñas */
  }

  .navbar-logo {
    font-size: 1.6rem;
  }

  .btn-link,
  .btn-register {
    font-size: 0.9rem;
    padding: 0.5rem 1rem;
  }
}
</style>
