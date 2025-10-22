<template>
  <div class="login-container">
    <Navbar />

    <div class="login-card">
      <h2 class="login-title">Iniciar Sesión</h2>
      <p class="login-subtitle">Acceda con su correo institucional</p>

      <form @submit.prevent="login" class="login-form">
        <!-- Email -->
        <div class="input-group">
          <label for="email">Correo institucional *</label>
          <input
            v-model="email"
            id="email"
            type="email"
            placeholder="correo@uleam.edu.ec"
            required
            class="input-field"
            @input="clearError('email')"
          />
          <p v-if="errors.email" class="error-msg">{{ errors.email }}</p>
        </div>

        <!-- Contraseña -->
        <div class="input-group">
          <label for="password">Contraseña *</label>
          <div class="password-container">
            <input
              v-model="password"
              id="password"
              :type="passwordVisible ? 'text' : 'password'"
              placeholder="Contraseña"
              required
              class="input-field"
              @input="clearError('password')"
            />
            <span class="toggle-password" @click="togglePasswordVisibility">
              {{ passwordVisible ? '👁️' : '' }}
            </span>
          </div>
          <p v-if="error && !errors.password" class="error-msg">{{ error }}</p>
        </div>

        <button type="submit" class="btn btn-login">Iniciar sesión</button>

        <p class="register-redirect">
          ¿No tiene una cuenta?
          <button class="link-register" @click="goToRegister">
            Regístrese aquí
          </button>
        </p>
      </form>
    </div>
  </div>
</template>

<script setup>

import { ref } from "vue";
import { useRouter } from "vue-router";
import api from "../../api/axios";


const router = useRouter();

const email = ref("");
const password = ref("");
const passwordVisible = ref(false);
const errors = ref({});
const error = ref("");

// Validación de campos
const validateFields = () => {
  errors.value = {};

  if (!email.value.trim()) {
    errors.value.email = "El correo institucional es obligatorio.";
  } else if (!/^[a-zA-Z0-9._%+-]+@uleam\.edu\.ec$/.test(email.value)) {
    errors.value.email = "Debe ser un correo institucional válido.";
  }

  if (!password.value.trim()) {
    errors.value.password = "La contraseña es obligatoria.";
  } else if (password.value.length < 6) {
    errors.value.password = "La contraseña debe tener al menos 6 caracteres.";
  }
};

// Limpia error de un campo
const clearError = (field) => {
  delete errors.value[field];
  error.value = "";
};

// Alterna visibilidad de contraseña
const togglePasswordVisibility = () => {
  passwordVisible.value = !passwordVisible.value;
};

// Redirige a registro
const goToRegister = () => {
  router.push("/register");
};

// Login
const login = async () => {
  validateFields();
  if (Object.keys(errors.value).length > 0) return;

  try {
    const response = await api.post("/auth/login/", {
      email: email.value,
      password: password.value,
    });

    // Guardar tokens y datos de usuario en localStorage
    const token = response.data.tokens.access;
    const refreshToken = response.data.tokens.refresh;
    const rolUsuario = response.data.user.rol;
    const nombresUsuario = response.data.user.nombres;

    localStorage.setItem("access_token", token);
    localStorage.setItem("refresh_token", refreshToken);
    localStorage.setItem("rol", rolUsuario);
    localStorage.setItem("nombres", nombresUsuario);

    // Redirigir a home
    router.replace("/home");
  } catch (err) {
    console.log(err.response?.data);
    error.value =
      err.response?.data?.detail || "Credenciales inválidas. Intenta de nuevo.";
  }
};
</script>
<style src="./LoginView.css"></style>