import customtkinter as ctk
from conexionDB import obtener_productos
from usuarios_manager import validar_credenciales, registrar_nuevo_usuario
from editor_producto import VentanaEditarProducto
from vista_producto import VistaDetalleProducto, VistaCarrito, cargar_ctk_imagen

ctk.set_appearance_mode("light")

sesion_actual = {"usuario": None, "rol": None}
carrito_compras = []

# PALETA DE COLORES
FONDO = "#F6F2EE"
TEXTO_SECUNDARIO = "#77726E"
TARJETAS = "#CACBCD"
BORDES = "#B3B9C1"
BLOQUES_CLAROS = "#F2F2F2"
ACENTO = "#7CB9F2"
PRINCIPAL = "#323841"
AZUL = "#2F80C8"

app = ctk.CTk()
app.geometry("1250x720")
app.title("DeluSneakers.com")
app.configure(fg_color=FONDO)

# Diccionario de respaldo para asignar imagen automáticamente si los productos vienen de PostgreSQL sin ruta
MAPA_IMAGENES_POR_NOMBRE = {
    "air force": "assets/imgs/nikeairforce.png",
    "samba": "assets/imgs/sambaog.png",
    "530": "assets/imgs/newbalance530.png",
    "550": "assets/imgs/newbalance530.png",
    "dunk": "assets/imgs/nikedunk.png",
    "jordan": "assets/imgs/jordan4.png",
    "spezial": "assets/imgs/spezial.png",
    "old skool": "assets/imgs/vansoldskool.png",
    "chuck": "assets/imgs/conversechuck.png",
    "suede": "assets/imgs/pumasuede.png",
    "club c": "assets/imgs/rebookclubc.png",
}

# Catálogo con tus 16 imágenes de assets/imgs/
CATALOGO_CON_IMAGENES = [
    {"id_producto": 1, "nombre_producto": "Air Force 1", "marca": "Nike", "categoria": "Casual", "genero": "Unisex", "precio": 2399.0, "stock_total": 10, "imagen": "assets/imgs/nikeairforce.png"},
    {"id_producto": 2, "nombre_producto": "Samba OG", "marca": "Adidas", "categoria": "Casual", "genero": "Unisex", "precio": 2199.0, "stock_total": 8, "imagen": "assets/imgs/sambaog.png"},
    {"id_producto": 3, "nombre_producto": "New Balance 530", "marca": "New Balance", "categoria": "Running", "genero": "Unisex", "precio": 2499.0, "stock_total": 6, "imagen": "assets/imgs/newbalance530.png"},
    {"id_producto": 4, "nombre_producto": "Dunk Low", "marca": "Nike", "categoria": "Skate", "genero": "Unisex", "precio": 2299.0, "stock_total": 12, "imagen": "assets/imgs/nikedunk.png"},
    {"id_producto": 5, "nombre_producto": "Dunk Low White", "marca": "Nike", "categoria": "Casual", "genero": "Unisex", "precio": 2399.0, "stock_total": 7, "imagen": "assets/imgs/nikedunkwhite.png"},
    {"id_producto": 6, "nombre_producto": "Dunk Low Green", "marca": "Nike", "categoria": "Skate", "genero": "Unisex", "precio": 2499.0, "stock_total": 5, "imagen": "assets/imgs/nikedunkgreen.png"},
    {"id_producto": 7, "nombre_producto": "Dunk Low Pink", "marca": "Nike", "categoria": "Casual", "genero": "Mujer", "precio": 2499.0, "stock_total": 9, "imagen": "assets/imgs/nikedunkpink.png"},
    {"id_producto": 8, "nombre_producto": "Air Jordan 4", "marca": "Nike", "categoria": "Basquet", "genero": "Hombre", "precio": 3899.0, "stock_total": 4, "imagen": "assets/imgs/jordan4.png"},
    {"id_producto": 9, "nombre_producto": "Handball Spezial", "marca": "Adidas", "categoria": "Casual", "genero": "Unisex", "precio": 2199.0, "stock_total": 8, "imagen": "assets/imgs/spezial.png"},
    {"id_producto": 10, "nombre_producto": "Old Skool", "marca": "Vans", "categoria": "Skate", "genero": "Unisex", "precio": 1499.0, "stock_total": 15, "imagen": "assets/imgs/vansoldskool.png"},
    {"id_producto": 11, "nombre_producto": "Chuck Taylor High", "marca": "Converse", "categoria": "Casual", "genero": "Unisex", "precio": 1399.0, "stock_total": 11, "imagen": "assets/imgs/conversechuck.png"},
    {"id_producto": 12, "nombre_producto": "Chuck Taylor Low", "marca": "Converse", "categoria": "Casual", "genero": "Unisex", "precio": 1299.0, "stock_total": 14, "imagen": "assets/imgs/conversechucklow.png"},
    {"id_producto": 13, "nombre_producto": "Chuck 70 Vintage", "marca": "Converse", "categoria": "Casual", "genero": "Unisex", "precio": 1699.0, "stock_total": 6, "imagen": "assets/imgs/conversevintage.png"},
    {"id_producto": 14, "nombre_producto": "Puma Suede Classic", "marca": "Puma", "categoria": "Casual", "genero": "Unisex", "precio": 1799.0, "stock_total": 10, "imagen": "assets/imgs/pumasuede.png"},
    {"id_producto": 15, "nombre_producto": "Puma Suede Tinto", "marca": "Puma", "categoria": "Casual", "genero": "Unisex", "precio": 1849.0, "stock_total": 7, "imagen": "assets/imgs/pumasuedetinto.png"},
    {"id_producto": 16, "nombre_producto": "Club C 85", "marca": "Reebok", "categoria": "Casual", "genero": "Unisex", "precio": 1899.0, "stock_total": 9, "imagen": "assets/imgs/rebookclubc.png"},
]

