import customtkinter as ctk
from conexionDB import obtener_productos
from usuarios_manager import validar_credenciales, registrar_nuevo_usuario
from editor_producto import VentanaEditarProducto
from vista_producto import VistaDetalleProducto, VistaCarrito, cargar_ctk_imagen

ctk.set_appearance_mode("light")

sesion_actual = {"usuario": None, "rol": None}
carrito_compras = []
columnas_actuales = 4
productos_mostrados_actuales = []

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
app.geometry("1250x740")
app.minsize(375, 620)
app.title("DeluSneakers.com")
app.configure(fg_color=FONDO)

# Mapeo específico por variante/color para que NINGUNA de las 16 imágenes se repita
REGLAS_IMAGENES = [
    ("air force", "assets/imgs/nikeairforce.png"),
    ("samba", "assets/imgs/sambaog.png"),
    ("choclo", "assets/imgs/conversechucklow.png"),
    ("70 vintage", "assets/imgs/conversevintage.png"),
    ("chuck", "assets/imgs/conversechuck.png"),
    ("old skool", "assets/imgs/vansoldskool.png"),
    ("university blue", "assets/imgs/nikedunkwhite.png"),
    ("grey fog", "assets/imgs/nikedunkgreen.png"),
    ("rose whisper", "assets/imgs/nikedunkpink.png"),
    ("dunk", "assets/imgs/nikedunk.png"),
    ("peacoat", "assets/imgs/pumasuedetinto.png"),
    ("suede", "assets/imgs/pumasuede.png"),
    ("jordan", "assets/imgs/jordan4.png"),
    ("spezial", "assets/imgs/spezial.png"),
    ("530", "assets/imgs/newbalance530.png"),
    ("club c", "assets/imgs/rebookclubc.png"),
]

