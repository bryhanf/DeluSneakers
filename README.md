# DeluSneakers

Aplicación de escritorio que implementa una tienda en línea de calzado deportivo. El sistema cuenta con catálogo visual interactivo, búsqueda y filtrado dinámico, autenticación con roles (Cliente y Administrador), gestión de inventario por talla conectado a PostgreSQL y flujo completo de compra con generación de comprobantes.

## 1. Tecnologías utilizadas

| Tecnología | Uso |
|---|---|
| Python 3 | Lenguaje principal del proyecto. |
| CustomTkinter | Desarrollo de la interfaz gráfica moderna. |
| Tkinter | Sistema de ventanas, diálogos de archivos y gestión de eventos gráficos. |
| Pillow (PIL) | Carga, escalado y visualización de imágenes de productos. |
| PostgreSQL (Supabase) | Base de datos relacional en la nube para persistencia de inventario, clientes y pedidos. |
| psycopg2 | Conector de Python para ejecutar consultas y transacciones SQL en PostgreSQL. |
| Git y GitHub | Control de versiones y colaboración del equipo. |

## 2. Requisitos previos

Antes de ejecutar el proyecto, es necesario contar con:

- Python 3.10 o superior instalado.
- pip (administrador de paquetes de Python).
- Conexión a internet para enlazar con la base de datos en PostgreSQL / Supabase.
- Git y un editor de código, preferentemente Visual Studio Code.

## 3. Instalación y configuración

### Clonar el repositorio

```bash
git clone [https://github.com/adrielaballezam/DeluSneakers.git](https://github.com/adrielaballezam/DeluSneakers.git)
```

Entrar en la carpeta del proyecto:

```bash
cd DeluSneakers
```

### Crear un entorno virtual (recomendado)

```bash
python -m venv venv
```

Activarlo en Windows:

```bash
venv\Scripts\activate
```

### Instalar las dependencias

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Configurar la conexión a la base de datos

Por seguridad, el archivo `config.py` está ignorado en Git. Crea un archivo llamado `config.py` en la raíz del proyecto con la cadena de conexión de PostgreSQL:

```python
DATABASE_URL = "postgresql://usuario:contraseña@host:puerto/postgres"
```

### Ejecutar la aplicación

```bash
python main.py
```

**Importante:** Ejecutar los comandos siempre desde la carpeta raíz del proyecto, donde se encuentra `main.py`.

## 4. Estructura del proyecto

El proyecto está organizado de forma modular separando la interfaz gráfica, la lógica de acceso a datos y los recursos visuales:

```text
DeluSneakers/
│
├── main.py
├── config.py
├── requirements.txt
├── .gitignore
├── README.md
│
├── assets/
│   ├── imgs/
│   └── imagenes_extra.json
│
├── database/
│   ├── scripts/
│   └── conexionDB.py
│
└── ui/
    ├── GUI.py
    ├── vista_producto.py
    ├── editor_producto.py
    ├── vista_perfil.py
    ├── usuarios_manager.py
    └── usuarios.json
```

- `main.py`: punto de entrada que inicializa la aplicación.
- `config.py`: almacena la URL de conexión a PostgreSQL (excluido del repositorio mediante `.gitignore`).
- `requirements.txt`: lista de dependencias necesarias (`customtkinter`, `pillow`, `psycopg2-binary`).
- `assets/imgs/`: imágenes en formato PNG/JPG de los modelos del catálogo.
- `database/conexionDB.py`: módulo encargado de la conexión y operaciones SQL (consultas, altas, edición de tallas, movimientos de inventario, registro de clientes y compras).
- `database/scripts/`: scripts SQL de creación y población de tablas.
- `ui/GUI.py`: ventana principal, encabezado, menú lateral, catálogo en cuadrícula y menú desplegable de usuario.
- `ui/vista_producto.py`: vista de detalle del producto, selección de talla, carrito de compras, formulario de envío/pago y generación de recibo `.txt`.
- `ui/editor_producto.py`: ventanas modales del administrador para agregar, editar (incluyendo descripción y stock individual por talla) o eliminar productos.
- `ui/vista_perfil.py`: vistas de cuenta de usuario (información de perfil editable, historial de pedidos y métodos de pago).
- `ui/usuarios_manager.py`: gestión de autenticación, encriptación SHA-256 y control de duplicados en `usuarios.json`.

## 5. Descripción de la interfaz gráfica

La interfaz está construida con CustomTkinter y se divide en las siguientes secciones principales:

### Encabezado
- Botón **Menú** para desplegar u ocultar los filtros laterales.
- Barra de búsqueda por nombre de modelo o marca (activable con botón o tecla `Enter`).
- Título central de la tienda: **DeluSneakers**.
- Botón **Carrito** con contador dinámico de artículos agregados.
- Botón **Iniciar sesión** / menú desplegable con el nombre del usuario autenticado (acceso a perfil, historial de pedidos, métodos de pago y cierre de sesión).

