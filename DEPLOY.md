# DEPLOY.md — Guía de despliegue 100 % en línea

**Arquitectura decidida (2026-12-24):**

| Pieza | Servicio | Detalle |
|---|---|---|
| Frontend | **Netlify** (free) | SPA React en el subdominio **`https://planificador.aulasonido.blog`** |
| Backend | **Render** (Web Service free) | FastAPI + uvicorn, Root Directory `backend` |
| Base de datos | **MongoDB Atlas** (cluster M0 free) | `planificador_clases` |
| Cuentas | Las propias de la app | Login/registro existente. **Sin SSO con WordPress** (decisión) |
| Keep-alive | cron-job.org o UptimeRobot | Ping a `/health` cada ~12 min para evitar el cold start de ~50 s de Render free |

El DNS de `aulasonido.blog` se queda en el proveedor actual (solo se añade un CNAME; **no** se migran los nameservers a Netlify DNS).

---

## 0. Prerrequisito: el repo aún no es git

Netlify y Render se conectan por Git. Desde la raíz del repo:

```powershell
git init
git add -A          # el .gitignore raíz ya excluye node_modules/, .venv/, build/, *.exe, .env
git commit -m "Planificador Inclusivo DUA v1 — listo para deploy"
# Crea un repo en github.com (p. ej. planificador-clases-inclusivo) y:
git remote add origin https://github.com/TU-USUARIO/planificador-clases-inclusivo.git
git branch -M main
git push -u origin main
```

El `.exe` de 135 MB queda fuera (`*.exe` en `.gitignore`) — muévelo a tu carpeta de respaldos.

---

## 1. MongoDB Atlas

