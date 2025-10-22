<template>
  <div class="registro-page">
    <Navbar />

    <div class="registro-content">
      <h1 class="registro-title">Registro de Usuario</h1>
      <p class="breadcrumb"><router-link to="/">Inicio</router-link> / Registro</p>

      <form @submit.prevent="registrarUsuario" class="registro-form">
        <!-- Nombres -->
        <div class="input-group">
          <label for="nombres">Nombres *</label>
          <input
            id="nombres"
            type="text"
            v-model="nombres"
            required
            placeholder="Ingrese sus nombres"
            @input="limpiarError('nombres')"
          />
          <p v-if="errors.nombres" class="error">{{ errors.nombres }}</p>
        </div>

        <!-- Apellidos -->
        <div class="input-group">
          <label for="apellidos">Apellidos *</label>
          <input
            id="apellidos"
            type="text"
            v-model="apellidos"
            required
            placeholder="Ingrese sus apellidos"
            @input="limpiarError('apellidos')"
          />
          <p v-if="errors.apellidos" class="error">{{ errors.apellidos }}</p>
        </div>

        <!-- Identificación -->
        <div class="input-group">
          <label for="identificacion">Identificación *</label>
          <input
            id="identificacion"
            type="text"
            v-model="identificacion"
            required
            placeholder="Cédula o ID institucional"
            @input="limpiarError('identificacion')"
          />
          <p v-if="errors.identificacion" class="error">{{ errors.identificacion }}</p>
        </div>

        <!-- Correo -->
        <div class="input-group">
          <label for="email">Correo electrónico *</label>
          <input
            id="email"
            type="email"
            v-model="email"
            required
            placeholder="ejemplo@correo.com"
            @input="limpiarError('email')"
          />
          <p v-if="errors.email" class="error">{{ errors.email }}</p>
        </div>

        <!-- Contraseña -->
        <div class="input-group">
          <label for="password">Contraseña *</label>
          <div class="password-container">
            <input
              id="password"
              :type="mostrarPassword ? 'text' : 'password'"
              v-model="password"
              required
              placeholder="Mínimo 6 caracteres"
              @input="limpiarError('password')"
            />
            <span class="toggle-password" @click="togglePasswordVisibility">
              {{ mostrarPassword ? '👁️' : '' }}
            </span>
          </div>
          <p v-if="errors.password" class="error">{{ errors.password }}</p>
        </div>

        <button type="submit" class="btn-registrar">Crear cuenta</button>
      </form>

      <!-- Mensajes -->
      <p v-if="success" class="success">{{ success }}</p>
      <p v-if="error" class="error">{{ error }}</p>

      <p class="login-info">
        ¿Ya tienes una cuenta?
        <router-link to="/login">Inicia sesión aquí</router-link>
      </p>
    </div>
  </div>
</template>

<script setup>
import { ref } from "vue";
import axios from "axios";

import { useRouter } from "vue-router";

const router = useRouter();

const nombres = ref("");
const apellidos = ref("");
const identificacion = ref("");
const email = ref("");
const password = ref("");
const mostrarPassword = ref(false);
const errors = ref({});
const success = ref("");
const error = ref("");

const validarCampos = () => {
  errors.value = {};
  if (nombres.value.length < 2) errors.value.nombres = "Ingrese un nombre válido.";
  if (apellidos.value.length < 2) errors.value.apellidos = "Ingrese un apellido válido.";
  if (!email.value.includes("@")) errors.value.email = "Correo electrónico no válido.";
  if (identificacion.value.length < 5)
    errors.value.identificacion = "La identificación es demasiado corta.";
  if (!password.value.match(/^(?=.*[A-Za-z])(?=.*\d)[A-Za-z\d@$!%*?&]{6,}$/))
    errors.value.password =
      "La contraseña debe tener al menos 6 caracteres, incluir letras y números.";
};

const limpiarError = (campo) => {
  delete errors.value[campo];
};

const togglePasswordVisibility = () => {
  mostrarPassword.value = !mostrarPassword.value;
};

const limpiarFormulario = () => {
  nombres.value = "";
  apellidos.value = "";
  identificacion.value = "";
  email.value = "";
  password.value = "";
};

const registrarUsuario = async () => {
  validarCampos();
  if (Object.keys(errors.value).length > 0) return;

  try {
    const response = await axios.post("http://127.0.0.1:8000/api/auth/register/", {
      nombres: nombres.value,
      apellidos: apellidos.value,
      identificacion: identificacion.value,
      email: email.value,
      password: password.value,
    });

    success.value = response.data.message || "Usuario registrado correctamente.";
    error.value = "";
    limpiarFormulario();

    localStorage.setItem("access", response.data.tokens.access);
    localStorage.setItem("refresh", response.data.tokens.refresh);

    setTimeout(() => router.push("/login"), 2000);
  } catch (err) {
    error.value =
      err.response?.data?.detail ||
      err.response?.data?.email?.[0] ||
      err.response?.data?.password?.[0] ||
      "Error en el registro. Intenta nuevamente.";
    success.value = "";
  }
};
</script>
<style src="./RegistroUsuario.css"></style>