(() => {
  const fieldSelector = ".auth-field, .servicio-form-field, .abonos-field";
  const controlSelector = "input, select, textarea";
  let namePattern;

  try {
    namePattern = new RegExp(
      "^\\p{L}+(?:(?: +|[-'\\u2019])\\p{L}+)*$",
      "u"
    );
  } catch {
    namePattern = /^[A-Za-zÀ-ÖØ-öø-ÿ]+(?:(?: +|[-'’])[A-Za-zÀ-ÖØ-öø-ÿ]+)*$/;
  }

  function getField(control) {
    return control.closest(fieldSelector);
  }

  function getErrorMessage(control) {
    const validity = control.validity;

    if (validity.valueMissing) return "Completa este campo.";
    if (
      control.dataset.validation === "name" &&
      !namePattern.test(control.value.trim())
    ) {
      return "Usa solo letras.";
    }
    if (
      control.dataset.validation === "digits" &&
      !/^[0-9]+$/.test(control.value)
    ) {
      return "Ingresa solo números.";
    }
    if (validity.typeMismatch && control.type === "email") {
      return "Ingresa un correo electrónico válido.";
    }
    if (validity.tooShort) {
      return `Usa al menos ${control.minLength} caracteres.`;
    }
    if (validity.tooLong) {
      return `Usa como máximo ${control.maxLength} caracteres.`;
    }
    if (validity.rangeUnderflow) {
      return `El valor mínimo permitido es ${control.min}.`;
    }
    if (validity.rangeOverflow) {
      return `El valor máximo permitido es ${control.max}.`;
    }
    if (validity.stepMismatch) return "Ingresa un valor válido.";
    if (validity.patternMismatch) return "Revisa el formato de este campo.";
    if (validity.badInput) return "Ingresa un valor válido.";
    if (!validity.valid) return "Revisa este campo.";
    return "";
  }

  function showError(control, message) {
    const field = getField(control);
    if (!field) return;

    const isAuthField = field.classList.contains("auth-field");
    field.classList.add(isAuthField ? "auth-field--invalid" : "has-error");

    let error = field.querySelector("[data-client-error]");
    if (!error) {
      error = document.createElement("span");
      error.className = isAuthField ? "field-error" : "servicio-field-error";
      error.dataset.clientError = "";
      error.setAttribute("role", "alert");
      field.appendChild(error);
    }

    error.textContent = message;
    control.setAttribute("aria-invalid", "true");
  }

  function clearError(control) {
    const field = getField(control);
    if (!field) return;

    const error = field.querySelector("[data-client-error]");
    if (error) error.remove();

    const hasServerError = field.querySelector(
      ".field-error:not([data-client-error]), " +
      ".servicio-field-error:not([data-client-error])"
    );

    if (!hasServerError) {
      field.classList.remove("auth-field--invalid", "has-error");
      control.removeAttribute("aria-invalid");
    }
  }

  document.querySelectorAll("form[data-inline-validation]").forEach(form => {
    form.noValidate = true;

    form.addEventListener("submit", event => {
      form.querySelectorAll("[data-client-error]").forEach(error => error.remove());
      form.querySelectorAll('[aria-invalid="true"]').forEach(control => {
        control.removeAttribute("aria-invalid");
      });

      let firstInvalidControl = null;
      const controls = Array.from(form.querySelectorAll(controlSelector))
        .filter(control => !["hidden", "submit", "button", "reset"].includes(control.type));

      controls.forEach(control => {
        const message = getErrorMessage(control);
        if (message) {
          showError(control, message);
          firstInvalidControl = firstInvalidControl || control;
        }
      });

      const password = form.querySelector('input[name="password"]');
      const confirmation = form.querySelector('input[name="confirmar_password"]');
      if (
        password &&
        confirmation &&
        password.value &&
        confirmation.value &&
        password.value !== confirmation.value
      ) {
        showError(confirmation, "Las contraseñas no coinciden.");
        firstInvalidControl = firstInvalidControl || confirmation;
      }

      if (firstInvalidControl) {
        event.preventDefault();
        firstInvalidControl.focus();
      }
    });

    form.addEventListener("input", event => {
      const control = event.target;
      if (!(control instanceof HTMLInputElement ||
            control instanceof HTMLSelectElement ||
            control instanceof HTMLTextAreaElement)) {
        return;
      }

      const confirmation = form.querySelector('input[name="confirmar_password"]');
      const password = form.querySelector('input[name="password"]');

      if (
        confirmation &&
        password &&
        (control === confirmation || control === password)
      ) {
        if (
          password.value &&
          confirmation.value &&
          password.value !== confirmation.value
        ) {
          showError(confirmation, "Las contraseñas no coinciden.");
          if (control === confirmation) return;
        } else {
          clearError(confirmation);
        }
      }

      if (!getErrorMessage(control)) clearError(control);
    });
  });
})();
