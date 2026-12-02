# MoviesCRUD 🎬

Aplicación web y API REST desarrollada con **FastAPI**, **SQLModel**, **Jinja2**, **Bulma CSS** y **Font Awesome** para gestionar géneros, directores y películas, con clasificación por edad (`AgeRating`), carga de pósters/fotos y persistencia en **PostgreSQL (Neon)** o **SQLite** local.

---

## 1. Stack Tecnológico

- **Backend:** FastAPI + SQLModel (SQLAlchemy) + Pydantic
- **Base de datos:** PostgreSQL (`psycopg`) mediante variables de entorno, con respaldo automático a SQLite local (`sqlite:///movies.db`)
- **Almacenamiento de imágenes:** Local (`/images`) o **Supabase Storage** (`STORAGE_BACKEND=supabase`)
- **Frontend Web:** Plantillas **Jinja2** + **Bulma CSS 1.0.4** (tema oscuro cine) + **Font Awesome 6.5.2**
- **Datos iniciales (`seed.py`):** Carga automática de 8 géneros, 8 directores y 12 películas cuando la base de datos arranca vacía

---

## 2. Estructura del Proyecto

```text
MoviesCRUD/
├── main.py                     # Punto de entrada FastAPI, lifespan y archivos estáticos
├── templating.py               # Configuración de Jinja2 y variables globales
├── requirements.txt            # Dependencias del proyecto
├── .env.example                # Plantilla de variables de entorno
├── enums/
│   └── age_rating.py           # Enum AgeRating (G, PG, PG-13, R, NC-17)
├── models/
│   ├── genre.py                # Modelos SQLModel de Género
│   ├── director.py             # Modelos SQLModel de Director
│   └── movie.py                # Modelos SQLModel de Película
├── data/
│   ├── image_storage.py        # Subida de imágenes (local / Supabase)
│   ├── csv/                    # Operaciones CSV legadas
│   └── db/
│       ├── db_connection.py    # Motor de BD, create_db_tables y get_session
│       ├── seed.py             # Catálogo inicial automático
│       └── operations/         # Operaciones CRUD en base de datos
├── routers/
│   ├── genres.py               # API REST de géneros
│   ├── directors.py            # API REST de directores
│   ├── movies.py               # API REST de películas
│   └── web.py                  # Vistas HTML y formularios web
├── static/
│   ├── css/style.css           # Estilos personalizados (tema oscuro cine)
│   └── js/navbar.js            # Menú hamburguesa móvil de Bulma
└── templates/
    ├── base.html               # Layout base (Bulma + Font Awesome)
    ├── index.html              # Página de inicio con contadores
    ├── dashboard.html          # Dashboard con gráficas (Chart.js) y hallazgos
    ├── partial/                # Navbar con buscador y footer
    ├── genres/                 # Listado y formulario de géneros
    ├── directors/              # Listado con filtros y formulario con foto
    └── movies/                 # Cartelera, detalle con póster y formulario
```

---

## 3. Diagrama de Clases

```mermaid
classDiagram
    class Genre {
        +int id
        +str name
    }

    class Director {
        +int id
        +str name
        +str nationality
        +bool is_active
        +str image_url
    }

    class Movie {
        +int id
        +str title
        +int director_id
        +int year
        +bool watched
        +int genre_id
        +AgeRating age_rating
        +str image_url
    }

    class AgeRating {
        <<enumeration>>
        G
        PG
        PG-13
        R
        NC-17
    }

    Genre "1" --> "0..*" Movie
    Director "1" --> "0..*" Movie
    Movie --> AgeRating
```

### Diagrama de Actividades (Registro de Película)

```mermaid
flowchart TD
    A(["Inicio: Usuario abre /web/movies/new"]) --> B["Llena formulario HTML (título, año, género, director, AgeRating, póster)"]
    B --> C{"¿Datos válidos en Pydantic?"}
    C -- No --> D["Mostrar error en formulario (HTTP 400)"]
    C -- Sí --> E{"¿Género existe y Director está activo?"}
    E -- No --> D
    E -- Sí --> F{"¿Adjuntó archivo de póster?"}
    F -- Sí --> G{"¿Formato de imagen permitido?"}
    G -- No --> H["Rechazar archivo (HTTP 415)"]
    G -- Sí --> I["Subir imagen a Supabase Storage / local y obtener image_url"]
    F -- No --> J["Asignar image_url = None"]
    I --> K["Guardar Movie en PostgreSQL (Neon)"]
    J --> K
    K --> L(["Redirigir a /web/movies (HTTP 303)"])
```

### Diagrama de Despliegue