CATALOGO_CON_IMAGENES = [
    {"id_producto": 1, "nombre_producto": "Nike Air Force 1 07 (Triple White)", "marca": "Nike", "categoria": "Casual", "genero": "Unisex", "precio": 2399.0, "stock_total": 64, "imagen": "assets/imgs/nikeairforce.png"},
    {"id_producto": 2, "nombre_producto": "Adidas Samba OG (Cloud White / Core Black)", "marca": "Adidas", "categoria": "Casual", "genero": "Unisex", "precio": 2199.0, "stock_total": 58, "imagen": "assets/imgs/sambaog.png"},
    {"id_producto": 3, "nombre_producto": "Converse Chuck Taylor All Star Bota (Classic Black)", "marca": "Converse", "categoria": "Casual", "genero": "Unisex", "precio": 1599.0, "stock_total": 48, "imagen": "assets/imgs/conversechuck.png"},
    {"id_producto": 4, "nombre_producto": "Converse Chuck Taylor All Star Choclo (Classic Black)", "marca": "Converse", "categoria": "Casual", "genero": "Unisex", "precio": 1499.0, "stock_total": 45, "imagen": "assets/imgs/conversechucklow.png"},
    {"id_producto": 5, "nombre_producto": "Vans Old Skool (Black / White)", "marca": "Vans", "categoria": "Skateboarding", "genero": "Unisex", "precio": 1499.0, "stock_total": 50, "imagen": "assets/imgs/vansoldskool.png"},
    {"id_producto": 6, "nombre_producto": "Nike Dunk Low Retro (White / Black - Panda)", "marca": "Nike", "categoria": "Casual", "genero": "Unisex", "precio": 2499.0, "stock_total": 42, "imagen": "assets/imgs/nikedunk.png"},
    {"id_producto": 7, "nombre_producto": "Nike Dunk Low (University Blue)", "marca": "Nike", "categoria": "Casual", "genero": "Unisex", "precio": 2699.0, "stock_total": 38, "imagen": "assets/imgs/nikedunkwhite.png"},
    {"id_producto": 8, "nombre_producto": "Nike Dunk Low (Grey Fog)", "marca": "Nike", "categoria": "Casual", "genero": "Unisex", "precio": 2599.0, "stock_total": 35, "imagen": "assets/imgs/nikedunkgreen.png"},
    {"id_producto": 9, "nombre_producto": "Nike Dunk Low (Rose Whisper)", "marca": "Nike", "categoria": "Casual", "genero": "Mujer", "precio": 2499.0, "stock_total": 40, "imagen": "assets/imgs/nikedunkpink.png"},
    {"id_producto": 10, "nombre_producto": "Puma Suede Classic (Black / White)", "marca": "Puma", "categoria": "Casual", "genero": "Unisex", "precio": 1899.0, "stock_total": 40, "imagen": "assets/imgs/pumasuede.png"},
    {"id_producto": 11, "nombre_producto": "Puma Suede Classic (Peacoat / White)", "marca": "Puma", "categoria": "Casual", "genero": "Unisex", "precio": 1899.0, "stock_total": 41, "imagen": "assets/imgs/pumasuedetinto.png"},
    {"id_producto": 12, "nombre_producto": "Nike Air Jordan 4 Retro (Bred Reimagined)", "marca": "Nike", "categoria": "Basketball", "genero": "Hombre", "precio": 4799.0, "stock_total": 33, "imagen": "assets/imgs/jordan4.png"},
    {"id_producto": 13, "nombre_producto": "Adidas Handball Spezial (Core Black / Clear Pink)", "marca": "Adidas", "categoria": "Casual", "genero": "Unisex", "precio": 2399.0, "stock_total": 41, "imagen": "assets/imgs/spezial.png"},
    {"id_producto": 14, "nombre_producto": "Converse Chuck Taylor 70 Vintage (Canvas White)", "marca": "Converse", "categoria": "Casual", "genero": "Unisex", "precio": 1999.0, "stock_total": 36, "imagen": "assets/imgs/conversevintage.png"},
    {"id_producto": 15, "nombre_producto": "New Balance 530 (White / Silver / Navy)", "marca": "New Balance", "categoria": "Running", "genero": "Unisex", "precio": 2799.0, "stock_total": 51, "imagen": "assets/imgs/newbalance530.png"},
    {"id_producto": 16, "nombre_producto": "Reebok Club C 85 Vintage (Chalk / Classic White)", "marca": "Reebok", "categoria": "Casual", "genero": "Unisex", "precio": 2199.0, "stock_total": 45, "imagen": "assets/imgs/rebookclubc.png"},
]

def asignar_imagenes_productos(lista_productos):
    imagenes_usadas = set()
    todas_las_rutas = [ruta for _, ruta in REGLAS_IMAGENES]

    for prod in lista_productos:
        nombre_lower = prod["nombre_producto"].lower()
        ruta_asignada = None

        for clave, ruta in REGLAS_IMAGENES:
            if clave in nombre_lower and ruta not in imagenes_usadas:
                ruta_asignada = ruta
                break

        if not ruta_asignada:
            for ruta in todas_las_rutas:
                if ruta not in imagenes_usadas:
                    ruta_asignada = ruta
                    break

        if ruta_asignada:
            imagenes_usadas.add(ruta_asignada)
        prod["imagen"] = ruta_asignada


productos_bd = obtener_productos()
if productos_bd:
    asignar_imagenes_productos(productos_bd)
    productos = productos_bd
else:
    productos = CATALOGO_CON_IMAGENES

productos_mostrados_actuales = list(productos)

productos_bd = obtener_productos()
if productos_bd:
    imagenes_usadas = set()
    todas_las_rutas = [ruta for _, ruta in REGLAS_IMAGENES]

    for prod in productos_bd:
        nombre_lower = prod["nombre_producto"].lower()
        ruta_asignada = None

        for clave, ruta in REGLAS_IMAGENES:
            if clave in nombre_lower and ruta not in imagenes_usadas:
                ruta_asignada = ruta
                break

        if not ruta_asignada:
            for ruta in todas_las_rutas:
                if ruta not in imagenes_usadas:
                    ruta_asignada = ruta
                    break

        if ruta_asignada:
            imagenes_usadas.add(ruta_asignada)
        prod["imagen"] = ruta_asignada

    productos = productos_bd
