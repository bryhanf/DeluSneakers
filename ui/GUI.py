import customtkinter as ctk
from database.conexionDB import obtener_productos, registrar_cliente_bd
from ui.usuarios_manager import validar_credenciales, registrar_nuevo_usuario, usuario_existe
from ui.vista_producto import VistaDetalleProducto, VistaCarrito, cargar_ctk_imagen
from ui.editor_producto import VentanaEditarProducto, VentanaAgregarProducto
from ui.vista_perfil import VistaCuentaUsuario

ctk.set_appearance_mode("light")

# PALETA DE COLORES
FONDO = "#F6F2EE"
TEXTO_SECUNDARIO = "#77726E"
TARJETAS = "#CACBCD"
BORDES = "#B3B9C1"
BLOQUES_CLAROS = "#F2F2F2"
ACENTO = "#7CB9F2"
PRINCIPAL = "#323841"
AZUL = "#2F80C8"


class VentanaLogin(ctk.CTkToplevel):
    def __init__(self, parent, al_autenticar_callback):
        super().__init__(parent)
        self.al_autenticar_callback = al_autenticar_callback
        self.modo_registro = False

        self.title("Iniciar Sesión - DeluSneakers")
        self.geometry("380x360")
        self.configure(fg_color=FONDO)
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        self.marco = ctk.CTkFrame(
            self, corner_radius=15, fg_color=BLOQUES_CLAROS,
            border_width=2, border_color=PRINCIPAL
        )
        self.marco.pack(fill="both", expand=True, padx=20, pady=20)

        self.lbl_titulo = ctk.CTkLabel(
            self.marco, text="Acceso a DeluSneakers",
            font=("Arial", 20, "bold"), text_color=PRINCIPAL
        )
        self.lbl_titulo.pack(pady=(20, 15))

        self.entry_nombre = ctk.CTkEntry(
            self.marco, placeholder_text="Nombre", width=260, height=36
        )

        self.entry_email = ctk.CTkEntry(
            self.marco, placeholder_text="Correo electrónico", width=260, height=38
        )
        self.entry_email.pack(pady=8)

        self.entry_pass = ctk.CTkEntry(
            self.marco, placeholder_text="Contraseña", show="*", width=260, height=38
        )
        self.entry_pass.pack(pady=8)
        self.entry_pass.bind("<Return>", lambda e: self.intentar_login())

        self.frame_extra = ctk.CTkFrame(self.marco, fg_color="transparent")

        self.entry_telefono = ctk.CTkEntry(
            self.frame_extra, placeholder_text="Teléfono (opcional)", width=260, height=36
        )
        self.entry_telefono.pack(pady=6)

        self.entry_direccion = ctk.CTkEntry(
            self.frame_extra, placeholder_text="Dirección (opcional)", width=260, height=36
        )
        self.entry_direccion.pack(pady=6)

        self.lbl_msg = ctk.CTkLabel(
            self.marco, text="", font=("Arial", 12, "bold"), text_color="red", wraplength=280
        )
        self.lbl_msg.pack(pady=5)

        self.btn_entrar = ctk.CTkButton(
            self.marco, text="Entrar", width=260, height=40,
            fg_color=PRINCIPAL, hover_color=AZUL, font=("Arial", 14, "bold"),
            command=self.intentar_login
        )
        self.btn_entrar.pack(pady=(8, 6))

        self.btn_registrar = ctk.CTkButton(
            self.marco, text="Registrar cuenta nueva (Cliente)", width=260, height=32,
            fg_color="transparent", border_width=1, border_color=BORDES, text_color=PRINCIPAL,
            command=self.intentar_registro
        )
        self.btn_registrar.pack(pady=4)

    def intentar_login(self):
        if self.modo_registro:
            self.intentar_registro()
            return
        correo = self.entry_email.get().strip()
        pwd = self.entry_pass.get().strip()
        datos = validar_credenciales(correo, pwd)
        if datos:
            self.al_autenticar_callback(datos)
            self.destroy()
        else:
            self.lbl_msg.configure(text="Correo o contraseña incorrectos", text_color="red")

    def intentar_registro(self):
        if not self.modo_registro:
            self.modo_registro = True
            self.geometry("380x505")
            self.lbl_titulo.configure(text="Registro de Cliente")
            self.lbl_msg.configure(text="")

            self.entry_nombre.pack(before=self.entry_email, pady=6)
            self.entry_email.configure(height=36)
            self.entry_email.pack_configure(pady=6)
            self.entry_pass.configure(height=36)
            self.entry_pass.pack_configure(pady=6)
            self.frame_extra.pack(after=self.entry_pass, pady=0)

            self.btn_entrar.pack_forget()
            self.btn_registrar.configure(
                text="Confirmar registro", fg_color=PRINCIPAL, text_color="white", height=38
            )
            return

        nombre = self.entry_nombre.get().strip()
        correo = self.entry_email.get().strip()
        pwd = self.entry_pass.get().strip()
        telefono = self.entry_telefono.get().strip()
        direccion = self.entry_direccion.get().strip()

        if not nombre or not correo or not pwd:
            self.lbl_msg.configure(text="Nombre, correo y contraseña son obligatorios", text_color="red")
            return

        if "@" not in correo or "." not in correo:
            self.lbl_msg.configure(text="Ingresa un correo electrónico válido", text_color="red")
            return

        if usuario_existe(nombre, correo):
            self.lbl_msg.configure(text="Ese nombre o correo ya está registrado", text_color="red")
            return

        ok_bd, msg_bd = registrar_cliente_bd(nombre, correo, telefono, direccion)
        if not ok_bd:
            self.lbl_msg.configure(text=msg_bd, text_color="red")
            return

        ok_json, msg_json = registrar_nuevo_usuario(nombre, correo, pwd, rol="Cliente")
        if not ok_json:
            self.lbl_msg.configure(text=msg_json, text_color="red")
            return

        self.modo_registro = False
        self.entry_nombre.pack_forget()
        self.frame_extra.pack_forget()
        self.entry_email.configure(height=38)
        self.entry_email.pack_configure(pady=8)
        self.entry_pass.configure(height=38)
        self.entry_pass.pack_configure(pady=8)

        self.geometry("380x360")
        self.lbl_titulo.configure(text="Acceso a DeluSneakers")
        self.btn_entrar.pack(before=self.btn_registrar, pady=(8, 6))
        self.btn_registrar.configure(
            text="Registrar cuenta nueva (Cliente)", fg_color="transparent",
            text_color=PRINCIPAL, height=32
        )
        self.lbl_msg.configure(text="Cliente registrado en BD. Ya puedes entrar", text_color="green")