```mermaid
flowchart LR
    subgraph Cliente["Dispositivo del Usuario"]
        Browser["Navegador Web (HTML / Bulma / Chart.js)"]
        API["Cliente REST / Swagger UI"]
    end

    subgraph Vercel["Vercel Serverless (Cloud)"]
        App["FastAPI + SQLModel + Jinja2 (main.py)"]
    end

    subgraph Neon["Neon Cloud"]
        DB[("PostgreSQL Remoto")]
    end

    subgraph Supabase["Supabase Cloud"]
        Storage[("Supabase Storage (Pósters y Fotos)")]
    end

    Browser -- "HTTPS (HTML / Forms)" --> App
    API -- "HTTPS (JSON REST)" --> App
    App -- "PostgreSQL + SSL (psycopg)" --> DB
    App -- "HTTPS API (Upload)" --> Storage
    Browser -. "HTTPS (URL pública de imágenes)" .-> Storage
```

---

## 4. Reglas de Negocio

- **Integridad referencial:** No se permite crear o actualizar una película con un `genre_id` o `director_id` inexistente, ni asignar un director inactivo (`is_active = False`).
- **Protección al eliminar géneros:** No se permite eliminar un género si existen películas asociadas a él.
- **Unicidad:** No se permiten géneros ni directores con el mismo nombre (sin distinguir mayúsculas/minúsculas).
- **Eliminación lógica / histórico (`Director`):** Desactivar un director cambia `is_active = False` sin borrar el registro histórico.

---

## 5. Vistas Web (HTML)

| Sección | Ruta | Descripción |
| :--- | :--- | :--- |
| **Inicio** | `GET /` | Hero principal y contadores en vivo |
| **Dashboard / Reportes** | `GET /web/dashboard` | Gráficas interactivas (Chart.js) y tabla de hallazgos |
| **Películas** | `GET /web/movies` | Cartelera con filtros por género, estado y título |
| **Nueva Película** | `GET / POST /web/movies/new` | Formulario con `AgeRating` y subida de póster |
| **Detalle de Película** | `GET /web/movies/{id}` | Ficha técnica, cambio de estado y actualización de póster |
| **Directores** | `GET /web/directors` | Listado con filtro (Todos / Activos / Inactivos) y búsqueda |
| **Nuevo Director** | `GET / POST /web/directors/new` | Formulario con subida de foto |
| **Géneros** | `GET /web/genres` | Listado y eliminación protegida |
| **Nuevo Género** | `GET / POST /web/genres/new` | Formulario de creación |

---

## 6. Mapa de Endpoints API REST (`/docs`)

| Recurso | Método | Ruta | Descripción | Códigos |
| :--- | :--- | :--- | :--- | :--- |
| **Genre** | `POST` | `/genres` | Crear género | `201`, `400` |
| **Genre** | `GET` | `/genres` | Listar todos los géneros | `200` |
| **Genre** | `GET` | `/genres/{id}` | Obtener género por ID | `200`, `404` |
| **Genre** | `PATCH` | `/genres/{id}` | Actualizar género | `200`, `400`, `404` |
| **Genre** | `DELETE` | `/genres/{id}` | Eliminar género (sin películas asociadas) | `200`, `400`, `404` |
| **Movie** | `POST` | `/movies` | Crear película | `201`, `400` |
| **Movie** | `GET` | `/movies` | Listar todas las películas | `200` |
| **Movie** | `GET` | `/movies/filter` | Filtrar películas por `genre_id` | `200`, `404` |
| **Movie** | `GET` | `/movies/{id}` | Obtener película por ID | `200`, `404` |
| **Movie** | `PATCH` | `/movies/{id}` | Actualizar película | `200`, `400`, `404` |
| **Movie** | `DELETE` | `/movies/{id}` | Eliminar película | `200`, `404` |
| **Movie** | `POST` | `/movies/image` | Subir imagen de póster | `201`, `415` |
| **Director** | `POST` | `/directors` | Crear director | `201`, `400` |
| **Director** | `GET` | `/directors` | Histórico completo de directores | `200` |
| **Director** | `GET` | `/directors/active` | Directores activos | `200` |
| **Director** | `GET` | `/directors/inactive` | Directores inactivos | `200` |
| **Director** | `GET` | `/directors/search` | Buscar director por `name` | `200`, `404` |
| **Director** | `GET` | `/directors/{id}` | Obtener director por ID | `200`, `404` |
| **Director** | `PATCH` | `/directors/{id}` | Actualizar director | `200`, `400`, `404` |
| **Director** | `DELETE` | `/directors/{id}` | Desactivar director (`is_active=False`) | `200`, `404` |
| **Director** | `POST` | `/directors/image` | Subir foto de director | `201`, `415` |

---

## 7. Cómo ejecutar en local

```bash
# 1. Crear y activar entorno virtual
python -m venv .venv
.venv\Scripts\activate  # En Windows

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. (Opcional) Configurar variables de entorno
copy .env.example .env

# 4. Iniciar el servidor
uvicorn main:app --reload
```

Luego abre en tu navegador:
- **Aplicación Web:** http://127.0.0.1:8000
- **Documentación Swagger:** http://127.0.0.1:8000/docs
