import React, { FormEvent, useState } from 'react';
import { Link, Navigate, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';

interface LocationState {
  from?: { pathname?: string };
}

// Validación local que refleja las reglas del backend (UserCreate en
// app/models/user.py): usuario 3–50 caracteres con letras/dígitos/guiones
// (el modelo User además lo normaliza a minúsculas), nombre 2–100, y
// contraseña de 8–100 con al menos una mayúscula, una minúscula y un dígito.
const USERNAME_PATTERN = /^[a-zA-Z0-9_-]+$/;
const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

interface RegisterForm {
  fullName: string;
  email: string;
  username: string;
  institution: string;
  password: string;
  confirmPassword: string;
}

const INITIAL_FORM: RegisterForm = {
  fullName: '',
  email: '',
  username: '',
  institution: '',
  password: '',
  confirmPassword: '',
};

/**
 * Página de registro (POST /auth/register). El backend crea el usuario pero
 * NO devuelve tokens: useAuth inicia sesión automáticamente después de
 * registrar para dejar la sesión lista.
 */
const RegisterPage: React.FC = () => {
  const { register, isAuthenticated, isRegistering, registerError } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const from = (location.state as LocationState | null)?.from?.pathname ?? '/';

  const [form, setForm] = useState<RegisterForm>(INITIAL_FORM);
  const [fieldErrors, setFieldErrors] = useState<Partial<Record<keyof RegisterForm, string>>>({});

  if (isAuthenticated) {
    return <Navigate to={from} replace />;
  }

  const updateField =
    (field: keyof RegisterForm) => (event: React.ChangeEvent<HTMLInputElement>) => {
      const { value } = event.target;
      setForm((prev) => ({ ...prev, [field]: value }));
      // Al escribir, se limpia el error de ese campo para no bloquear al usuario.
      setFieldErrors((prev) => {
        if (!prev[field]) return prev;
        const next = { ...prev };
        delete next[field];
        return next;
      });
    };

  const validate = (): boolean => {
    const errors: Partial<Record<keyof RegisterForm, string>> = {};

    const fullName = form.fullName.trim();
    if (fullName.length < 2 || fullName.length > 100) {
      errors.fullName = 'El nombre completo debe tener entre 2 y 100 caracteres.';
    }

    if (!EMAIL_PATTERN.test(form.email.trim())) {
      errors.email = 'Ingresa un correo electrónico válido.';
    }

    const username = form.username.trim();
    if (username.length < 3 || username.length > 50) {
      errors.username = 'El usuario debe tener entre 3 y 50 caracteres.';
    } else if (!USERNAME_PATTERN.test(username)) {
      errors.username =
        'El usuario solo puede contener letras, dígitos, guiones y guiones bajos.';
    }

    const password = form.password;
    const passwordIssues: string[] = [];
    if (password.length < 8 || password.length > 100) {
      passwordIssues.push('tener entre 8 y 100 caracteres');
    }
    if (!/[A-Z]/.test(password)) passwordIssues.push('incluir al menos una mayúscula');
    if (!/[a-z]/.test(password)) passwordIssues.push('incluir al menos una minúscula');
    if (!/\d/.test(password)) passwordIssues.push('incluir al menos un dígito');
    if (passwordIssues.length > 0) {
      errors.password = `La contraseña debe ${passwordIssues.join(', ')}.`;
    } else if (password !== form.confirmPassword) {
      errors.confirmPassword = 'Las contraseñas no coinciden.';
    }

    setFieldErrors(errors);
    return Object.keys(errors).length === 0;
  };

  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!validate()) return;

    const institution = form.institution.trim();
    register(
      {
        email: form.email.trim(),
        username: form.username.trim(),
        full_name: form.fullName.trim(),
        password: form.password,
        ...(institution ? { institution } : {}),
      },
      {
        onSuccess: () => {
          navigate(from, { replace: true });
        },
      }
    );
  };

  const fieldClass =
    'w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500 dark:bg-gray-800 dark:text-gray-100';
  const errorClass = 'mt-1 text-sm text-red-600 dark:text-red-400';
  const labelClass = 'block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2';

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-950 flex items-center justify-center p-6">
      <div className="w-full max-w-md">
        {/* Encabezado */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-12 h-12 bg-primary-600 rounded-lg mb-4">
            <span className="text-white font-bold text-lg">PC</span>
          </div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-gray-100">Crear Cuenta</h1>
          <p className="text-gray-600 dark:text-gray-400 mt-1">
            Regístrate para planificar tus clases con enfoque DUA.
          </p>
        </div>

        <div className="bg-white dark:bg-gray-900 rounded-lg shadow-sm border border-gray-200 dark:border-gray-800 p-8">
          {/* Error del backend (p. ej. 400 "Email already registered") */}
          {registerError && (
            <div
              className="mb-4 p-3 bg-red-50 dark:bg-red-900/30 border border-red-200 dark:border-red-800 rounded-lg text-sm text-red-700 dark:text-red-400"
              role="alert"
            >
              {registerError.message}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4" noValidate>
            <div>
              <label htmlFor="full_name" className={labelClass}>
                Nombre completo
              </label>
              <input
                id="full_name"
                type="text"
                value={form.fullName}
                onChange={updateField('fullName')}
                required
                autoComplete="name"
                className={fieldClass}
                aria-invalid={Boolean(fieldErrors.fullName)}
              />
              {fieldErrors.fullName && <p className={errorClass}>{fieldErrors.fullName}</p>}
            </div>

            <div>
              <label htmlFor="email" className={labelClass}>
                Correo electrónico
              </label>
              <input
                id="email"
                type="email"
                value={form.email}
                onChange={updateField('email')}
                required
                autoComplete="email"
                className={fieldClass}
                aria-invalid={Boolean(fieldErrors.email)}
              />
              {fieldErrors.email && <p className={errorClass}>{fieldErrors.email}</p>}
            </div>

            <div>
              <label htmlFor="username" className={labelClass}>
                Usuario
              </label>
              <input
                id="username"
                type="text"
                value={form.username}
                onChange={updateField('username')}
                required
                autoComplete="username"
                placeholder="letras, dígitos, guiones y guiones bajos"
                className={fieldClass}
                aria-invalid={Boolean(fieldErrors.username)}
              />
              {fieldErrors.username && <p className={errorClass}>{fieldErrors.username}</p>}
            </div>

            <div>
              <label htmlFor="institution" className={labelClass}>
                Institución educativa (opcional)
              </label>
              <input
                id="institution"
                type="text"
                value={form.institution}
                onChange={updateField('institution')}
                className={fieldClass}
              />
            </div>

            <div>
              <label htmlFor="register-password" className={labelClass}>
                Contraseña
              </label>
              <input
                id="register-password"
                type="password"
                value={form.password}
                onChange={updateField('password')}
                required
                autoComplete="new-password"
                className={fieldClass}
                aria-invalid={Boolean(fieldErrors.password)}
              />
              {fieldErrors.password && <p className={errorClass}>{fieldErrors.password}</p>}
            </div>

            <div>
              <label htmlFor="confirm-password" className={labelClass}>
                Confirmar contraseña
              </label>
              <input
                id="confirm-password"
                type="password"
                value={form.confirmPassword}
                onChange={updateField('confirmPassword')}
                required
                autoComplete="new-password"
                className={fieldClass}
                aria-invalid={Boolean(fieldErrors.confirmPassword)}
              />
              {fieldErrors.confirmPassword && (
                <p className={errorClass}>{fieldErrors.confirmPassword}</p>
              )}
            </div>

            <button
              type="submit"
              disabled={isRegistering}
              className="w-full px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors font-medium disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isRegistering ? 'Creando cuenta…' : 'Registrarse'}
            </button>
          </form>

          <p className="mt-6 text-center text-sm text-gray-600 dark:text-gray-400">
            ¿Ya tienes cuenta?{' '}
            <Link
              to="/login"
              className="font-medium text-primary-600 dark:text-primary-400 hover:text-primary-700 dark:hover:text-primary-300"
            >
              Iniciar Sesión
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
};

export default RegisterPage;