import os
import customtkinter as ctk
from PIL import Image

FONDO = "#F6F2EE"
TEXTO_SECUNDARIO = "#77726E"
TARJETAS = "#CACBCD"
BORDES = "#B3B9C1"
BLOQUES_CLAROS = "#F2F2F2"
ACENTO = "#7CB9F2"
PRINCIPAL = "#323841"
AZUL = "#2F80C8"


def cargar_ctk_imagen(ruta_relativa, tamano=(180, 180)):
    """Carga un archivo PNG desde assets/imgs y devuelve un CTkImage o None si no existe."""
    if not ruta_relativa:
        return None
    base_dir = os.path.dirname(os.path.abspath(__file__))
    ruta_completa = os.path.join(base_dir, ruta_relativa)
    if os.path.exists(ruta_completa):
        img_pil = Image.open(ruta_completa)
        return ctk.CTkImage(light_image=img_pil, dark_image=img_pil, size=tamano)
    return None


class VistaDetalleProducto(ctk.CTkScrollableFrame):
    def __init__(self, parent, volver_callback, agregar_carrito_callback):
        super().__init__(parent, fg_color="transparent")
        self.volver_callback = volver_callback
        self.agregar_carrito_callback = agregar_carrito_callback
        self.producto_actual = None
        self.talla_seleccionada = None
        self.botones_tallas = {}
        self.modo_movil = None

        self.grid_columnconfigure(0, weight=1)

        # Barra superior con botón volver
        barra_sup = ctk.CTkFrame(self, fg_color="transparent")
        barra_sup.grid(row=0, column=0, padx=20, pady=(12, 5), sticky="ew")

        ctk.CTkButton(
            barra_sup, text="← Volver al catálogo", width=165, height=36,
            corner_radius=10, fg_color=PRINCIPAL, hover_color=AZUL,
            font=("Arial", 13, "bold"), command=self.volver_callback
        ).pack(side="left")

        # Tarjeta principal de detalle
        self.tarjeta_detalle = ctk.CTkFrame(
            self, corner_radius=20, fg_color=FONDO,
            border_width=2, border_color=BORDES
        )
        self.tarjeta_detalle.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")

        # Panel izquierdo/superior: Recuadro blanco para lucir el PNG
        self.panel_img = ctk.CTkFrame(
            self.tarjeta_detalle, corner_radius=16, fg_color="white",
            border_width=1, border_color=BORDES, height=380
        )
        self.panel_img.pack_propagate(False)

        self.lbl_imagen_grande = ctk.CTkLabel(self.panel_img, text="👟", font=("Arial", 140))
        self.lbl_imagen_grande.place(relx=0.5, rely=0.53, anchor="center")

        self.lbl_badge_cat = ctk.CTkLabel(
            self.panel_img, text="CATEGORÍA", font=("Arial", 12, "bold"),
            fg_color=ACENTO, text_color=PRINCIPAL, corner_radius=8, padx=12, pady=4
        )
        self.lbl_badge_cat.place(relx=0.05, rely=0.05, anchor="nw")

        # Panel derecho/inferior: Información, tallas y compra
        self.panel_info = ctk.CTkFrame(self.tarjeta_detalle, fg_color="transparent")

        self.lbl_marca = ctk.CTkLabel(
            self.panel_info, text="MARCA", font=("Arial", 13, "bold"), text_color=AZUL
        )
        self.lbl_marca.pack(anchor="w", pady=(5, 0))

        self.lbl_nombre = ctk.CTkLabel(
            self.panel_info, text="Nombre del Tenis", font=("Arial", 26, "bold"),
            text_color=PRINCIPAL, wraplength=420, justify="left"
        )
        self.lbl_nombre.pack(anchor="w", pady=(2, 8))

        self.lbl_precio = ctk.CTkLabel(
            self.panel_info, text="$0.00 MXN", font=("Arial", 24, "bold"), text_color=PRINCIPAL
        )
        self.lbl_precio.pack(anchor="w", pady=(0, 6))

        self.lbl_stock = ctk.CTkLabel(
            self.panel_info, text="Disponible", font=("Arial", 13, "bold"), text_color="green"
        )
        self.lbl_stock.pack(anchor="w", pady=(0, 14))

        # Selector de tallas
        ctk.CTkLabel(
            self.panel_info, text="Selecciona tu talla (MX):",
            font=("Arial", 14, "bold"), text_color=PRINCIPAL
        ).pack(anchor="w", pady=(4, 8))

        frame_tallas = ctk.CTkFrame(self.panel_info, fg_color="transparent")
        frame_tallas.pack(anchor="w", pady=(0, 16))

        for i, talla in enumerate(["25", "25.5", "26", "26.5", "27", "27.5", "28"]):
            btn = ctk.CTkButton(
                frame_tallas, text=talla, width=48, height=38, corner_radius=8,
                fg_color="white", hover_color=ACENTO,
                border_width=2, border_color=BORDES, text_color=PRINCIPAL,
                font=("Arial", 12, "bold"),
                command=lambda t=talla: self.seleccionar_talla(t)
            )
            btn.grid(row=i // 4, column=i % 4, padx=4, pady=4)
            self.botones_tallas[talla] = btn

        # Selector de cantidad
        frame_cant = ctk.CTkFrame(self.panel_info, fg_color="transparent")
        frame_cant.pack(anchor="w", pady=(4, 14))

        ctk.CTkLabel(
            frame_cant, text="Cantidad:", font=("Arial", 14, "bold"), text_color=PRINCIPAL
        ).pack(side="left", padx=(0, 10))

        self.var_cantidad = ctk.IntVar(value=1)
        ctk.CTkButton(
            frame_cant, text="-", width=34, height=34, fg_color=PRINCIPAL,
            command=lambda: self.cambiar_cantidad(-1)
        ).pack(side="left")

        self.lbl_cantidad = ctk.CTkLabel(
            frame_cant, textvariable=self.var_cantidad, width=40,
            font=("Arial", 15, "bold"), text_color=PRINCIPAL
        )
        self.lbl_cantidad.pack(side="left")

        ctk.CTkButton(
            frame_cant, text="+", width=34, height=34, fg_color=PRINCIPAL,
            command=lambda: self.cambiar_cantidad(1)
        ).pack(side="left")

        self.lbl_estado = ctk.CTkLabel(
            self.panel_info, text="", font=("Arial", 13, "bold"), wraplength=380, justify="left"
        )
        self.lbl_estado.pack(anchor="w", pady=(4, 10))

        self.btn_agregar = ctk.CTkButton(
            self.panel_info, text="🛒 Agregar al carrito", width=260, height=48,
            corner_radius=12, fg_color=PRINCIPAL, hover_color=AZUL,
            text_color="white", font=("Arial", 16, "bold"),
            command=self.confirmar_agregar
        )
        self.btn_agregar.pack(anchor="w", pady=(4, 15))

        self.actualizar_disposicion(es_movil=False)

    def actualizar_disposicion(self, es_movil):
        """Reacomoda la vista en 1 columna (celular) o 2 columnas (escritorio)."""
        if self.modo_movil == es_movil:
            return
        self.modo_movil = es_movil
        self.panel_img.grid_forget()
        self.panel_info.grid_forget()

        if es_movil:
            self.tarjeta_detalle.grid_columnconfigure(0, weight=1)
            self.tarjeta_detalle.grid_columnconfigure(1, weight=0)
            self.panel_img.configure(height=270)
            self.panel_img.grid(row=0, column=0, padx=15, pady=(15, 5), sticky="ew")
            self.panel_info.grid(row=1, column=0, padx=15, pady=(5, 15), sticky="ew")
            self.lbl_nombre.configure(font=("Arial", 21, "bold"), wraplength=310)
        else:
            self.tarjeta_detalle.grid_columnconfigure(0, weight=1)
            self.tarjeta_detalle.grid_columnconfigure(1, weight=1)
            self.panel_img.configure(height=390)
            self.panel_img.grid(row=0, column=0, padx=25, pady=25, sticky="nsew")
            self.panel_info.grid(row=0, column=1, padx=(10, 30), pady=25, sticky="nsew")
            self.lbl_nombre.configure(font=("Arial", 26, "bold"), wraplength=420)

    def cargar_producto(self, producto):
        self.producto_actual = producto
        self.talla_seleccionada = None
        self.var_cantidad.set(1)
        self.lbl_estado.configure(text="")

        for btn in self.botones_tallas.values():
            btn.configure(fg_color="white", border_color=BORDES, text_color=PRINCIPAL)

        tam = (240, 240) if self.modo_movil else (340, 340)
        img_ctk = cargar_ctk_imagen(producto.get("imagen"), tamano=tam)
        if img_ctk:
            self.lbl_imagen_grande.configure(image=img_ctk, text="")
        else:
            self.lbl_imagen_grande.configure(image=None, text="👟")

        self.lbl_marca.configure(text=producto["marca"].upper())
        self.lbl_nombre.configure(text=producto["nombre_producto"])
        self.lbl_badge_cat.configure(text=producto.get("categoria", "General").upper())
        self.lbl_precio.configure(text=f"${float(producto['precio']):,.2f} MXN")

        stock = producto.get("stock_total", 0)
        if stock > 0:
            self.lbl_stock.configure(text=f"En stock: {stock} pares disponibles", text_color="green")
            self.btn_agregar.configure(state="normal", text="🛒 Agregar al carrito")
        else:
            self.lbl_stock.configure(text="Producto agotado", text_color="red")
            self.btn_agregar.configure(state="disabled", text="Sin existencias")

    def seleccionar_talla(self, talla):
        self.talla_seleccionada = talla
        self.lbl_estado.configure(text="")
        for t, btn in self.botones_tallas.items():
            if t == talla:
                btn.configure(fg_color=PRINCIPAL, border_color=AZUL, text_color="white")
            else:
                btn.configure(fg_color="white", border_color=BORDES, text_color=PRINCIPAL)

    def cambiar_cantidad(self, delta):
        if not self.producto_actual:
            return
        max_stock = max(1, self.producto_actual.get("stock_total", 1))
        nueva = self.var_cantidad.get() + delta
        if 1 <= nueva <= max_stock:
            self.var_cantidad.set(nueva)

    def confirmar_agregar(self):
        if not self.talla_seleccionada:
            self.lbl_estado.configure(text="⚠️ Por favor selecciona una talla primero", text_color="red")
            return

        cantidad = self.var_cantidad.get()
        self.agregar_carrito_callback(self.producto_actual, self.talla_seleccionada, cantidad)
        self.lbl_estado.configure(
            text=f"✅ Agregado: {cantidad}x {self.producto_actual['nombre_producto']} (Talla {self.talla_seleccionada})",
            text_color="green"
        )


class VistaCarrito(ctk.CTkFrame):
    def __init__(self, parent, carrito, volver_callback, al_finalizar_compra_callback):
        super().__init__(parent, fg_color="transparent")
        self.carrito = carrito
        self.volver_callback = volver_callback
        self.al_finalizar_compra_callback = al_finalizar_compra_callback

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, padx=20, pady=15, sticky="ew")
        header.grid_columnconfigure(1, weight=1)

        ctk.CTkButton(
            header, text="← Seguir comprando", width=155, height=36,
            corner_radius=10, fg_color=PRINCIPAL, hover_color=AZUL,
            command=self.volver_callback
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            header, text="🛒 Tu Carrito",
            font=("Arial", 22, "bold"), text_color=PRINCIPAL
        ).grid(row=0, column=1, padx=15, sticky="w")

        self.lista_frame = ctk.CTkScrollableFrame(self, fg_color=FONDO, corner_radius=14)
        self.lista_frame.grid(row=1, column=0, padx=20, pady=(0, 12), sticky="nsew")

        footer = ctk.CTkFrame(self, fg_color=FONDO, corner_radius=14)
        footer.grid(row=2, column=0, padx=20, pady=(0, 18), sticky="ew")

        self.lbl_mensaje_compra = ctk.CTkLabel(footer, text="", font=("Arial", 13, "bold"), text_color="green")
        self.lbl_mensaje_compra.pack(side="left", padx=15, pady=15)

        self.btn_comprar = ctk.CTkButton(
            footer, text="Finalizar Compra", width=165, height=42,
            corner_radius=10, fg_color=AZUL, hover_color=PRINCIPAL,
            font=("Arial", 14, "bold"), command=self.finalizar_compra
        )
        self.btn_comprar.pack(side="right", padx=15, pady=15)

        self.lbl_total = ctk.CTkLabel(
            footer, text="Total: $0.00", font=("Arial", 18, "bold"), text_color=PRINCIPAL
        )
        self.lbl_total.pack(side="right", padx=15, pady=15)

    def refrescar(self):
        self.lbl_mensaje_compra.configure(text="")
        for w in self.lista_frame.winfo_children():
            w.destroy()

        if not self.carrito:
            ctk.CTkLabel(
                self.lista_frame, text="Tu carrito está vacío 👟",
                font=("Arial", 18, "bold"), text_color=TEXTO_SECUNDARIO
            ).pack(pady=60)
            self.lbl_total.configure(text="Total: $0.00")
            self.btn_comprar.configure(state="disabled")
            return

        self.btn_comprar.configure(state="normal")
        total_general = 0.0

        for idx, item in enumerate(self.carrito):
            prod = item["producto"]
            subtotal = float(prod["precio"]) * item["cantidad"]
            total_general += subtotal

            fila = ctk.CTkFrame(self.lista_frame, fg_color="white", corner_radius=12, border_width=1, border_color=BORDES)
            fila.pack(fill="x", padx=10, pady=6)

            mini_img = cargar_ctk_imagen(prod.get("imagen"), tamano=(55, 55))
            if mini_img:
                ctk.CTkLabel(fila, image=mini_img, text="").pack(side="left", padx=12, pady=8)
            else:
                ctk.CTkLabel(fila, text="👟", font=("Arial", 28)).pack(side="left", padx=12, pady=10)

            info = (
                f"{prod['nombre_producto']}\n"
                f"Talla: {item['talla']}  •  Cant: {item['cantidad']}  •  Subtotal: ${subtotal:,.2f}"
            )
            ctk.CTkLabel(fila, text=info, font=("Arial", 13, "bold"), text_color=PRINCIPAL, justify="left").pack(side="left", padx=8, pady=8)

            ctk.CTkButton(
                fila, text="Quitar", width=70, fg_color="#D9534F", hover_color="#C9302C",
                command=lambda i=idx: self.eliminar_item(i)
            ).pack(side="right", padx=12, pady=10)

        self.lbl_total.configure(text=f"Total: ${total_general:,.2f}")

    def eliminar_item(self, indice):
        self.carrito.pop(indice)
        self.refrescar()
        self.al_finalizar_compra_callback(solo_actualizar_contador=True)

    def finalizar_compra(self):
        for item in self.carrito:
            prod = item["producto"]
            prod["stock_total"] = max(0, prod.get("stock_total", 0) - item["cantidad"])

        self.carrito.clear()
        self.refrescar()
        self.lbl_mensaje_compra.configure(text="🎉 ¡Compra realizada con éxito!")
        self.al_finalizar_compra_callback(solo_actualizar_contador=False)