def iniciar_app():
    app = ctk.CTk()
    app.geometry("1250x720")
    app.title("DeluSneakers.com")
    app.configure(fg_color=FONDO)

    estado = {
        "productos": obtener_productos(),
        "sesion": None,
        "carrito": [],
        "menu_visible": False,
        "menu_usuario_visible": False
    }

    app.grid_rowconfigure(1, weight=1)
    app.grid_columnconfigure(0, weight=1)

    # =========================================================================
    # ENCABEZADO
    # =========================================================================
    encabezado = ctk.CTkFrame(app, height=60, corner_radius=0, fg_color=BLOQUES_CLAROS)
    encabezado.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
    encabezado.grid_columnconfigure(2, weight=1)

    def toggle_menu():
        ocultar_menu_usuario()
        if estado["menu_visible"]:
            menu_lateral.place_forget()
            estado["menu_visible"] = False
        else:
            menu_lateral.place(x=0, y=0, relheight=1)
            menu_lateral.lift()
            estado["menu_visible"] = True

    ctk.CTkButton(
        encabezado, text="Menú", width=55,
        fg_color=PRINCIPAL, hover_color=AZUL, command=toggle_menu
    ).grid(row=0, column=0, padx=10, pady=10)

    cuadro_busqueda = ctk.CTkFrame(encabezado, fg_color="transparent")
    cuadro_busqueda.grid(row=0, column=1, padx=5, pady=10)

    buscar = ctk.CTkEntry(cuadro_busqueda, placeholder_text="Buscar tenis o marca...", width=210, height=35)
    buscar.pack(side="left", padx=(0, 5))

    ctk.CTkButton(
        cuadro_busqueda, text="Buscar", width=65, height=35,
        fg_color=PRINCIPAL, hover_color=AZUL, command=lambda: buscar_productos()
    ).pack(side="left")

    ctk.CTkLabel(
        encabezado, text="DeluSneakers", font=("Arial", 24, "bold"), text_color=PRINCIPAL
    ).grid(row=0, column=2, padx=10, pady=10)

    btn_carrito = ctk.CTkButton(
        encabezado, text="Carrito (0)", width=110,
        fg_color=ACENTO, hover_color=AZUL, text_color=PRINCIPAL, font=("Arial", 12, "bold"),
        command=lambda: mostrar_vista("carrito")
    )
    btn_carrito.grid(row=0, column=3, padx=8, pady=10)

    def ocultar_menu_usuario():
        if estado["menu_usuario_visible"]:
            menu_usuario.place_forget()
            estado["menu_usuario_visible"] = False

    def toggle_menu_usuario():
        if estado["menu_usuario_visible"]:
            ocultar_menu_usuario()
        else:
            menu_usuario.place(relx=1.0, x=-10, y=68, anchor="ne")
            menu_usuario.lift()
            estado["menu_usuario_visible"] = True

    def cerrar_sesion():
        ocultar_menu_usuario()
        estado["sesion"] = None
        btn_login.configure(text="Iniciar sesión", fg_color=PRINCIPAL)
        mostrar_productos(estado["productos"])

    def manejar_login():
        if estado["sesion"]:
            toggle_menu_usuario()
        else:
            VentanaLogin(app, al_autenticar)

    def al_autenticar(datos_usuario):
        estado["sesion"] = datos_usuario
        btn_login.configure(text=f"{datos_usuario['usuario']}  ▾", fg_color=AZUL)
        mostrar_productos(estado["productos"])

    btn_login = ctk.CTkButton(
        encabezado, text="Iniciar sesión", width=130,
        fg_color=PRINCIPAL, hover_color=AZUL, text_color="white",
        font=("Arial", 13, "bold"), command=manejar_login
    )
    btn_login.grid(row=0, column=4, padx=10, pady=10)

    # =========================================================================
    # MENÚ DESPLEGABLE DEL USUARIO
    # =========================================================================
    menu_usuario = ctk.CTkFrame(
        app, width=220, corner_radius=10, fg_color="white",
        border_width=2, border_color=PRINCIPAL
    )

    def abrir_opcion_cuenta(subvista):
        ocultar_menu_usuario()
        if not estado["sesion"]:
            return
        mostrar_vista(subvista)

    opciones_usuario = [
        ("Información del perfil", lambda: abrir_opcion_cuenta("perfil")),
        ("Historial de pedidos", lambda: abrir_opcion_cuenta("pedidos")),
        ("Métodos de pago", lambda: abrir_opcion_cuenta("pagos")),
    ]

    for texto_op, accion_op in opciones_usuario:
        ctk.CTkButton(
            menu_usuario, text=texto_op, anchor="w", width=200, height=34,
            fg_color="transparent", hover_color=BLOQUES_CLAROS,
            text_color=PRINCIPAL, font=("Arial", 13),
            command=accion_op
        ).pack(padx=8, pady=(6, 2), fill="x")

    separador = ctk.CTkFrame(menu_usuario, height=1, fg_color=BORDES)
    separador.pack(fill="x", padx=10, pady=6)

    ctk.CTkButton(
        menu_usuario, text="Cerrar sesión", anchor="w", width=200, height=34,
        fg_color="transparent", hover_color="#FDECEA",
        text_color="#C9302C", font=("Arial", 13, "bold"),
        command=cerrar_sesion
    ).pack(padx=8, pady=(2, 8), fill="x")

    # =========================================================================
    # CUERPO Y VISTAS PRINCIPALES
    # =========================================================================
    cuerpo = ctk.CTkFrame(app, corner_radius=0, fg_color="transparent")
    cuerpo.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
    cuerpo.grid_columnconfigure(0, weight=1)
    cuerpo.grid_rowconfigure(0, weight=1)

    contenido = ctk.CTkFrame(cuerpo, corner_radius=10, fg_color=BLOQUES_CLAROS)
    contenido.grid(row=0, column=0, sticky="nsew")
    contenido.grid_columnconfigure(0, weight=1)
    contenido.grid_rowconfigure(0, weight=1)

    catalogo = ctk.CTkScrollableFrame(contenido, fg_color="transparent")
    catalogo.grid(row=0, column=0, sticky="nsew")

    def recargar_desde_bd():
        estado["productos"] = obtener_productos()
        mostrar_productos(estado["productos"])

    def actualizar_contador_carrito(solo_actualizar_contador=True):
        total_items = sum(item["cantidad"] for item in estado["carrito"])
        btn_carrito.configure(text=f"Carrito ({total_items})")
        if not solo_actualizar_contador:
            recargar_desde_bd()

    def agregar_al_carrito(producto, talla, cantidad):
        for item in estado["carrito"]:
            if item["producto"]["id_producto"] == producto["id_producto"] and item["talla"] == talla:
                item["cantidad"] += cantidad
                actualizar_contador_carrito()
                return
        estado["carrito"].append({"producto": producto, "talla": talla, "cantidad": cantidad})
        actualizar_contador_carrito()

    vista_detalle = VistaDetalleProducto(
        contenido,
        volver_callback=lambda: mostrar_vista("catalogo"),
        agregar_carrito_callback=agregar_al_carrito
    )

    vista_carrito = VistaCarrito(
        contenido,
        carrito=estado["carrito"],
        volver_callback=lambda: mostrar_vista("catalogo"),
        al_finalizar_compra_callback=actualizar_contador_carrito,
        obtener_usuario_actual=lambda: estado["sesion"]["usuario"] if estado["sesion"] else "invitado"
    )

    vista_cuenta = VistaCuentaUsuario(
        contenido,
        volver_callback=lambda: mostrar_vista("catalogo")
    )

    def mostrar_vista(nombre_vista, producto=None):
        ocultar_menu_usuario()
        catalogo.grid_forget()
        vista_detalle.grid_forget()
        vista_carrito.grid_forget()
        vista_cuenta.grid_forget()

        if nombre_vista == "catalogo":
            catalogo.grid(row=0, column=0, sticky="nsew")
        elif nombre_vista == "detalle" and producto:
            vista_detalle.cargar_producto(producto)
            vista_detalle.grid(row=0, column=0, sticky="nsew")
        elif nombre_vista == "carrito":
            vista_carrito.refrescar()
            vista_carrito.grid(row=0, column=0, sticky="nsew")
        elif nombre_vista == "perfil" and estado["sesion"]:
            vista_cuenta.cargar_perfil(estado["sesion"])
            vista_cuenta.grid(row=0, column=0, sticky="nsew")
        elif nombre_vista == "pedidos" and estado["sesion"]:
            vista_cuenta.cargar_historial_pedidos(estado["sesion"])
            vista_cuenta.grid(row=0, column=0, sticky="nsew")
        elif nombre_vista == "pagos" and estado["sesion"]:
            vista_cuenta.cargar_metodos_pago(estado["sesion"])
            vista_cuenta.grid(row=0, column=0, sticky="nsew")

    # =========================================================================
    # TARJETAS Y CATÁLOGO
    # =========================================================================
    def crear_tarjeta(parent, producto, fila, columna):
        es_admin = estado["sesion"] and estado["sesion"]["rol"] == "Administrador"
        alto_tarjeta = 350 if es_admin else 310

        abrir_detalle = lambda e, p=producto: mostrar_vista("detalle", p)

        tarjeta = ctk.CTkFrame(
            parent, corner_radius=10, height=alto_tarjeta,
            fg_color="white", border_width=1, border_color=BORDES,
            cursor="hand2"
        )
        tarjeta.grid(row=fila, column=columna, padx=10, pady=10, sticky="nsew")
        tarjeta.grid_propagate(False)
        tarjeta.grid_columnconfigure(0, weight=1)
        tarjeta.bind("<Button-1>", abrir_detalle)

        img_ctk = cargar_ctk_imagen(producto, tamano=(110, 110))
        if img_ctk:
            lbl_img = ctk.CTkLabel(tarjeta, image=img_ctk, text="", cursor="hand2")
        else:
            lbl_img = ctk.CTkLabel(
                tarjeta, text="[Sin imagen]", font=("Arial", 13, "bold"),
                text_color=TEXTO_SECUNDARIO, cursor="hand2"
            )
        lbl_img.grid(row=0, column=0, padx=10, pady=(12, 4))
        lbl_img.bind("<Button-1>", abrir_detalle)

        lbl_nombre = ctk.CTkLabel(
            tarjeta, text=producto["nombre_producto"], font=("Arial", 13, "bold"),
            text_color=PRINCIPAL, wraplength=210, cursor="hand2"
        )
        lbl_nombre.grid(row=1, column=0, padx=10, pady=(4, 2))
        lbl_nombre.bind("<Button-1>", abrir_detalle)

        lbl_sub = ctk.CTkLabel(
            tarjeta, text=f"{producto['marca']} • {producto.get('categoria', '')}",
            font=("Arial", 11), text_color=TEXTO_SECUNDARIO, cursor="hand2"
        )
        lbl_sub.grid(row=2, column=0, padx=10, pady=2)
        lbl_sub.bind("<Button-1>", abrir_detalle)

        lbl_precio = ctk.CTkLabel(
            tarjeta, text=f"${float(producto['precio']):,.2f}",
            font=("Arial", 14, "bold"), text_color=PRINCIPAL, cursor="hand2"
        )
        lbl_precio.grid(row=3, column=0, padx=10, pady=4)
        lbl_precio.bind("<Button-1>", abrir_detalle)

        stock = producto.get("stock_total", 0)
        txt_stock = f"Disponible ({stock})" if stock > 0 else "Agotado"
        color_stock = "green" if stock > 0 else "red"
        lbl_stock = ctk.CTkLabel(
            tarjeta, text=txt_stock, text_color=color_stock,
            font=("Arial", 12, "bold"), cursor="hand2"
        )
        lbl_stock.grid(row=4, column=0, padx=10, pady=2)
        lbl_stock.bind("<Button-1>", abrir_detalle)

        ctk.CTkButton(
            tarjeta, text="Ver tallas", height=28, fg_color=PRINCIPAL, hover_color=AZUL,
            command=lambda p=producto: mostrar_vista("detalle", p)
        ).grid(row=5, column=0, padx=15, pady=(6, 4), sticky="ew")

        if es_admin:
            ctk.CTkButton(
                tarjeta, text="Editar", height=28, fg_color=AZUL, hover_color=PRINCIPAL,
                command=lambda p=producto: VentanaEditarProducto(app, p, recargar_desde_bd)
            ).grid(row=6, column=0, padx=15, pady=(2, 8), sticky="ew")

    def mostrar_productos(lista_productos):
        mostrar_vista("catalogo")
        for widget in catalogo.winfo_children():
            widget.destroy()

        for col in range(4):
            catalogo.grid_columnconfigure(col, weight=1)

        banner = ctk.CTkFrame(catalogo, height=150, corner_radius=12, fg_color=PRINCIPAL)
        banner.grid(row=0, column=0, columnspan=4, padx=15, pady=15, sticky="ew")
        banner.grid_propagate(False)
        ctk.CTkLabel(
            banner, text="DEJA HUELLA", font=("Arial", 28, "bold"), text_color="white"
        ).grid(row=0, column=0, padx=30, pady=(20, 0), sticky="w")
        ctk.CTkLabel(
            banner, text="CON CADA PISADA.", font=("Arial", 28, "bold"), text_color=ACENTO
        ).grid(row=1, column=0, padx=30, pady=0, sticky="w")

        header_cat = ctk.CTkFrame(catalogo, fg_color="transparent")
        header_cat.grid(row=1, column=0, columnspan=4, sticky="ew", padx=20, pady=(5, 10))
        header_cat.grid_columnconfigure(0, weight=1)

        es_admin = estado["sesion"] and estado["sesion"]["rol"] == "Administrador"
        titulo_txt = "Nuestros productos  [MODO ADMINISTRADOR]" if es_admin else "Nuestros productos"
        ctk.CTkLabel(
            header_cat, text=titulo_txt, font=("Arial", 22, "bold"), text_color=PRINCIPAL
        ).grid(row=0, column=0, sticky="w")

        if es_admin:
            ctk.CTkButton(
                header_cat, text="+ Nuevo Producto", width=155, height=34,
                fg_color="#2E7D32", hover_color="#1B5E20", font=("Arial", 13, "bold"),
                command=lambda: VentanaAgregarProducto(app, recargar_desde_bd)
            ).grid(row=0, column=1, sticky="e")

        if not lista_productos:
            ctk.CTkLabel(
                catalogo, text="No encontramos tenis con ese filtro",
                font=("Arial", 18, "bold")
            ).grid(row=2, column=0, columnspan=4, pady=30)
            return

        for i, prod in enumerate(lista_productos):
            crear_tarjeta(catalogo, prod, (i // 4) + 2, i % 4)

        fila_banner = ((len(lista_productos) + 3) // 4) + 2
        banner_inferior = ctk.CTkFrame(catalogo, height=65, corner_radius=10, fg_color=ACENTO)
        banner_inferior.grid(row=fila_banner, column=0, columnspan=4, padx=15, pady=20, sticky="ew")
        banner_inferior.grid_propagate(False)
        ctk.CTkLabel(
            banner_inferior, text="DELUSNEAKERS | Encuentra tu próximo par",
            font=("Arial", 15, "bold"), text_color=PRINCIPAL
        ).place(relx=0.5, rely=0.5, anchor="center")

    def buscar_productos():
        texto = buscar.get().lower().strip()
        filtrados = [
            p for p in estado["productos"]
            if texto in p["nombre_producto"].lower() or texto in p["marca"].lower()
        ]
        mostrar_productos(filtrados)

    buscar.bind("<Return>", lambda e: buscar_productos())

    # =========================================================================
    # MENÚ LATERAL CON FILTROS
    # =========================================================================
    menu_lateral = ctk.CTkFrame(cuerpo, width=240, corner_radius=10, fg_color=TARJETAS, border_color=BORDES)
    menu_lateral.grid_propagate(False)
    menu_lateral.grid_columnconfigure(0, weight=1)

    enc_menu = ctk.CTkFrame(menu_lateral, fg_color="transparent")
    enc_menu.grid(row=0, column=0, padx=10, pady=(10, 0), sticky="ew")
    enc_menu.grid_columnconfigure(0, weight=1)
    ctk.CTkLabel(
        enc_menu, text="FILTRAR CATÁLOGO", text_color=PRINCIPAL, font=("Arial", 13, "bold")
    ).grid(row=0, column=0, padx=5, sticky="w")
    ctk.CTkButton(
        enc_menu, text="X", width=28, height=28, corner_radius=14,
        fg_color=PRINCIPAL, hover_color=AZUL, command=toggle_menu
    ).grid(row=0, column=1)

    def filtrar_por(campo, valor):
        if valor == "todos":
            mostrar_productos(estado["productos"])
        else:
            filtrados = [
                p for p in estado["productos"]
                if str(p.get(campo, "")).lower() == valor.lower()
            ]
            mostrar_productos(filtrados)
        toggle_menu()

    filtros = [
        ("GENERAL", [("Ver todos", "todos", "todos")]),
        ("GÉNERO", [("Hombre", "genero", "masculino"), ("Mujer", "genero", "femenino"), ("Unisex", "genero", "unisex")]),
        ("CATEGORÍA", [
            ("Casual", "categoria", "Casual"),
            ("Running", "categoria", "Running"),
            ("Basketball", "categoria", "Basketball"),
            ("Skateboarding", "categoria", "Skateboarding")
        ])
    ]

    fila_m = 1
    for titulo_sec, opciones in filtros:
        ctk.CTkLabel(
            menu_lateral, text=titulo_sec, text_color=TEXTO_SECUNDARIO, font=("Arial", 10, "bold")
        ).grid(row=fila_m, column=0, padx=15, pady=(14, 2), sticky="w")
        fila_m += 1
        for etiqueta, campo, val in opciones:
            ctk.CTkButton(
                menu_lateral, text=f"{etiqueta}   ›", anchor="w",
                fg_color="transparent", hover_color=BLOQUES_CLAROS, text_color=PRINCIPAL,
                command=lambda c=campo, v=val: filtrar_por(c, v)
            ).grid(row=fila_m, column=0, padx=10, pady=2, sticky="ew")
            fila_m += 1

    mostrar_productos(estado["productos"])
    app.mainloop()