else:
    productos = CATALOGO_CON_IMAGENES

productos_mostrados_actuales = list(productos)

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
        btn_cerrar_sesion.grid(row=0, column=5, padx=(4, 6), pady=10)

        mostrar_productos(productos_mostrados_actuales)

        if datos["rol"] == "Administrador":
            btn_admin.grid(row=0, column=3, padx=4, pady=10)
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

    btn_login.configure(text="Iniciar sesión", state="normal")
    btn_cerrar_sesion.grid_forget()
    btn_admin.grid_forget()

    mostrar_productos(productos_mostrados_actuales)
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
    global productos, productos_mostrados_actuales
    productos_actualizados = obtener_productos()
    if productos_actualizados:
        asignar_imagenes_productos(productos_actualizados)
        productos = productos_actualizados

    texto_busqueda = buscar.get().strip().lower()
    if texto_busqueda:
        productos_mostrados_actuales = [
            p for p in productos
            if texto_busqueda in p["nombre_producto"].lower()
            or texto_busqueda in p["marca"].lower()
        ]
    else:
        productos_mostrados_actuales = list(productos)

    mostrar_productos(productos_mostrados_actuales)
    actualizar_lista_admin()


def abrir_editor_producto(producto):
    VentanaEditarProducto(app, producto, sesion_actual, refrescar_todo)


def abrir_detalle_producto(producto):
    if hasattr(pantalla_detalle, "actualizar_disposicion"):
        pantalla_detalle.actualizar_disposicion(es_movil=(columnas_actuales == 1))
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
        parent, corner_radius=16, height=405,
        fg_color="white", border_width=1, border_color=BORDES,
        cursor="hand2"
    )
    tarjeta.grid(row=fila, column=columna, padx=10, pady=10, sticky="nsew")
    tarjeta.grid_propagate(False)
    tarjeta.grid_columnconfigure(0, weight=1)

    marco_img = ctk.CTkFrame(tarjeta, corner_radius=12, fg_color="#FAFAFA", height=210)
    marco_img.grid(row=0, column=0, padx=12, pady=(12, 6), sticky="ew")
    marco_img.pack_propagate(False)

    img_ctk = cargar_ctk_imagen(producto.get("imagen"), tamano=(195, 195))
    if img_ctk:
        imagen = ctk.CTkLabel(marco_img, image=img_ctk, text="", cursor="hand2")
    else:
        imagen = ctk.CTkLabel(marco_img, text="👟", font=("Arial", 80, "bold"), cursor="hand2")
    imagen.place(relx=0.5, rely=0.52, anchor="center")

    badge = ctk.CTkLabel(
        marco_img, text=producto.get("categoria", "Casual"),
        font=("Arial", 10, "bold"), fg_color=BLOQUES_CLAROS,
        text_color=TEXTO_SECUNDARIO, corner_radius=6, padx=8, pady=2
    )
    badge.place(relx=0.05, rely=0.06, anchor="nw")

    nombre = ctk.CTkLabel(
        tarjeta, text=producto["nombre_producto"],
        font=("Arial", 13, "bold"), text_color=PRINCIPAL,
        wraplength=235, cursor="hand2"
    )
    nombre.grid(row=1, column=0, padx=12, pady=(4, 2))

    marca = ctk.CTkLabel(
        tarjeta, text=producto["marca"],
        font=("Arial", 11), text_color=TEXTO_SECUNDARIO, cursor="hand2"
    )
    marca.grid(row=2, column=0, padx=12, pady=1)

    precio = ctk.CTkLabel(
        tarjeta, text=f"${float(producto['precio']):,.2f} MXN",
        font=("Arial", 15, "bold"), text_color=PRINCIPAL, cursor="hand2"
    )
    precio.grid(row=3, column=0, padx=12, pady=(4, 2))

    stock = producto.get("stock_total", 0)
    texto_disp = f"● Disponible ({stock})" if stock > 0 else "● Agotado"
    color_disp = "#1E8E3E" if stock > 0 else "#D93025"

    disponibilidad = ctk.CTkLabel(tarjeta, text=texto_disp, text_color=color_disp, font=("Arial", 11, "bold"), cursor="hand2")
    disponibilidad.grid(row=4, column=0, padx=12, pady=(2, 8))

    for widget in (tarjeta, marco_img, imagen, badge, nombre, marca, precio, disponibilidad):
        widget.bind("<Button-1>", lambda event, p=producto: abrir_detalle_producto(p))

    if sesion_actual["rol"] == "Administrador":
        btn_editar = ctk.CTkButton(
            tarjeta, text="✏️", width=34, height=34, corner_radius=8,
            fg_color=ACENTO, hover_color=AZUL, text_color=PRINCIPAL,
            font=("Arial", 15),
            command=lambda p=producto: abrir_editor_producto(p)
        )
        btn_editar.place(relx=0.94, rely=0.04, anchor="ne")