# Intentar cargar desde PostgreSQL; si conecta, les asigna su imagen correspondiente
productos_bd = obtener_productos()
if productos_bd:
    for prod in productos_bd:
        if "imagen" not in prod or not prod["imagen"]:
            nombre_lower = prod["nombre_producto"].lower()
            prod["imagen"] = next(
                (ruta for clave, ruta in MAPA_IMAGENES_POR_NOMBRE.items() if clave in nombre_lower),
                None
            )
    productos = productos_bd
else:
    productos = CATALOGO_CON_IMAGENES

########### FUNCIONES ################

def cambiar_pantalla(pantalla_a_mostrar):
    pantalla_tienda.grid_forget()
    pantalla_login.grid_forget()
    pantalla_registro.grid_forget()
    pantalla_admin.grid_forget()
    pantalla_detalle.grid_forget()
    pantalla_carrito.grid_forget()
    pantalla_a_mostrar.grid(row=0, column=0, sticky="nsew")


def validar_login():
    user = entry_usuario.get().strip()
    clave = entry_password.get().strip()

    datos = validar_credenciales(user, clave)

    if datos:
        sesion_actual["usuario"] = datos["usuario"]
        sesion_actual["rol"] = datos["rol"]
        lbl_mensaje_login.configure(text="")
        entry_usuario.delete(0, "end")
        entry_password.delete(0, "end")

        btn_login.configure(text=f"{datos['usuario']} ({datos['rol']})", state="disabled")
        btn_cerrar_sesion.grid(row=0, column=5, padx=(5, 10), pady=10)

        mostrar_productos(productos)

        if datos["rol"] == "Administrador":
            btn_admin.grid(row=0, column=3, padx=5, pady=10)
            actualizar_lista_admin()
            cambiar_pantalla(pantalla_admin)
        else:
            btn_admin.grid_forget()
            cambiar_pantalla(pantalla_tienda)
    else:
        lbl_mensaje_login.configure(text="Usuario o contraseña incorrectos", text_color="red")


