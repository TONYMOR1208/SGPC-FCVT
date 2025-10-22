import axios from 'axios';

// 🔹 Base URL corregida para incluir /api
const api = axios.create({
  baseURL: 'http://localhost:8000/api', // ahora apunta al prefijo global de Django
  headers: { 'Content-Type': 'application/json' },
});

// Interceptor para agregar token automáticamente
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// Interceptor para manejar errores globales (ej. token expirado)
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      // Si el token expiró o es inválido, limpiar localStorage
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
      localStorage.removeItem('rol');
      localStorage.removeItem('nombres');
      window.location.href = '/login'; // redirige al login
    }
    return Promise.reject(error);
  }
);

export default api;