def mostrar_productos(lista_productos):
    global productos_mostrados_actuales
    productos_mostrados_actuales = list(lista_productos)

    for widget in catalogo.winfo_children():
        widget.destroy()

    cols = columnas_actuales
    for c in range(4):
        catalogo.grid_columnconfigure(c, weight=1 if c < cols else 0)

    # BANNER PRINCIPAL
    banner = ctk.CTkFrame(catalogo, corner_radius=16, fg_color=PRINCIPAL)
    banner.grid(row=0, column=0, columnspan=cols, padx=15, pady=(15, 10), sticky="ew")
    banner.grid_columnconfigure(0, weight=1)

    ctk.CTkLabel(
        banner, text="NUEVA TEMPORADA 2026",
        font=("Arial", 11, "bold"), text_color=ACENTO
    ).grid(row=0, column=0, padx=25, pady=(18, 0), sticky="w")

    ctk.CTkLabel(
        banner, text="DEJA HUELLA CON CADA PISADA.",
        font=("Arial", 24 if cols > 1 else 18, "bold"), text_color="white",
        wraplength=700 if cols > 1 else 300, justify="left"
    ).grid(row=1, column=0, padx=25, pady=(2, 4), sticky="w")

    ctk.CTkLabel(
        banner, text="Encuentra los mejores pares originales con envío rápido a todo México.",
        font=("Arial", 13), text_color="#D0D5DD",
        wraplength=650 if cols > 1 else 300, justify="left"
    ).grid(row=2, column=0, padx=25, pady=(0, 18), sticky="w")

    # TÍTULO CATÁLOGO
    ctk.CTkLabel(
        catalogo, text=f"Catálogo ({len(lista_productos)} modelos)",
        font=("Arial", 20, "bold"), text_color=PRINCIPAL
    ).grid(row=1, column=0, columnspan=cols, sticky="w", padx=20, pady=(6, 8))

    if len(lista_productos) == 0:
        ctk.CTkLabel(catalogo, text="No encontramos tenis con ese filtro :(", font=("Arial", 16, "bold")).grid(row=2, column=0, columnspan=cols, pady=30)

    for i, producto in enumerate(lista_productos):
        fila = (i // cols) + 2
        columna = i % cols
        crear_tarjeta(catalogo, producto, fila, columna)

    # BANNER INFERIOR
    fila_banner = ((len(lista_productos) + cols - 1) // cols) + 2
    banner_inferior = ctk.CTkFrame(catalogo, height=70, corner_radius=12, fg_color=ACENTO)
    banner_inferior.grid(row=fila_banner, column=0, columnspan=cols, padx=15, pady=20, sticky="ew")
    banner_inferior.grid_propagate(False)

    ctk.CTkLabel(
        banner_inferior,
        text="✨ DELUSNEAKERS | Envío gratis en compras mayores a $1,999 MXN",
        font=("Arial", 14 if cols > 1 else 12, "bold"),
        text_color=PRINCIPAL, wraplength=700 if cols > 1 else 300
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

encabezado = ctk.CTkFrame(app, height=64, corner_radius=12, fg_color="white", border_width=1, border_color=BORDES)
encabezado.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 6))
encabezado.grid_columnconfigure(2, weight=1)

btn_menu = ctk.CTkButton(encabezado, text="☰", width=42, height=36, fg_color=PRINCIPAL, hover_color=AZUL, command=menu)
btn_menu.grid(row=0, column=0, padx=(10, 6), pady=10)

buscar = ctk.CTkEntry(encabezado, placeholder_text="Buscar tenis o marca...", height=36, width=180, corner_radius=10)
buscar.grid(row=0, column=1, padx=6, pady=10)
buscar.bind("<Return>", lambda event: buscar_productos())

titulo = ctk.CTkLabel(encabezado, text="DeluSneakers", font=("Arial", 24, "bold"), text_color=PRINCIPAL, cursor="hand2")
titulo.grid(row=0, column=2, padx=10, pady=10)
titulo.bind("<Button-1>", lambda event: cambiar_pantalla(pantalla_tienda))

btn_admin = ctk.CTkButton(
    encabezado, text="Panel Admin", width=92, height=36,
    fg_color=AZUL, hover_color=PRINCIPAL, text_color="white",
    command=lambda: cambiar_pantalla(pantalla_admin)
)

btn_login = ctk.CTkButton(
    encabezado, text="Iniciar sesión", width=100, height=36,
    fg_color=PRINCIPAL, hover_color=AZUL, text_color="white",
    command=lambda: cambiar_pantalla(pantalla_login)
)
btn_login.grid(row=0, column=4, padx=4, pady=10)

btn_cerrar_sesion = ctk.CTkButton(
    encabezado, text="Salir", width=65, height=36,
    fg_color="#D9534F", hover_color="#C9302C", text_color="white",
    command=cerrar_sesion
)

btn_carrito = ctk.CTkButton(
    encabezado, text="🛒 (0)", width=72, height=36,
    fg_color=ACENTO, hover_color=AZUL, text_color=PRINCIPAL,
    font=("Arial", 13, "bold"), command=abrir_carrito
)
btn_carrito.grid(row=0, column=6, padx=(4, 10), pady=10)

cuerpo = ctk.CTkFrame(app, corner_radius=0, fg_color="transparent")
cuerpo.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
cuerpo.grid_columnconfigure(0, weight=1)
cuerpo.grid_rowconfigure(0, weight=1)

contenido = ctk.CTkFrame(cuerpo, corner_radius=14, fg_color=BLOQUES_CLAROS)
contenido.grid(row=0, column=0, sticky="nsew")
contenido.grid_columnconfigure(0, weight=1)
contenido.grid_rowconfigure(0, weight=1)

########### PANTALLA TIENDA ################
pantalla_tienda = ctk.CTkFrame(contenido, fg_color="transparent")
pantalla_tienda.grid(row=0, column=0, sticky="nsew")
pantalla_tienda.grid_columnconfigure(0, weight=1)
pantalla_tienda.grid_rowconfigure(0, weight=1)

catalogo = ctk.CTkScrollableFrame(pantalla_tienda, fg_color="transparent")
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
    pantalla_login, width=350, height=510, corner_radius=20,
    fg_color=FONDO, border_width=2, border_color=PRINCIPAL
)
tarjeta_login.place(relx=0.5, rely=0.5, anchor="center")
tarjeta_login.pack_propagate(False)