def cerrar_sesion():
    sesion_actual["usuario"] = None
    sesion_actual["rol"] = None

    btn_login.configure(text="Iniciar sesion", state="normal")
    btn_cerrar_sesion.grid_forget()
    btn_admin.grid_forget()

    mostrar_productos(productos)
    cambiar_pantalla(pantalla_tienda)


def menu():
    global menu_visible

    if menu_visible:
        menu_lateral.place_forget()
        menu_visible = False
    else:
        menu_lateral.place(x=0, y=0, relheight=1)
        menu_lateral.lift()
        menu_visible = True


def refrescar_todo():
    mostrar_productos(productos)
    actualizar_lista_admin()


def abrir_editor_producto(producto):
    VentanaEditarProducto(app, producto, refrescar_todo)


def abrir_detalle_producto(producto):
    pantalla_detalle.cargar_producto(producto)
    cambiar_pantalla(pantalla_detalle)


def actualizar_boton_carrito():
    total_items = sum(item["cantidad"] for item in carrito_compras)
    btn_carrito.configure(text=f"🛒 ({total_items})")


def agregar_al_carrito(producto, talla, cantidad):
    for item in carrito_compras:
        if item["producto"]["id_producto"] == producto["id_producto"] and item["talla"] == talla:
            item["cantidad"] += cantidad
            actualizar_boton_carrito()
            return

    carrito_compras.append({"producto": producto, "talla": talla, "cantidad": cantidad})
    actualizar_boton_carrito()


def abrir_carrito():
    pantalla_carrito.refrescar()
    cambiar_pantalla(pantalla_carrito)


def al_actualizar_carrito(solo_actualizar_contador=False):
    actualizar_boton_carrito()
    if not solo_actualizar_contador:
        refrescar_todo()


def crear_tarjeta(parent, producto, fila, columna):
    tarjeta = ctk.CTkFrame(
        parent, corner_radius=10, height=320,
        fg_color=BLOQUES_CLAROS, border_width=1, border_color=BORDES,
        cursor="hand2"
    )
    tarjeta.grid(row=fila, column=columna, padx=10, pady=10, sticky="nsew")
    tarjeta.grid_propagate(False)
    tarjeta.grid_columnconfigure(0, weight=1)

    # Cargar imagen PNG del producto (o mostrar emoji si no tiene imagen)
    img_ctk = cargar_ctk_imagen(producto.get("imagen"), tamano=(135, 135))
    if img_ctk:
        imagen = ctk.CTkLabel(tarjeta, image=img_ctk, text="", cursor="hand2")
    else:
        imagen = ctk.CTkLabel(tarjeta, text="👟", font=("Arial", 60, "bold"), cursor="hand2")
    imagen.grid(row=0, column=0, padx=10, pady=(12, 4))

    nombre = ctk.CTkLabel(tarjeta, text=producto["nombre_producto"], font=("Arial", 13, "bold"), cursor="hand2")
    nombre.grid(row=1, column=0, padx=10, pady=(4, 2))

    marca = ctk.CTkLabel(tarjeta, text=f"Marca: {producto['marca']}", font=("Arial", 12), cursor="hand2")
    marca.grid(row=2, column=0, padx=10, pady=2)

    categoria = ctk.CTkLabel(tarjeta, text=f"Categoría: {producto.get('categoria', 'General')}", font=("Arial", 12), cursor="hand2")
    categoria.grid(row=3, column=0, padx=10, pady=2)

    precio = ctk.CTkLabel(tarjeta, text=f"${float(producto['precio']):,.2f}", font=("Arial", 13, "bold"), cursor="hand2")
    precio.grid(row=4, column=0, padx=10, pady=4)

    stock = producto.get("stock_total", 0)
    texto_disp = f"Disponible ({stock})" if stock > 0 else "Agotado"
    color_disp = "green" if stock > 0 else "red"

    disponibilidad = ctk.CTkLabel(tarjeta, text=texto_disp, text_color=color_disp, font=("Arial", 12, "bold"), cursor="hand2")
    disponibilidad.grid(row=5, column=0, padx=10, pady=5)

    for widget in (tarjeta, imagen, nombre, marca, categoria, precio, disponibilidad):
        widget.bind("<Button-1>", lambda event, p=producto: abrir_detalle_producto(p))

    if sesion_actual["rol"] == "Administrador":
        btn_editar = ctk.CTkButton(
            tarjeta, text="✏️", width=32, height=32, corner_radius=8,
            fg_color=ACENTO, hover_color=AZUL, text_color=PRINCIPAL,
            font=("Arial", 14),
            command=lambda p=producto: abrir_editor_producto(p)
        )
        btn_editar.place(relx=0.95, rely=0.04, anchor="ne")