### Menú lateral
Permite filtrar el catálogo en tiempo real por:
- **General:** Ver todos los productos.
- **Género:** Hombre, Mujer, Unisex.
- **Categoría:** Casual, Running, Basketball, Skateboarding.

### Catálogo y vista de detalle
- Distribución de tarjetas en cuatro columnas con imagen, modelo, marca, categoría, precio y disponibilidad total.
- Al hacer clic en cualquier parte de la tarjeta (imagen, textos o botón **Ver tallas**) se abre la vista detallada del calzado.
- Selección interactiva de talla MX según existencias reales en base de datos y selector de cantidad limitado al stock disponible.

### Carrito, pago y comprobante
- Vista de carrito con cálculo automático de subtotales, total general y opción para quitar artículos.
- Formulario de confirmación de compra con datos de envío (teléfono y dirección sincronizados con el perfil del cliente) y selección de método de pago (Tarjeta de Débito, Tarjeta de Crédito, PayPal, Transferencia Bancaria o Efectivo).
- Generación automática de comprobante oficial de compra con opción para descargarlo en formato `.txt`.

## 6. Modelo de datos y persistencia

La aplicación se sincroniza en tiempo real con PostgreSQL mediante transacciones atómicas (`commit` / `rollback`) sobre las siguientes tablas principales:

| Tabla | Descripción |
|---|---|
| `productos` | Catálogo general de modelos, precios, género, descripción y stock mínimo. |
| `proveedores` | Marcas o proveedores asociados a cada producto. |
| `categorias` | Clasificación del calzado (Casual, Running, Basketball, Skateboarding). |
| `tallas_productos` | Inventario desglosado por talla (`talla` y `stock_talla`) para cada producto. |
| `movimientos` | Historial de entradas, salidas por venta y ajustes de inventario. |
| `clientes` | Datos de los clientes registrados (nombre, correo, teléfono y dirección). |
| `pedidos` | Registro de órdenes de compra, total, estado y número de seguimiento. |
| `detalle_pedidos` | Desglose de productos, cantidades y precios unitarios por pedido. |
| `pagos` | Registro del método de pago, monto, fecha y estado de acreditación. |

### Roles y credenciales de prueba

| Rol | Correo / Usuario | Contraseña | Permisos |
|---|---|---|---|
| Administrador | `admin@delusneakers.com` | `patas` | Agregar productos, editar información, modificar stock por talla y eliminar productos sin ventas. |
| Cliente | `usuario@delusneakers.com` | `contraseña` | Comprar productos, actualizar datos de perfil, consultar historial de pedidos y métodos de pago. |

*Nota: También es posible registrar nuevas cuentas de cliente directamente desde la ventana de inicio de sesión, validando que no existan usuarios ni correos duplicados.*

## 7. Checklist de funcionalidades

### Interfaz gráfica
- [x] Integrar imágenes en las tarjetas y vista de detalle de productos.
- [x] Ajustar tamaños, espaciados y distribución responsiva de los componentes.
- [x] Definir la paleta de colores y el diseño visual definitivo.
- [x] Hacer clicables las tarjetas completas para abrir el detalle del producto.

### Funcionalidades
- [x] Implementar filtros por género y categoría.
- [x] Incorporar barra de búsqueda por modelo y marca.
- [x] Implementar inicio de sesión y registro de clientes con validación antiduplicados.
- [x] Implementar carrito de compras con control de stock por talla.
- [x] Implementar proceso de pago con validación de datos y generación de recibo `.txt`.
- [x] Incorporar menú de cuenta de usuario (perfil, historial de pedidos y métodos de pago).

### Datos y almacenamiento
- [x] Diseñar e implementar el modelo relacional en PostgreSQL.
- [x] Conectar la aplicación con Supabase mediante `psycopg2`.
- [x] Implementar operaciones CRUD completas para productos e inventario por talla.
- [x] Registrar movimientos automáticos de inventario ante ventas, altas y ajustes.

### Organización y documentación
- [x] Separar la interfaz, los datos y la lógica en módulos (`ui/`, `database/`, `assets/`).
- [x] Registrar las dependencias del proyecto en `requirements.txt`.
- [x] Proteger archivos sensibles mediante `.gitignore`.
- [x] Actualizar la documentación del proyecto en `README.md`.

## 8. Colaboración mediante GitHub

Para mantener actualizado el proyecto, se recomienda trabajar con commits descriptivos:

```bash
git pull
git add .
git commit -m "Describe los cambios realizados"
git push
```

Archivos excluidos del control de versiones (`.gitignore`):
- `config.py` (credenciales de acceso a PostgreSQL).
- `venv/` (entorno virtual local).
- `__pycache__/` y archivos `.pyc`.
- `.vscode/` (configuraciones locales del editor).

## 9. Estado actual

**Etapa:** Versión funcional integrada con base de datos en la nube.

El sistema cuenta con todas las funcionalidades operativas de catálogo, filtrado, autenticación con roles, panel administrativo de inventario por tallas, gestión de perfil de cliente y flujo completo de compra sincronizado con PostgreSQL.