ctk.CTkLabel(tarjeta_login, text="👟", font=("Arial", 56)).pack(pady=(22, 0))
ctk.CTkLabel(tarjeta_login, text="Iniciar Sesión", text_color=PRINCIPAL, font=("Arial", 26, "bold")).pack(pady=(4, 0))
ctk.CTkLabel(tarjeta_login, text="Bienvenido de vuelta, ya quiero ver tus patas", text_color=TEXTO_SECUNDARIO, font=("Arial", 12)).pack(pady=(0, 14))

entry_usuario = ctk.CTkEntry(
    tarjeta_login, placeholder_text="Usuario",
    width=270, height=40, corner_radius=10, border_width=2,
    fg_color="white", border_color=BORDES
)
entry_usuario.pack(pady=8)

entry_password = ctk.CTkEntry(
    tarjeta_login, placeholder_text="Contraseña", show="*",
    width=270, height=40, corner_radius=10, border_width=2,
    fg_color="white", border_color=BORDES
)
entry_password.pack(pady=8)
entry_password.bind("<Return>", lambda event: validar_login())

lbl_mensaje_login = ctk.CTkLabel(tarjeta_login, text="", font=("Arial", 12))
lbl_mensaje_login.pack(pady=4)

btn_ingresar = ctk.CTkButton(
    tarjeta_login, text="Ingresar", command=validar_login,
    width=270, height=42, corner_radius=10,
    fg_color=PRINCIPAL, hover_color=AZUL, text_color="white",
    font=("Arial", 14, "bold")
)
btn_ingresar.pack(pady=(8, 6))

