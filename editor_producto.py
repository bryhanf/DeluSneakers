import customtkinter as ctk

FONDO = "#F6F2EE"
BLOQUES_CLAROS = "#F2F2F2"
BORDES = "#B3B9C1"
PRINCIPAL = "#323841"
AZUL = "#2F80C8"


class VentanaEditarProducto(ctk.CTkToplevel):
    def __init__(self, parent, producto, al_guardar_callback):
        super().__init__(parent)
        self.producto = producto
        self.al_guardar_callback = al_guardar_callback

        self.title(f"Editar: {producto['nombre_producto']}")
        self.geometry("420x470")
        self.configure(fg_color=FONDO)
        self.resizable(False, False)

        # Mantener ventana al frente y bloquear clics atrás mientras se edita
        self.transient(parent)
        self.grab_set()

        contenedor = ctk.CTkFrame(
            self, corner_radius=15, fg_color=BLOQUES_CLAROS,
            border_width=2, border_color=PRINCIPAL
        )
        contenedor.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(
            contenedor, text="✏️ Editar Producto",
            font=("Arial", 22, "bold"), text_color=PRINCIPAL
        ).pack(pady=(20, 15))

        # Campos prellenados con los datos actuales del tenis
        self.entry_nombre = self._crear_campo(contenedor, "Modelo:", producto["nombre_producto"])
        self.entry_marca = self._crear_campo(contenedor, "Marca:", producto["marca"])
        self.entry_categoria = self._crear_campo(contenedor, "Categoría:", producto.get("categoria", "General"))
        self.entry_precio = self._crear_campo(contenedor, "Precio ($):", str(producto["precio"]))
        self.entry_stock = self._crear_campo(contenedor, "Stock disponible:", str(producto.get("stock_total", 0)))

        self.lbl_error = ctk.CTkLabel(contenedor, text="", text_color="red", font=("Arial", 12))
        self.lbl_error.pack(pady=4)

        botones_frame = ctk.CTkFrame(contenedor, fg_color="transparent")
        botones_frame.pack(pady=(10, 15))

        ctk.CTkButton(
            botones_frame, text="Guardar Cambios", width=150, height=38,
            fg_color=PRINCIPAL, hover_color=AZUL, font=("Arial", 13, "bold"),
            command=self.guardar_cambios
        ).pack(side="left", padx=8)

        ctk.CTkButton(
            botones_frame, text="Cancelar", width=110, height=38,
            fg_color="transparent", border_width=2, border_color=BORDES,
            text_color=PRINCIPAL, hover_color=FONDO,
            command=self.destroy
        ).pack(side="left", padx=8)

    def _crear_campo(self, parent, etiqueta, valor_inicial):
        fila = ctk.CTkFrame(parent, fg_color="transparent")
        fila.pack(fill="x", padx=25, pady=5)

        ctk.CTkLabel(
            fila, text=etiqueta, width=115, anchor="w",
            font=("Arial", 12, "bold"), text_color=PRINCIPAL
        ).pack(side="left")

        entry = ctk.CTkEntry(
            fila, width=200, height=34, corner_radius=8,
            fg_color="white", border_color=BORDES
        )
        entry.insert(0, valor_inicial)
        entry.pack(side="right")
        return entry

    def guardar_cambios(self):
        nombre = self.entry_nombre.get().strip()
        marca = self.entry_marca.get().strip()
        categoria = self.entry_categoria.get().strip() or "General"

        if not nombre or not marca:
            self.lbl_error.configure(text="El modelo y la marca son obligatorios")
            return

        try:
            precio = float(self.entry_precio.get().strip())
            stock = int(self.entry_stock.get().strip())
        except ValueError:
            self.lbl_error.configure(text="Precio y stock deben ser números válidos")
            return

        # Actualizar diccionario del producto directamente
        self.producto["nombre_producto"] = nombre
        self.producto["marca"] = marca
        self.producto["categoria"] = categoria
        self.producto["precio"] = precio
        self.producto["stock_total"] = stock

        # Refrescar vistas en GUI.py y cerrar ventana
        self.al_guardar_callback()
        self.destroy()