1. Cuenta en [mongodb.com/atlas](https://www.mongodb.com/cloud/atlas) → cluster **M0 Free**.
2. **Database Access** → usuario nuevo (password autogenerada; guárdala).
3. **Network Access** → Add IP Address → **`0.0.0.0/0`** (obligatorio: los IPs de salida de Render free cambian).
4. **Connect** → copia la URI y complétala con usuario/password:
   ```
   mongodb+srv://USUARIO:CONTRASENA@CLUSTER0.xxxxx.mongodb.net/planificador_clases?retryWrites=true&w=majority
   ```
   Si la contraseña tiene caracteres especiales (`@ : / ?` etc.), codifícalos (p. ej. `@` → `%40`).

---

## 2. Render (backend)

**New → Web Service** → conecta el repo de GitHub.

| Campo | Valor |
|---|---|
| Root Directory | `backend` |
| Runtime | Python 3 (se fija por `backend/.python-version` = 3.12.9) |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn main:app --host 0.0.0.0 --port $PORT` |
| Instance Type | Free |
| Health Check Path | `/health` (opcional) |

**Environment** (pestaña del servicio) — añade estas variables:

| Clave | Valor |
|---|---|
| `MONGODB_URI` | la URI de Atlas del paso 1 |
| `SECRET_KEY` | genera uno: `python -c "import secrets; print(secrets.token_urlsafe(64))"` |
| `CORS_ORIGINS` | `https://planificador.aulasonido.blog` (ver detalle abajo) |
| `PYTHONUNBUFFERED` | `1` |
| `OPENAI_API_KEY` | opcional (vacío = fallback local de la IA) |
| `OPENAI_BASE_URL` | opcional (vacío = OpenAI oficial; ver "IA con proveedor gratuito") |
| `OPENAI_MODEL` | opcional (default `gpt-4o-mini`; ej. `openai/gpt-oss-120b` con Groq) |

### CORS_ORIGINS en Render — detalle exacto

1. Dashboard de Render → tu servicio → menú izquierdo **Environment**.
2. **Add environment variable** (o edita una existente):
   - Key: `CORS_ORIGINS`
   - Value: `https://planificador.aulasonido.blog`
3. **Save** → Render redeploya/reinicia el servicio automáticamente.

Reglas del valor (el parser del backend acepta comas y también JSON):
- Esquema `https://` incluido, **sin barra final** y sin ruta.
- Varios orígenes: separados por coma, sin espacios: `https://a.com,https://b.com`.
- La variable **reemplaza por completo** el default de desarrollo (`localhost:3000/5173`) en Render — es lo deseado; el dev local usa el backend local.
- Opcional temporal: mientras el DNS no propaga, añade también el subdominio de Netlify para poder probar:
  `https://planificador.aulasonido.blog,httpsTU-SITIO.netlify.app` (luego puedes quitarlo).
  > **Hecho (2026-12-24):** `CORS_ORIGINS` en Render estuvo temporalmente en `https://planificador.aulasonido.blog,https://planificador-clases-inclusivo.netlify.app` para poder probar el frontend en Netlify antes de que el DNS propagara.
  > **Hecho (2026-12-25):** `planificador.aulasonido.blog` sirve con HTTPS → el origen temporal `.netlify.app` fue **eliminado**. `CORS_ORIGINS` en Render quedó solo en `https://planificador.aulasonido.blog` (verificado: el dominio de producción es reflejado; `.netlify.app` y `localhost` ya no reciben cabecera CORS).
- Los *deploy previews* de Netlify (URLs por rama/PR) **no** quedarán permitidos; para un deploy personal desde `main` no aplica.

**Verificación tras el deploy:**

```powershell
curl.exe -s -I -H "Origin: https://planificador.aulasonido.blog" https://TU-SERVICIO.onrender.com/api/v1/referentes/meta
# Se espera: access-control-allow-origin: https://planificador.aulasonido.blog
```

### IA con proveedor gratuito (opcional)

El chat «Asistente IA» y los botones «✨ Sugerir actividades/adaptaciones (IA)» del wizard usan IA real cuando `OPENAI_API_KEY` está definida (si no, fallback local curado). Con `OPENAI_BASE_URL` el mismo código apunta a **cualquier proveedor compatible con OpenAI**:

| Proveedor | `OPENAI_BASE_URL` | `OPENAI_MODEL` ejemplo | Capa gratuita |
|---|---|---|---|
| OpenAI (default) | *(vacío)* | `gpt-4o-mini` | No (pago por uso) |
| Groq | `https://api.groq.com/openai/v1` | `openai/gpt-oss-120b` | ✅ sin tarjeta (~30 req/min, 1000/día) |
| Google Gemini | `https://generativelanguage.googleapis.com/v1beta/openai/` | `gemini-2.5-flash` | ✅ (con límites) |
| OpenRouter | `https://openrouter.ai/api/v1` | modelos con `:free` | ✅ (con límites) |

Pasos (ejemplo Groq): cuenta gratis en console.groq.com → **API Keys** → crear y copiar la clave → en Render **Environment** definir `OPENAI_API_KEY`, `OPENAI_BASE_URL` y `OPENAI_MODEL` → **Save** (redeploya solo). Las mismas variables sirven en desarrollo vía `backend/.env` (ejemplos en `backend/.env.example`).

> Nota: el servidor local de `llama.cpp` también es compatible (`http://localhost:8080/v1`), pero **solo sirve en desarrollo** — Render no puede alcanzar tu máquina local.

> **Hecho (2026-12-24):** Groq ya está configurado en Render — `OPENAI_API_KEY` (clave creada en console.groq.com con nombre `planificador-produccion`, sin expiración), `OPENAI_BASE_URL=https://api.groq.com/openai/v1`, `OPENAI_MODEL=openai/gpt-oss-120b`. Respaldo de la clave en `groq-credentials.env` (ignorado por git). Verificado en producción: el Asistente IA y los botones del wizard responden con IA real (modelo `openai/gpt-oss-120b`, capa gratuita ~30 req/min / 1000/día). Para rotar o revocar: console.groq.com/keys → eliminar/crear clave y actualizar `OPENAI_API_KEY` en Render.

---

## 3. Netlify (frontend)

**Add new site → Import an existing project** → conecta el mismo repo de GitHub.

> **Hecho (2026-12-24):** sitio creado y deployado exitosamente → `https://planificador-clases-inclusivo.netlify.app`. El repo es un monorepo (no hay `package.json` en la raíz), así que Netlify NOautodetecta el build — hay que elegir **Configure manually** y llenar la tabla a mano.

| Campo | Valor |
|---|---|
| **Base directory** | `frontend` (¡obligatorio! sin esto el build falla: no hay package.json en la raíz) |
| Build command | `npm run build` (Netlify auto-instala con `npm ci` desde el lockfile) |
| Publish directory | `build` (relativo al base directory → `frontend/build`) |
| Node version | 22 (lo fija `frontend/.node-version`; Netlify lo respeta) |

> **Trampa de visibilidad:** los equipos Netlify nuevos vienen con visibilidad **privada** por defecto (el sitio devuelve 401 + redirect a login de Netlify para cualquier visitante). tras importar: **Project configuration → Visitor access → Project visibility → Customize → Public → Save**. Sin esto el sitio parece caído.

**Site settings → Environment variables** (definirlas ANTES del primer build — CRA las inlinea en tiempo de build):

| Clave | Valor |
|---|---|
| `REACT_APP_API_URL` | `https://TU-SERVICIO.onrender.com/api/v1` (sin barra final) |

Notas:
- `GENERATE_SOURCEMAP=false` ya viene en `frontend/.env.production` (commiteado) — no hay que repetir nada.
- `frontend/public/_redirects` (`/* /index.html 200`) resuelve el routing SPA — se copia solo al build.
- Si cambias `REACT_APP_API_URL` después, hay que **trigger → Clear cache and deploy site** para que el bundle se regenere.

---

## 4. DNS: CNAME exacto + dominio custom en Netlify

**Orden correcto (documentación oficial de Netlify): primero se añade el dominio en Netlify, después se crea el CNAME.**

### Paso A — Netlify
1. En tu sitio: **Domain management** (barra izquierda) → **Add domain** → *Add a domain you already own*.
2. Escribe `planificador.aulasonido.blog` → **Verify** → **Add domain**.
3. Netlify marcará el dominio como **"Pending DNS verification"** y te mostrará el **destino CNAME exacto**: el subdominio único de tu sitio (p. ej. `brave-curie-12345.netlify.app`). Ese valor lo da Netlify — no se puede saber antes de crear el sitio.

### Paso B — DNS de aulasonido.blog
En el mismo panel donde administras la zona DNS actual (donde está el registro A `75.102.57.151` y el CNAME de `www`), añade:

| Tipo | Host / Nombre | Valor / Destino | TTL |
|---|---|---|---|
| **CNAME** | `planificador` | `planificador-clases-inclusivo.netlify.app` | Auto / 3600 |

> **Hecho (2026-12-24):** el dominio `planificador.aulasonido.blog` ya está agregado en Netlify (estado *Waiting for DNS*) y es el dominio primario del sitio. El destino CNAME confirmado por Netlify es `planificador-clases-inclusivo.netlify.app` (no require verificación TXT del dominio padre para subdominios en este flujo).

- Algunos paneles piden el FQDN completo (`planificador.aulasonido.blog`); otros añaden el dominio base solos — fíjate en la pista del campo.
- **No toques** el registro A existente ni el CNAME de `www` (siguen apuntando a tu hosting WordPress).
- No hace falta registro para el apex: el subdominio sí acepta CNAME (a diferencia del dominio raíz, que requeriría A/ALIAS).

### Paso C — Verificación y HTTPS
1. Propagación: minutos a pocas horas (oficialmente hasta 24 h). Comprueba con:
   ```powershell
   nslookup planificador.aulasonido.blog
   ```
2. Vuelve a Netlify → **Domain management** → el dominio debería pasar a verificado. Netlify emite el certificado **Let's Encrypt automáticamente** (tarda unos minutos tras la verificación).
3. Prueba final: `https://planificador.aulasonido.blog` carga la app con candado HTTPS.

> **Hecho (2026-12-25):** CNAME creado en el Zone Editor de cPanel (`cdns-nichonauta.com:2083`): `planificador.aulasonido.blog. → planificador-clases-inclusivo.netlify.app` (el registro A `75.102.57.151` y el CNAME de `www` quedaron intactos). Propagación inmediata (el nameserver autoritativo `ns1.cdns-nichonauta.com` lo respondió al momento). Netlify verificó el DNS ("DNS looks right") y emitió el certificado Let's Encrypt en ~10 min. Verificado: raíz HTTP 200, deep link SPA HTTP 200, CORS del backend refleja el dominio de producción.

---

## 5. Keep-alive para Render free (evitar el cold start de ~50 s)

> **Hecho (2026-12-25):** monitor creado en **UptimeRobot** (cuenta `andresmusic1@gmail.com`, plan Free — 1 de 50 monitores): HTTP `https://planificador-clases-inclusivo.onrender.com/health`, intervalo **5 min**, alertas por email activadas por defecto. Estado verificado: **Up, 100 % uptime**. El servicio ya no se duerme (5 min < umbral de 15 min de Render free).

**El endpoint ya existe** (`backend/main.py`): `GET /health` → `{"status": "healthy"}` (20 bytes, sin BD, sin auth). No hay que crear nada.

Render free duerme el servicio tras **15 min sin tráfico**; un ping externo cada <15 min lo mantiene despierto. Elige **una** de las dos opciones (no hacen falta ambas):

### Opción A — cron-job.org (intervalo exacto de 12 min)
1. Cuenta gratuita en [cron-job.org](https://cron-job.org) → **Create CronJob**.
2. **URL**: `https://TU-SERVICIO.onrender.com/health`
3. **Schedule**: *Minutes* → cada **12** minutes (o cron expression `*/12 * * * *`).
4. Método **GET**, sin autenticación ni cabeceras → **Create job**.
5. (Opcional) Notifications → alerta si falla 2 ejecuciones seguidas.

### Opción B — UptimeRobot (cada 5 min, más margen)
1. Cuenta gratuita en [uptimerobot.com](https://uptimerobot.com) → **Add New Monitor**.
2. **Monitor Type**: HTTP(s) · **URL**: `https://TU-SERVICIO.onrender.com/health`
3. **Monitoring Interval**: **5 minutes** (el mínimo del plan free — deja más margen que 12–14 min).
4. (Opcional) *Check for keyword* → `healthy`.
5. **Create Monitor**.

Notas:
- El plan free de Render permite **750 h/mes**: un servicio 24/7 consume ~730 h — cabe, pero no añadas un segundo servicio free siempre encendido.
- Si eliminas el keep-alive, la primera petición del día tardará ~50 s en "despertar" el servicio.

---

## 6. Pestaña en el menú de WordPress (aulasonido.blog)

Como las apps del sitio (`/escalas/`, `/reino-armonia/`) ya están enlazadas desde el menú, haz lo mismo:

1. WP Admin → **Apariencia → Menús** (o **Personalizar → Menú principal**).
2. Sección *Enlaces personalizados*:
   - **URL**: `https://planificador.aulasonido.blog`
   - **Enlace de texto / Elemento del menú**: `Planificador Inclusivo`
3. **Añadir al menú** → arrástralo a la posición deseada → **Guardar menú**.
4. (Opcional) Para que abra en pestaña nueva: marca el ítem para expandirlo → *Atributo del enlace* (o "Campo URL de destino") → `target="_blank"` si tu theme lo permite; si no, usa un plugin de menús o deja la navegación normal.

No hace falta iframe ni tocar CSP: el usuario navega directo al subdominio (misma familia `*.aulasonido.blog` en cuanto a confianza, origen distinto pero CORS ya configurado en el paso 2).

> **Hecho (2026-12-25):** ítem "Planificador Inclusivo" añadido como enlace personalizado de nivel superior, justo después del bloque de Laboratorio (antes de "Música para descansar"), en el menú "Main menu" (`menu-item-1611`). Guardado y verificado en el frontend: el link navega a `https://planificador.aulasonido.blog/login`.
>
> **Trampa del editor de menús nuevo (WP con accordion):** "Añadir al menú" inserta el ítem solo en el cliente; los enlaces "Subir/Bajar" del DOM apuntan a una acción servidor que falla si aún no se guardó (y la recarga descarta el cambio). Flujo correcto: añadir → reordenar en el DOM (`insertBefore`) → **Guardar menú** una sola vez.

---

## 7. Checklist de verificación final

> **Hecho (2026-12-25):** pasos 1–5 verificados vía `curl` (health 200, catálogo 200, CORS refleja solo `https://planificador.aulasonido.blog`, raíz y deep link SPA 200) y prueba funcional completa en navegador (login, dashboard con Atlas, wizard, catálogo EBC/DBA 398 referentes, plantillas 5, cero errores CORS). Keep-alive (§5) activo → sin cold starts.

Ejecuta en orden (sustituye `TU-SERVICIO` por el nombre real en `https://TU-SERVICIO.onrender.com`):

```powershell
# 1) Backend vivo y caliente (keep-alive funcionando)
curl.exe -s https://TU-SERVICIO.onrender.com/health
#    → {"status":"healthy"}  (si tarda ~50 s, el ping externo aún no surte efecto)

# 2) Catálogo estático accesible desde el backend de Render
curl.exe -s https://TU-SERVICIO.onrender.com/api/v1/referentes/meta

# 3) CORS refleja el dominio de producción
curl.exe -s -I -H "Origin: https://planificador.aulasonido.blog" https://TU-SERVICIO.onrender.com/api/v1/referentes/meta
#    → access-control-allow-origin: https://planificador.aulasonido.blog

# 4) Frontend resuelve y sirve el SPA
curl.exe -s -I https://planificador.aulasonido.blog
#    → HTTP 200, content-type text/html

# 5) Deep link SPA (gracias a _redirects) — no debe dar 404
curl.exe -s -I https://planificador.aulasonido.blog/planificacion/algorithm
#    → HTTP 200 (devuelve index.html)
```

Prueba funcional en navegador (incógnito, para partir de cero):
1. Abrir `https://planificador.aulasonido.blog` → **Registrarse** → crear cuenta.
2. Login → dashboard con datos reales (Atlas).
3. Wizard de 7 pasos → paso 1 → abrir el catálogo MEN EBC/DBA → debe listar 398 referentes.
4. Consola del navegador (F12): **cero errores de CORS**.

---

## 8. Limitaciones del plan free (para tenerlas presentes)

| Servicio | Límite | Impacto real |
|---|---|---|
| Render | 512 MB RAM, duerme a los 15 min, 750 h/mes | Keep-alive resuelve el sleep; 1 servicio 24/7 cabe en las horas |
| Netlify | 100 GB ancho de banda/mes, 300 min build/mes | SPA de ~1,3 MB: da para ~75k visitas/mes |
| Atlas M0 | 512 MB storage, shared RAM | Suficiente de sobra para planificaciones/texto |
| Python | 3.12.9 pineado (`​.python-version`) | No subir a 3.14: los pins de 2023 no tienen wheels |

## 9. Troubleshooting rápido

| Síntoma | Causa probable | Arreglo |
|---|---|---|
| Error CORS en consola al abrir la app | `CORS_ORIGINS` mal escrito (barra final, falta `https://`, typo) | Revisa el valor exacto en Render → Environment → Save (redeploya solo) |
| `nslookup` no resuelve el subdominio | DNS sin propagar o CNAME mal escrito (host con/sin dominio base) | Espera hasta 24 h; revisa el campo Host del panel DNS |
| Netlify "Pending DNS verification" perpetuo | CNAME apunta a otro destino | Copia el destino literal que muestra Netlify en *Pending DNS verification* |
| Build de Netlify falla | Node distinto al 22 o `REACT_APP_API_URL` tras el build | `.node-version`=22 ya está commiteado; si cambiaste la env var → *Clear cache and deploy site* |
| Build de Render falla | Python 3.14 detectado | Confirma que `.python-version` (3.12.9) está en el repo; o fija `PYTHON_VERSION=3.12.9` en Environment |
| La app tarda ~50 s la primera vez | Keep-alive no configurado o pausado | Revisa el job en cron-job.org/UptimeRobot (historial de ejecuciones) |
| 502/503 al abrir | Servicio en cold start o deploy en curso | Espera 1–2 min; el keep-alive lo evitará en uso normal |
