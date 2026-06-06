# Grupo 3 — Servicio de Inventario

API REST para la gestión de inventario de un restaurante distribuido. Desarrollada con Flask y PostgreSQL, expuesta en el puerto **5003**.

---

## Tabla de contenidos

- [Arquitectura](#arquitectura)
- [Requisitos previos](#requisitos-previos)
- [Instalación y ejecución](#instalación-y-ejecución)
- [Variables de entorno](#variables-de-entorno)
- [Endpoints](#endpoints)
- [Tests](#tests)
- [Estructura del proyecto](#estructura-del-proyecto)

---

## Arquitectura

El proyecto sigue una arquitectura en capas estricta:

```
HTTP Request
    │
    ▼
routes/          ← Parseo de request y respuesta JSON (Blueprint Flask)
    │
    ▼
services/        ← Lógica de negocio y validaciones de dominio
    │
    ▼
repositories/    ← Acceso a datos, solo SQL
    │
    ▼
db/              ← Pool de conexiones PostgreSQL (ThreadedConnectionPool)
```

Las excepciones de dominio (`ProductoNoEncontrado`, `StockInsuficiente`) se lanzan en el service y son capturadas por los manejadores del Blueprint, manteniendo el código HTTP fuera de la lógica de negocio.

---

## Requisitos previos

- Python 3.11+
- Docker y Docker Compose
- pip

---

## Instalación y ejecución

**1. Clonar el repositorio**

```bash
git clone <url-del-repositorio>
cd Grupo-3-Servicio-de-Inventario
```

**2. Crear el entorno virtual e instalar dependencias**

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate

pip install -r requirements.txt
```

**3. Levantar PostgreSQL con Docker**

```bash
docker-compose up -d
```

Esto crea la base de datos `inventario_db`, la tabla `inventario` e inserta los productos iniciales automáticamente desde `init.sql`.

**4. Iniciar la API**

```bash
python main.py
```

La API queda disponible en `http://localhost:5003`.

---

## Variables de entorno

El archivo `.env` en la raíz del proyecto contiene la configuración de conexión:

| Variable | Valor por defecto | Descripción |
|---|---|---|
| `DB_HOST` | `localhost` | Host de PostgreSQL |
| `DB_PORT` | `5432` | Puerto de PostgreSQL |
| `DB_NAME` | `inventario_db` | Nombre de la base de datos |
| `DB_USER` | `admin` | Usuario de PostgreSQL |
| `DB_PASSWORD` | `admin123` | Contraseña de PostgreSQL |
| `POOL_MIN_CONN` | `1` | Conexiones mínimas en el pool |
| `POOL_MAX_CONN` | `10` | Conexiones máximas en el pool |
| `PORT` | `5003` | Puerto en que escucha la API |
| `DEBUG` | `false` | Modo debug de Flask |

---

## Endpoints

### `GET /inventario`

Retorna todos los productos con sus cantidades disponibles.

**Respuesta exitosa `200`**
```json
{
  "Hamburguesa": 30,
  "Papas": 50,
  "Gaseosa": 40,
  "Pizza": 25,
  "Agua": 60
}
```

---

### `GET /inventario/<producto>`

Retorna la cantidad disponible de un producto específico.

**Ejemplo:** `GET /inventario/Hamburguesa`

**Respuesta exitosa `200`**
```json
{
  "producto": "Hamburguesa",
  "cantidad": 30
}
```

**Producto no encontrado `404`**
```json
{
  "error": "Producto 'Sushi' no encontrado"
}
```

---

### `POST /inventario/actualizar`

Actualiza el stock de un producto. Usar valores negativos para descontar y positivos para reponer.

**Body**
```json
{
  "producto": "Hamburguesa",
  "cantidad": -2
}
```

**Respuesta exitosa `200`**
```json
{
  "producto": "Hamburguesa",
  "cantidad_disponible": 28
}
```

**Producto no encontrado `404`**
```json
{
  "error": "Producto 'Sushi' no encontrado"
}
```

**Stock insuficiente `400`**
```json
{
  "error": "Stock insuficiente para 'Pizza': disponible 25, solicitado 100"
}
```

**Campos inválidos `400`**
```json
{
  "error": "Se requieren los campos 'producto' y 'cantidad'"
}
```

---

## Tests

El proyecto incluye tests unitarios y de integración con pytest.

### Tests unitarios

No requieren base de datos. Mockean el repositorio con `unittest.mock`.

```bash
pytest tests/test_unitarios.py
```

### Tests de integración

Requieren PostgreSQL corriendo. Crean y destruyen automáticamente la base de datos `inventario_test_db`.

```bash
pytest tests/test_integracion.py
```

### Todos los tests

```bash
pytest
```

**Cobertura de tests:**

| Archivo | Tests | Descripción |
|---|---|---|
| `test_unitarios.py` | 11 | Service layer con mocks del repositorio |
| `test_integracion.py` | 14 | Endpoints reales con BD de prueba |

---

## Estructura del proyecto

```
Grupo-3-Servicio-de-Inventario/
│
├── main.py                        # Punto de entrada
├── pytest.ini                     # Configuración de pytest
├── requirements.txt               # Dependencias Python
├── docker-compose.yml             # PostgreSQL en Docker
├── init.sql                       # Esquema e inserción de datos iniciales
├── .env                           # Variables de entorno
│
├── app/
│   ├── __init__.py                # Factory create_app()
│   ├── config.py                  # Clase Config con variables de entorno
│   ├── exceptions.py              # ProductoNoEncontrado, StockInsuficiente
│   │
│   ├── db/
│   │   └── __init__.py            # Pool de conexiones PostgreSQL
│   │
│   ├── repositories/
│   │   └── inventario.py          # Queries SQL (fetch_all, fetch_one, fetch_and_update)
│   │
│   ├── services/
│   │   └── inventario.py          # Lógica de negocio
│   │
│   └── routes/
│       └── inventario.py          # Blueprint con los 3 endpoints
│
└── tests/
    ├── conftest.py                # Fixtures de BD y Flask client
    ├── test_unitarios.py          # Tests unitarios con mocks
    └── test_integracion.py        # Tests de integración con BD real
```