btn_ir_registro = ctk.CTkButton(
    tarjeta_login, text="Crear cuenta nueva",
    command=lambda: cambiar_pantalla(pantalla_registro),
    width=270, height=34, corner_radius=10,
    fg_color="transparent", text_color=AZUL, hover_color=BLOQUES_CLAROS,
    font=("Arial", 13, "bold")
)
btn_ir_registro.pack(pady=4)

btn_volver = ctk.CTkButton(
    tarjeta_login, text="Volver a la Tienda",
    command=lambda: cambiar_pantalla(pantalla_tienda),
    width=270, height=38, corner_radius=10,
    fg_color="transparent", border_width=2, border_color=BORDES,
    text_color=PRINCIPAL, hover_color=BLOQUES_CLAROS
)
btn_volver.pack(pady=6)

########### PANTALLA REGISTRO ################
pantalla_registro = ctk.CTkFrame(contenido, fg_color="transparent")

tarjeta_registro = ctk.CTkFrame(
    pantalla_registro, width=350, height=460, corner_radius=20,
    fg_color=FONDO, border_width=2, border_color=PRINCIPAL
)
tarjeta_registro.place(relx=0.5, rely=0.5, anchor="center")
tarjeta_registro.pack_propagate(False)

ctk.CTkLabel(tarjeta_registro, text="👟", font=("Arial", 50)).pack(pady=(25, 0))
ctk.CTkLabel(tarjeta_registro, text="Registro de Cliente", text_color=PRINCIPAL, font=("Arial", 24, "bold")).pack(pady=(5, 15))

entry_reg_user = ctk.CTkEntry(
    tarjeta_registro, placeholder_text="Nuevo usuario",
    width=270, height=40, corner_radius=10, border_width=2,
    fg_color="white", border_color=BORDES
)
entry_reg_user.pack(pady=8)

entry_reg_pass = ctk.CTkEntry(
    tarjeta_registro, placeholder_text="Contraseña", show="*",
    width=270, height=40, corner_radius=10, border_width=2,
    fg_color="white", border_color=BORDES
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
    width=270, height=42, corner_radius=10,
    fg_color=PRINCIPAL, hover_color=AZUL, text_color="white",
    font=("Arial", 14, "bold")
).pack(pady=(10, 8))

ctk.CTkButton(
    tarjeta_registro, text="Volver a Iniciar Sesión",
    command=lambda: cambiar_pantalla(pantalla_login),
    width=270, height=38, corner_radius=10,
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
    header_admin, text="Panel de Administración",
    font=("Arial", 22, "bold"), text_color=PRINCIPAL
).grid(row=0, column=0, sticky="w")

ctk.CTkButton(
    header_admin, text="Ver Tienda", width=110,
    fg_color=PRINCIPAL, hover_color=AZUL,
    command=lambda: cambiar_pantalla(pantalla_tienda)
).grid(row=0, column=1, sticky="e")

