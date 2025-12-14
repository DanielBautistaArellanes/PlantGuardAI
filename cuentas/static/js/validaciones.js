document.addEventListener("DOMContentLoaded", () => {
  const forms = document.querySelectorAll("form.needs-validation");

  forms.forEach((form) => {
    form.addEventListener("submit", (event) => {
      let valido = true;

      // Usuario
      const username = form.querySelector("[name='username']");
      if (!username.value.trim()) {
        mostrarError(username, "El usuario no puede estar vacío.");
        valido = false;
      } else {
        limpiarError(username);
      }

      // Nombre
      const nombre = form.querySelector("[name='nombre']");
      if (!/^[A-Za-zÁÉÍÓÚáéíóúÑñ\s]+$/.test(nombre.value.trim())) {
        mostrarError(nombre, "El nombre solo debe contener letras.");
        valido = false;
      } else {
        limpiarError(nombre);
      }

      // Apellidos
      ["apellidoP", "apellidoM"].forEach((campo) => {
        const input = form.querySelector(`[name='${campo}']`);
        if (!/^[A-Za-zÁÉÍÓÚáéíóúÑñ\s]+$/.test(input.value.trim())) {
          mostrarError(input, "Este campo solo debe contener letras.");
          valido = false;
        } else {
          limpiarError(input);
        }
      });

      // Teléfono
      const numero = form.querySelector("[name='numero']");
      if (!/^\d{10,12}$/.test(numero.value.trim())) {
        mostrarError(numero, "El teléfono debe tener entre 10 y 12 dígitos.");
        valido = false;
      } else {
        limpiarError(numero);
      }

      // Correo
      const correo = form.querySelector("[name='correo']");
      const regexCorreo = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
      if (!regexCorreo.test(correo.value.trim())) {
        mostrarError(correo, "El correo no es válido.");
        valido = false;
      } else {
        limpiarError(correo);
      }

      // Contraseña
      const password = form.querySelector("[name='password']");
      if (password.value.trim().length < 6) {
        mostrarError(password, "La contraseña debe tener al menos 6 caracteres.");
        valido = false;
      } else {
        limpiarError(password);
      }

      // Si hay algún error → no enviar
      if (!valido) {
        event.preventDefault();
        event.stopPropagation();
      }
    });
  });
});

// Helpers para mostrar/limpiar errores
function mostrarError(input, mensaje) {
  let errorDiv = input.parentNode.querySelector(".invalid-feedback");
  if (!errorDiv) {
    errorDiv = document.createElement("div");
    errorDiv.className = "invalid-feedback d-block";
    input.parentNode.appendChild(errorDiv);
  }
  errorDiv.textContent = mensaje;
  input.classList.add("is-invalid");
}

function limpiarError(input) {
  let errorDiv = input.parentNode.querySelector(".invalid-feedback");
  if (errorDiv) {
    errorDiv.remove();
  }
  input.classList.remove("is-invalid");
}