def mostrar_productos(lista_productos):
    for widget in catalogo.winfo_children():
        widget.destroy()

    for columna in range(4):
        catalogo.grid_columnconfigure(columna, weight=1)

    banner = ctk.CTkFrame(catalogo, height=170, corner_radius=12, fg_color="#323841")
    banner.grid(row=0, column=0, columnspan=4, padx=15, pady=15, sticky="ew")
    banner.grid_propagate(False)

    ctk.CTkLabel(banner, text="DEJA HUELLA", font=("Arial", 28, "bold"), text_color="white").grid(row=0, column=0, padx=30, pady=(20, 0), sticky="w")
    ctk.CTkLabel(banner, text="CON CADA PISADA.", font=("Arial", 28, "bold"), text_color=ACENTO).grid(row=1, column=0, padx=30, pady=0, sticky="w")
    ctk.CTkLabel(banner, text="Y encuentra tu par (te hacemos descuento)", text_color="white").grid(row=2, column=0, padx=30, pady=(5, 15), sticky="w")

    ctk.CTkLabel(catalogo, text="Nuestros productos (haz clic en un par para ver tallas)", font=("Arial", 22, "bold")).grid(row=1, column=0, columnspan=4, sticky="w", padx=20, pady=(5, 10))

    if len(lista_productos) == 0:
        ctk.CTkLabel(catalogo, text="No encontramos tenis :(", font=("Arial", 18, "bold")).grid(row=2, column=0, columnspan=4, pady=30)

    for i, producto in enumerate(lista_productos):
        fila = (i // 4) + 2
        columna = i % 4
        crear_tarjeta(catalogo, producto, fila, columna)

    fila_banner = ((len(lista_productos) + 3) // 4) + 2
    banner_inferior = ctk.CTkFrame(catalogo, height=75, corner_radius=10, fg_color="#7CB9F2")
    banner_inferior.grid(row=fila_banner, column=0, columnspan=4, padx=15, pady=20, sticky="ew")
    banner_inferior.grid_propagate(False)

    ctk.CTkLabel(
        banner_inferior,
        text="✨ DELUSNEAKERS | ¡Encuentra tu próximo par!",
        font=("Arial", 16, "bold"),
        text_color="#323841"
    ).place(relx=0.5, rely=0.5, anchor="center")


def buscar_productos():
    texto = buscar.get().lower()
    resultados = [
        p for p in productos
        if texto in p["nombre_producto"].lower() or texto in p["marca"].lower()
    ]
    cambiar_pantalla(pantalla_tienda)
    mostrar_productos(resultados)


########### LAYOUT PRINCIPAL ################

app.grid_rowconfigure(1, weight=1)
app.grid_columnconfigure(0, weight=1)

encabezado = ctk.CTkFrame(app, height=60, corner_radius=0, fg_color=BLOQUES_CLAROS)
encabezado.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
encabezado.grid_columnconfigure(2, weight=1)

btn_menu = ctk.CTkButton(encabezado, text="Menu", width=45, command=menu)
btn_menu.grid(row=0, column=0, padx=10, pady=10)

cuadro_busqueda = ctk.CTkFrame(encabezado, fg_color="transparent")
cuadro_busqueda.grid(row=0, column=1, padx=20, pady=10, sticky="ew")

buscar = ctk.CTkEntry(cuadro_busqueda, placeholder_text="Buscale :p", height=35)
buscar.grid(row=0, column=0, padx=10, pady=10)
buscar.bind("<Return>", lambda event: buscar_productos())

titulo = ctk.CTkLabel(encabezado, text="DeluSneakers", font=("Arial", 24, "bold"), cursor="hand2")
titulo.grid(row=0, column=2, padx=10, pady=10)
titulo.bind("<Button-1>", lambda event: cambiar_pantalla(pantalla_tienda))

btn_admin = ctk.CTkButton(
    encabezado, text="Panel Admin", width=95,
    fg_color=AZUL, hover_color=PRINCIPAL, text_color="white",
    command=lambda: cambiar_pantalla(pantalla_admin)
)

btn_login = ctk.CTkButton(
    encabezado, text="Iniciar sesion", width=105,
    fg_color=PRINCIPAL, hover_color=AZUL, text_color="white",
    command=lambda: cambiar_pantalla(pantalla_login)
)
btn_login.grid(row=0, column=4, padx=5, pady=10)

btn_cerrar_sesion = ctk.CTkButton(
    encabezado, text="Cerrar sesión", width=100,
    fg_color="#D9534F", hover_color="#C9302C", text_color="white",
    command=cerrar_sesion
)

btn_carrito = ctk.CTkButton(
    encabezado, text="🛒 (0)", width=75,
    fg_color=ACENTO, hover_color=AZUL, text_color=PRINCIPAL,
    font=("Arial", 13, "bold"), command=abrir_carrito
)
btn_carrito.grid(row=0, column=6, padx=(5, 10), pady=10)

cuerpo = ctk.CTkFrame(app, corner_radius=0, fg_color="transparent")
cuerpo.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
cuerpo.grid_columnconfigure(0, weight=1)
cuerpo.grid_rowconfigure(0, weight=1)

contenido = ctk.CTkFrame(cuerpo, corner_radius=10, fg_color=BLOQUES_CLAROS)
contenido.grid(row=0, column=0, sticky="nsew")
contenido.grid_columnconfigure(0, weight=1)
contenido.grid_rowconfigure(0, weight=1)

########### PANTALLA TIENDA ################
pantalla_tienda = ctk.CTkFrame(contenido, fg_color="transparent")
pantalla_tienda.grid(row=0, column=0, sticky="nsew")
pantalla_tienda.grid_columnconfigure(0, weight=1)
pantalla_tienda.grid_rowconfigure(0, weight=1)

catalogo = ctk.CTkScrollableFrame(pantalla_tienda)
catalogo.grid(row=0, column=0, sticky="nsew")

########### PANTALLAS DETALLE Y CARRITO ################
pantalla_detalle = VistaDetalleProducto(
    contenido,
    volver_callback=lambda: cambiar_pantalla(pantalla_tienda),
    agregar_carrito_callback=agregar_al_carrito
)

pantalla_carrito = VistaCarrito(
    contenido,
    carrito=carrito_compras,
    volver_callback=lambda: cambiar_pantalla(pantalla_tienda),
    al_finalizar_compra_callback=al_actualizar_carrito
)

########### PANTALLA LOGIN ################
pantalla_login = ctk.CTkFrame(contenido, fg_color="transparent")

tarjeta_login = ctk.CTkFrame(
    pantalla_login, width=380, height=520, corner_radius=20,
    fg_color=FONDO, border_width=2, border_color=PRINCIPAL
)
tarjeta_login.place(relx=0.5, rely=0.5, anchor="center")
tarjeta_login.pack_propagate(False)

ctk.CTkLabel(tarjeta_login, text="👟", font=("Arial", 60)).pack(pady=(25, 0))
ctk.CTkLabel(tarjeta_login, text="Iniciar Sesión", text_color=PRINCIPAL, font=("Arial", 28, "bold")).pack(pady=(5, 0))
ctk.CTkLabel(tarjeta_login, text="Bienvenido de vuelta, ya quiero ver tus patas", text_color=TEXTO_SECUNDARIO, font=("Arial", 13)).pack(pady=(0, 15))

entry_usuario = ctk.CTkEntry(
    tarjeta_login, placeholder_text="Usuario",
    width=280, height=40, corner_radius=10, border_width=2,
    fg_color=BLOQUES_CLAROS, border_color=BORDES
)
entry_usuario.pack(pady=8)

entry_password = ctk.CTkEntry(
    tarjeta_login, placeholder_text="Contraseña", show="*",
    width=280, height=40, corner_radius=10, border_width=2,
    fg_color=BLOQUES_CLAROS, border_color=BORDES
)
entry_password.pack(pady=8)
entry_password.bind("<Return>", lambda event: validar_login())

lbl_mensaje_login = ctk.CTkLabel(tarjeta_login, text="", font=("Arial", 12))
lbl_mensaje_login.pack(pady=4)

btn_ingresar = ctk.CTkButton(
    tarjeta_login, text="Ingresar", command=validar_login,
    width=280, height=42, corner_radius=10,
    fg_color=PRINCIPAL, hover_color=AZUL, text_color="white",
    font=("Arial", 14, "bold")
)
btn_ingresar.pack(pady=(8, 6))

btn_ir_registro = ctk.CTkButton(
    tarjeta_login, text="Crear cuenta nueva",
    command=lambda: cambiar_pantalla(pantalla_registro),
    width=280, height=34, corner_radius=10,
    fg_color="transparent", text_color=AZUL, hover_color=BLOQUES_CLAROS,
    font=("Arial", 13, "bold")
)
btn_ir_registro.pack(pady=4)

btn_volver = ctk.CTkButton(
    tarjeta_login, text="Volver a la Tienda",
    command=lambda: cambiar_pantalla(pantalla_tienda),
    width=280, height=38, corner_radius=10,
    fg_color="transparent", border_width=2, border_color=BORDES,
    text_color=PRINCIPAL, hover_color=BLOQUES_CLAROS
)
btn_volver.pack(pady=6)

########### PANTALLA REGISTRO ################
pantalla_registro = ctk.CTkFrame(contenido, fg_color="transparent")

tarjeta_registro = ctk.CTkFrame(
    pantalla_registro, width=380, height=470, corner_radius=20,
    fg_color=FONDO, border_width=2, border_color=PRINCIPAL
)
tarjeta_registro.place(relx=0.5, rely=0.5, anchor="center")
tarjeta_registro.pack_propagate(False)

ctk.CTkLabel(tarjeta_registro, text="👟", font=("Arial", 50)).pack(pady=(25, 0))
ctk.CTkLabel(tarjeta_registro, text="Registro de Cliente", text_color=PRINCIPAL, font=("Arial", 24, "bold")).pack(pady=(5, 15))

entry_reg_user = ctk.CTkEntry(
    tarjeta_registro, placeholder_text="Nuevo usuario",
    width=280, height=40, corner_radius=10, border_width=2,
    fg_color=BLOQUES_CLAROS, border_color=BORDES
)
entry_reg_user.pack(pady=8)

entry_reg_pass = ctk.CTkEntry(
    tarjeta_registro, placeholder_text="Contraseña", show="*",
    width=280, height=40, corner_radius=10, border_width=2,
    fg_color=BLOQUES_CLAROS, border_color=BORDES
)
entry_reg_pass.pack(pady=8)

lbl_mensaje_reg = ctk.CTkLabel(tarjeta_registro, text="", font=("Arial", 12))
lbl_mensaje_reg.pack(pady=5)


def procesar_registro():
    exito, mensaje = registrar_nuevo_usuario(entry_reg_user.get().strip(), entry_reg_pass.get().strip())
    lbl_mensaje_reg.configure(text=mensaje, text_color="green" if exito else "red")
    if exito:
        entry_reg_user.delete(0, "end")
        entry_reg_pass.delete(0, "end")


ctk.CTkButton(
    tarjeta_registro, text="Registrarme", command=procesar_registro,
    width=280, height=42, corner_radius=10,
    fg_color=PRINCIPAL, hover_color=AZUL, text_color="white",
    font=("Arial", 14, "bold")
).pack(pady=(10, 8))

ctk.CTkButton(
    tarjeta_registro, text="Volver a Iniciar Sesión",
    command=lambda: cambiar_pantalla(pantalla_login),
    width=280, height=38, corner_radius=10,
    fg_color="transparent", border_width=2, border_color=BORDES,
    text_color=PRINCIPAL, hover_color=BLOQUES_CLAROS
).pack(pady=5)

########### PANTALLA ADMINISTRACIÓN ################
pantalla_admin = ctk.CTkFrame(contenido, fg_color="transparent")
pantalla_admin.grid_columnconfigure(0, weight=1)
pantalla_admin.grid_rowconfigure(2, weight=1)

header_admin = ctk.CTkFrame(pantalla_admin, fg_color="transparent")
header_admin.grid(row=0, column=0, padx=20, pady=15, sticky="ew")
header_admin.grid_columnconfigure(0, weight=1)

ctk.CTkLabel(
    header_admin, text="Panel de Administración de Productos",
    font=("Arial", 22, "bold"), text_color=PRINCIPAL
).grid(row=0, column=0, sticky="w")

ctk.CTkButton(
    header_admin, text="Ver Tienda", width=110,
    fg_color=PRINCIPAL, hover_color=AZUL,
    command=lambda: cambiar_pantalla(pantalla_tienda)
).grid(row=0, column=1, sticky="e")

form_admin = ctk.CTkFrame(pantalla_admin, fg_color=FONDO, corner_radius=10)
form_admin.grid(row=1, column=0, padx=20, pady=(0, 15), sticky="ew")

entry_adm_nombre = ctk.CTkEntry(form_admin, placeholder_text="Modelo (ej. Air Max 90)", width=200)
entry_adm_nombre.grid(row=0, column=0, padx=8, pady=12)

entry_adm_marca = ctk.CTkEntry(form_admin, placeholder_text="Marca (ej. Nike)", width=150)
entry_adm_marca.grid(row=0, column=1, padx=8, pady=12)

entry_adm_cat = ctk.CTkEntry(form_admin, placeholder_text="Categoría (ej. Casual)", width=150)
entry_adm_cat.grid(row=0, column=2, padx=8, pady=12)

entry_adm_precio = ctk.CTkEntry(form_admin, placeholder_text="Precio", width=110)
entry_adm_precio.grid(row=0, column=3, padx=8, pady=12)

entry_adm_stock = ctk.CTkEntry(form_admin, placeholder_text="Stock", width=90)
entry_adm_stock.grid(row=0, column=4, padx=8, pady=12)


def admin_agregar():
    nombre = entry_adm_nombre.get().strip()
    marca = entry_adm_marca.get().strip()
    cat = entry_adm_cat.get().strip() or "General"
    if not nombre or not marca:
        return
    try:
        nuevo = {
            "id_producto": max([p["id_producto"] for p in productos], default=0) + 1,
            "nombre_producto": nombre,
            "marca": marca,
            "categoria": cat,
            "genero": "Unisex",
            "precio": float(entry_adm_precio.get()),
            "stock_total": int(entry_adm_stock.get()),
            "imagen": None
        }
        productos.append(nuevo)
        for e in (entry_adm_nombre, entry_adm_marca, entry_adm_cat, entry_adm_precio, entry_adm_stock):
            e.delete(0, "end")
        mostrar_productos(productos)
        actualizar_lista_admin()
    except ValueError:
        print("Precio y stock deben ser numéricos")


ctk.CTkButton(
    form_admin, text="+ Agregar", width=100,
    fg_color=PRINCIPAL, hover_color=AZUL, command=admin_agregar
).grid(row=0, column=5, padx=10, pady=12)

lista_admin_frame = ctk.CTkScrollableFrame(pantalla_admin, fg_color=FONDO)
lista_admin_frame.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="nsew")


def admin_eliminar(indice):
    productos.pop(indice)
    mostrar_productos(productos)
    actualizar_lista_admin()


def actualizar_lista_admin():
    for w in lista_admin_frame.winfo_children():
        w.destroy()
    for i, prod in enumerate(productos):
        fila = ctk.CTkFrame(lista_admin_frame, fg_color=BLOQUES_CLAROS)
        fila.pack(fill="x", padx=10, pady=4)
        texto = f"#{prod['id_producto']} | {prod['nombre_producto']} - {prod['marca']} | ${float(prod['precio']):,.2f} | Stock: {prod['stock_total']}"
        ctk.CTkLabel(fila, text=texto, font=("Arial", 13)).pack(side="left", padx=15, pady=8)
        ctk.CTkButton(
            fila, text="Eliminar", width=80,
            fg_color="#D9534F", hover_color="#C9302C",
            command=lambda idx=i: admin_eliminar(idx)
        ).pack(side="right", padx=10, pady=6)
        ctk.CTkButton(
            fila, text="✏️ Editar", width=80,
            fg_color=AZUL, hover_color=PRINCIPAL,
            command=lambda p=prod: abrir_editor_producto(p)
        ).pack(side="right", padx=5, pady=6)


########### MENÚ LATERAL ################
menu_lateral = ctk.CTkFrame(cuerpo, width=250, corner_radius=10, fg_color=TARJETAS, border_color=BORDES)
menu_lateral.grid_propagate(False)
menu_lateral.grid_columnconfigure(0, weight=1)

encabezado_menu = ctk.CTkFrame(menu_lateral, fg_color="transparent")
encabezado_menu.grid(row=0, column=0, padx=10, pady=(10, 0), sticky="ew")
encabezado_menu.grid_columnconfigure(0, weight=1)

ctk.CTkLabel(encabezado_menu, text="MENÚ", text_color=PRINCIPAL, font=("Arial", 14, "bold")).grid(row=0, column=0, padx=5, sticky="w")
ctk.CTkButton(
    encabezado_menu, text="✕", width=28, height=28, corner_radius=14,
    fg_color=PRINCIPAL, hover_color=AZUL, text_color="white", command=menu
).grid(row=0, column=1)

secciones = [
    ("GÉNERO", ["Hombre", "Mujer", "Niños"]),
    ("EXPLORAR", ["Marcas", "Tallas", "Tipo (running, casual, skate)"])
]

fila_menu = 1
for nombre_seccion, opciones in secciones:
    ctk.CTkLabel(menu_lateral, text=nombre_seccion, text_color=TEXTO_SECUNDARIO, font=("Arial", 10, "bold")).grid(row=fila_menu, column=0, padx=15, pady=(15, 0), sticky="w")
    fila_menu += 1
    for opcion in opciones:
        ctk.CTkButton(
            menu_lateral, text=opcion + "   ›", anchor="w",
            fg_color="transparent", hover_color=BLOQUES_CLAROS, text_color=PRINCIPAL
        ).grid(row=fila_menu, column=0, padx=10, pady=4, sticky="ew")
        fila_menu += 1

ctk.CTkButton(
    menu_lateral, text="Rebajas   %", anchor="w",
    fg_color=ACENTO, hover_color=AZUL, text_color=PRINCIPAL, font=("Arial", 12, "bold")
).grid(row=fila_menu, column=0, padx=10, pady=(20, 8), sticky="ew")

########### INICIO DE APLICACIÓN ################
menu_visible = False


def iniciar_app():
    global menu_visible
    menu_visible = False
    mostrar_productos(productos)
    app.mainloop()


if __name__ == "__main__":
    iniciar_app()