form_admin = ctk.CTkFrame(pantalla_admin, fg_color=FONDO, corner_radius=10)
form_admin.grid(row=1, column=0, padx=20, pady=(0, 15), sticky="ew")

entry_adm_nombre = ctk.CTkEntry(form_admin, placeholder_text="Modelo", width=180)
entry_adm_nombre.grid(row=0, column=0, padx=6, pady=12)

entry_adm_marca = ctk.CTkEntry(form_admin, placeholder_text="Marca", width=130)
entry_adm_marca.grid(row=0, column=1, padx=6, pady=12)

entry_adm_cat = ctk.CTkEntry(form_admin, placeholder_text="Categoría", width=130)
entry_adm_cat.grid(row=0, column=2, padx=6, pady=12)

entry_adm_precio = ctk.CTkEntry(form_admin, placeholder_text="Precio", width=100)
entry_adm_precio.grid(row=0, column=3, padx=6, pady=12)

entry_adm_stock = ctk.CTkEntry(form_admin, placeholder_text="Stock", width=80)
entry_adm_stock.grid(row=0, column=4, padx=6, pady=12)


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
    form_admin, text="+ Agregar", width=95,
    fg_color=PRINCIPAL, hover_color=AZUL, command=admin_agregar
).grid(row=0, column=5, padx=8, pady=12)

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
        fila = ctk.CTkFrame(lista_admin_frame, fg_color="white")
        fila.pack(fill="x", padx=10, pady=4)
        texto = f"#{prod['id_producto']} | {prod['nombre_producto']} - {prod['marca']} | ${float(prod['precio']):,.2f} | Stock: {prod['stock_total']}"
        ctk.CTkLabel(fila, text=texto, font=("Arial", 13)).pack(side="left", padx=15, pady=8)
        ctk.CTkButton(
            fila, text="Eliminar", width=75,
            fg_color="#D9534F", hover_color="#C9302C",
            command=lambda idx=i: admin_eliminar(idx)
        ).pack(side="right", padx=8, pady=6)
        ctk.CTkButton(
            fila, text="✏️ Editar", width=75,
            fg_color=AZUL, hover_color=PRINCIPAL,
            command=lambda p=prod: abrir_editor_producto(p)
        ).pack(side="right", padx=4, pady=6)


########### MENÚ LATERAL ################
menu_lateral = ctk.CTkFrame(cuerpo, width=250, corner_radius=12, fg_color=TARJETAS, border_color=BORDES)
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

########### DETECTOR RESPONSIVO (ESCRITORIO / TABLET / CELULAR) ############
_trabajo_resize = None


def ajustar_responsivo(event):
    global _trabajo_resize
    if event.widget is not app:
        return
    if _trabajo_resize:
        app.after_cancel(_trabajo_resize)
    _trabajo_resize = app.after(120, aplicar_cambios_tamano)


def aplicar_cambios_tamano():
    global columnas_actuales
    ancho = app.winfo_width()

    if ancho < 620:
        nuevas_cols = 1
        titulo.grid_forget()
        buscar.configure(width=125)
    elif ancho < 980:
        nuevas_cols = 2
        titulo.grid(row=0, column=2, padx=8, pady=10)
        buscar.configure(width=160)
    else:
        nuevas_cols = 4
        titulo.grid(row=0, column=2, padx=10, pady=10)
        buscar.configure(width=200)

    if hasattr(pantalla_detalle, "actualizar_disposicion"):
        pantalla_detalle.actualizar_disposicion(es_movil=(nuevas_cols == 1))

    if nuevas_cols != columnas_actuales:
        columnas_actuales = nuevas_cols
        mostrar_productos(productos_mostrados_actuales)


app.bind("<Configure>", ajustar_responsivo)

########### INICIO DE APLICACIÓN ################
menu_visible = False


def iniciar_app():
    global menu_visible
    menu_visible = False
    mostrar_productos(productos)
    app.mainloop()


if __name__ == "__main__":
    iniciar_app()