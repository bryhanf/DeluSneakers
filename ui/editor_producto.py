import os
import json
import shutil
from tkinter import filedialog
import customtkinter as ctk
from database.conexionDB import (
    actualizar_producto_bd,
    agregar_producto_bd,
    eliminar_producto_bd,
    obtener_listas_catalogo,
    obtener_tallas_producto,
)

FONDO = "#F6F2EE"
BLOQUES_CLAROS = "#F2F2F2"
BORDES = "#B3B9C1"
ACENTO = "#7CB9F2"
PRINCIPAL = "#323841"
AZUL = "#2F80C8"


class VentanaAgregarProducto(ctk.CTkToplevel):
    def __init__(self, parent, al_guardar_callback):
        super().__init__(parent)
        self.al_guardar_callback = al_guardar_callback
        self.ruta_imagen_origen = None
        self.entries_tallas = {}

        self.title("Nuevo Producto - Administrador")
        self.geometry("480x690")
        self.configure(fg_color=FONDO)
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        marcas, categorias = obtener_listas_catalogo()
        if not marcas:
            marcas = ["Nike de México S.A."]
        if not categorias:
            categorias = ["Casual"]

        contenedor = ctk.CTkFrame(
            self, corner_radius=15, fg_color=BLOQUES_CLAROS,
            border_width=2, border_color=PRINCIPAL
        )
        contenedor.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(
            contenedor, text="Agregar Nuevo Tenis",
            font=("Arial", 21, "bold"), text_color=PRINCIPAL
        ).pack(pady=(15, 10))

        self.entry_nombre = self._crear_campo(contenedor, "Modelo:", "")
        self.opt_marca = self._crear_selector(contenedor, "Marca:", marcas, marcas[0])
        self.opt_categoria = self._crear_selector(contenedor, "Categoría:", categorias, categorias[0])
        self.opt_genero = self._crear_selector(contenedor, "Género:", ["unisex", "masculino", "femenino"], "unisex")
        self.entry_desc = self._crear_campo(contenedor, "Descripción:", "")
        self.entry_precio = self._crear_campo(contenedor, "Precio ($):", "1999.00")

        fila_img = ctk.CTkFrame(contenedor, fg_color="transparent")
        fila_img.pack(fill="x", padx=25, pady=5)
        ctk.CTkLabel(
            fila_img, text="Imagen PNG:", width=115, anchor="w",
            font=("Arial", 12, "bold"), text_color=PRINCIPAL
        ).pack(side="left")
        self.btn_img = ctk.CTkButton(
            fila_img, text="Seleccionar imagen...", width=235, height=34,
            fg_color="white", border_width=1, border_color=BORDES,
            text_color=PRINCIPAL, hover_color=ACENTO,
            command=self.seleccionar_imagen
        )
        self.btn_img.pack(side="right")

        ctk.CTkLabel(
            contenedor, text="Stock inicial por talla (MX):",
            font=("Arial", 13, "bold"), text_color=PRINCIPAL
        ).pack(anchor="w", padx=25, pady=(10, 4))

        grid_tallas = ctk.CTkFrame(contenedor, fg_color="white", corner_radius=10, border_width=1, border_color=BORDES)
        grid_tallas.pack(fill="x", padx=25, pady=4)

        tallas_default = ["22", "23", "24", "25", "26", "27", "28", "29", "30"]
        for i, talla in enumerate(tallas_default):
            celda = ctk.CTkFrame(grid_tallas, fg_color="transparent")
            celda.grid(row=i // 3, column=i % 3, padx=10, pady=6)

            ctk.CTkLabel(
                celda, text=f"Talla {talla}:", width=55, anchor="w",
                font=("Arial", 11, "bold"), text_color=PRINCIPAL
            ).pack(side="left")

            ent = ctk.CTkEntry(celda, width=48, height=28, justify="center")
            ent.insert(0, "0")
            ent.pack(side="left", padx=(4, 0))
            self.entries_tallas[talla] = ent

        self.lbl_error = ctk.CTkLabel(
            contenedor, text="", text_color="red", font=("Arial", 12), wraplength=390
        )
        self.lbl_error.pack(pady=4)

        botones = ctk.CTkFrame(contenedor, fg_color="transparent")
        botones.pack(pady=(6, 12))

        ctk.CTkButton(
            botones, text="Guardar Producto", width=165, height=38,
            fg_color=PRINCIPAL, hover_color=AZUL, font=("Arial", 13, "bold"),
            command=self.guardar_nuevo
        ).pack(side="left", padx=8)

        ctk.CTkButton(
            botones, text="Cancelar", width=115, height=38,
            fg_color="transparent", border_width=2, border_color=BORDES,
            text_color=PRINCIPAL, hover_color=FONDO, command=self.destroy
        ).pack(side="left", padx=8)

    def _crear_campo(self, parent, etiqueta, valor_inicial):
        fila = ctk.CTkFrame(parent, fg_color="transparent")
        fila.pack(fill="x", padx=25, pady=4)
        ctk.CTkLabel(
            fila, text=etiqueta, width=115, anchor="w",
            font=("Arial", 12, "bold"), text_color=PRINCIPAL
        ).pack(side="left")
        entry = ctk.CTkEntry(
            fila, width=235, height=32, corner_radius=8,
            fg_color="white", border_color=BORDES
        )
        if valor_inicial:
            entry.insert(0, valor_inicial)
        entry.pack(side="right")
        return entry

    def _crear_selector(self, parent, etiqueta, opciones, valor_inicial):
        fila = ctk.CTkFrame(parent, fg_color="transparent")
        fila.pack(fill="x", padx=25, pady=4)
        ctk.CTkLabel(
            fila, text=etiqueta, width=115, anchor="w",
            font=("Arial", 12, "bold"), text_color=PRINCIPAL
        ).pack(side="left")
        selector = ctk.CTkOptionMenu(
            fila, values=opciones, width=235, height=32, corner_radius=8,
            fg_color="white", button_color=PRINCIPAL, button_hover_color=AZUL, text_color=PRINCIPAL
        )
        selector.set(valor_inicial)
        selector.pack(side="right")
        return selector

    def seleccionar_imagen(self):
        ruta = filedialog.askopenfilename(
            title="Selecciona la imagen del tenis",
            filetypes=[("Imágenes PNG/JPG", "*.png *.jpg *.jpeg")]
        )
        if ruta:
            self.ruta_imagen_origen = ruta
            self.btn_img.configure(text=os.path.basename(ruta)[:26])

    def _guardar_imagen_local(self, nombre_modelo):
        if not self.ruta_imagen_origen:
            return
        raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        carpeta_imgs = os.path.join(raiz, "assets", "imgs")
        os.makedirs(carpeta_imgs, exist_ok=True)

        nombre_archivo = os.path.basename(self.ruta_imagen_origen)
        destino = os.path.join(carpeta_imgs, nombre_archivo)
        if os.path.abspath(self.ruta_imagen_origen) != os.path.abspath(destino):
            shutil.copy2(self.ruta_imagen_origen, destino)

        ruta_json = os.path.join(raiz, "assets", "imagenes_extra.json")
        extras = {}
        if os.path.exists(ruta_json):
            with open(ruta_json, "r", encoding="utf-8") as f:
                extras = json.load(f)
        extras[nombre_modelo.lower()] = f"assets/imgs/{nombre_archivo}"
        with open(ruta_json, "w", encoding="utf-8") as f:
            json.dump(extras, f, indent=4, ensure_ascii=False)

    def guardar_nuevo(self):
        nombre = self.entry_nombre.get().strip()
        marca = self.opt_marca.get()
        categoria = self.opt_categoria.get()
        genero = self.opt_genero.get()
        descripcion = self.entry_desc.get().strip() or "Calzado deportivo DeluSneakers"

        if not nombre:
            self.lbl_error.configure(text="El nombre del modelo es obligatorio")
            return

        try:
            precio = float(self.entry_precio.get().strip())
            if precio <= 0:
                raise ValueError
        except ValueError:
            self.lbl_error.configure(text="Ingresa un precio mayor a 0")
            return

        tallas_stock = {}
        try:
            for talla, entry in self.entries_tallas.items():
                cant = int(entry.get().strip() or "0")
                if cant < 0:
                    raise ValueError
                tallas_stock[talla] = cant
        except ValueError:
            self.lbl_error.configure(text="Las cantidades por talla deben ser números enteros positivos")
            return

        exito, mensaje = agregar_producto_bd(nombre, marca, categoria, genero, descripcion, precio, tallas_stock)
        if not exito:
            self.lbl_error.configure(text=mensaje)
            return

        self._guardar_imagen_local(nombre)
        self.al_guardar_callback()
        self.destroy()


class VentanaEditarProducto(ctk.CTkToplevel):
    def __init__(self, parent, producto, al_guardar_callback):
        super().__init__(parent)
        self.producto = producto
        self.al_guardar_callback = al_guardar_callback
        self.confirmado_eliminar = False
        self.entries_tallas = {}

        self.title(f"Editar: {producto['nombre_producto']}")
        self.geometry("490x690")
        self.configure(fg_color=FONDO)
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        marcas, categorias = obtener_listas_catalogo()
        if not marcas:
            marcas = [producto["marca"]]
        if not categorias:
            categorias = [producto.get("categoria", "Casual")]

        contenedor = ctk.CTkFrame(
            self, corner_radius=15, fg_color=BLOQUES_CLAROS,
            border_width=2, border_color=PRINCIPAL
        )
        contenedor.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(
            contenedor, text="Editar Producto y Tallas (BD)",
            font=("Arial", 20, "bold"), text_color=PRINCIPAL
        ).pack(pady=(15, 10))

        self.entry_nombre = self._crear_campo(contenedor, "Modelo:", producto["nombre_producto"])
        self.opt_marca = self._crear_selector(contenedor, "Marca:", marcas, producto["marca"])
        self.opt_categoria = self._crear_selector(contenedor, "Categoría:", categorias, producto.get("categoria", "Casual"))
        self.entry_desc = self._crear_campo(contenedor, "Descripción:", producto.get("descripcion_producto") or "")
        self.entry_precio = self._crear_campo(contenedor, "Precio ($):", str(producto["precio"]))

        ctk.CTkLabel(
            contenedor, text="Inventario por talla (MX):",
            font=("Arial", 13, "bold"), text_color=PRINCIPAL
        ).pack(anchor="w", padx=25, pady=(10, 4))

        self.scroll_tallas = ctk.CTkScrollableFrame(
            contenedor, height=145, fg_color="white", corner_radius=10,
            border_width=1, border_color=BORDES
        )
        self.scroll_tallas.pack(fill="x", padx=25, pady=4)

        tallas_bd = obtener_tallas_producto(producto["id_producto"])
        if not tallas_bd:
            tallas_bd = [{"talla": t, "stock": 0} for t in ["25", "26", "27", "28"]]

        for item_t in tallas_bd:
            self._agregar_fila_talla(item_t["talla"], item_t["stock"])

        # Barra para agregar una talla nueva a este producto
        barra_nueva_talla = ctk.CTkFrame(contenedor, fg_color="transparent")
        barra_nueva_talla.pack(fill="x", padx=25, pady=(6, 4))

        ctk.CTkLabel(
            barra_nueva_talla, text="Nueva talla:", font=("Arial", 12, "bold"), text_color=PRINCIPAL
        ).pack(side="left")

        self.entry_nueva_talla = ctk.CTkEntry(
            barra_nueva_talla, placeholder_text="Ej. 27.5", width=75, height=30
        )
        self.entry_nueva_talla.pack(side="left", padx=6)

        self.entry_nuevo_stock = ctk.CTkEntry(
            barra_nueva_talla, placeholder_text="Cant.", width=65, height=30
        )
        self.entry_nuevo_stock.pack(side="left", padx=4)

        ctk.CTkButton(
            barra_nueva_talla, text="+ Agregar talla", width=110, height=30,
            fg_color=AZUL, hover_color=PRINCIPAL, font=("Arial", 12, "bold"),
            command=self._anadir_talla_a_lista
        ).pack(side="right")

        self.lbl_error = ctk.CTkLabel(
            contenedor, text="", text_color="red", font=("Arial", 12), wraplength=400
        )
        self.lbl_error.pack(pady=4)

        botones_frame = ctk.CTkFrame(contenedor, fg_color="transparent")
        botones_frame.pack(pady=(6, 6))

        ctk.CTkButton(
            botones_frame, text="Guardar en BD", width=165, height=38,
            fg_color=PRINCIPAL, hover_color=AZUL, font=("Arial", 13, "bold"),
            command=self.guardar_cambios
        ).pack(side="left", padx=8)

        ctk.CTkButton(
            botones_frame, text="Cancelar", width=115, height=38,
            fg_color="transparent", border_width=2, border_color=BORDES,
            text_color=PRINCIPAL, hover_color=FONDO, command=self.destroy
        ).pack(side="left", padx=8)

        self.btn_eliminar = ctk.CTkButton(
            contenedor, text="Eliminar producto", width=296, height=34,
            fg_color="#D9534F", hover_color="#C9302C", font=("Arial", 12, "bold"),
            command=self.eliminar_producto
        )
        self.btn_eliminar.pack(pady=(6, 12))

    def _agregar_fila_talla(self, talla, stock):
        talla_str = str(talla).strip()
        if talla_str in self.entries_tallas:
            self.entries_tallas[talla_str].delete(0, "end")
            self.entries_tallas[talla_str].insert(0, str(stock))
            return

        idx = len(self.entries_tallas)
        celda = ctk.CTkFrame(self.scroll_tallas, fg_color="transparent")
        celda.grid(row=idx // 2, column=idx % 2, padx=14, pady=5, sticky="w")

        ctk.CTkLabel(
            celda, text=f"Talla {talla_str} MX:", width=85, anchor="w",
            font=("Arial", 12, "bold"), text_color=PRINCIPAL
        ).pack(side="left")

        entry = ctk.CTkEntry(celda, width=65, height=28, justify="center")
        entry.insert(0, str(stock))
        entry.pack(side="left", padx=(4, 0))
        self.entries_tallas[talla_str] = entry

    def _anadir_talla_a_lista(self):
        talla = self.entry_nueva_talla.get().strip()
        cant_txt = self.entry_nuevo_stock.get().strip() or "0"
        if not talla:
            self.lbl_error.configure(text="Escribe el número de talla a agregar")
            return
        try:
            float(talla)
            cant = int(cant_txt)
            if cant < 0:
                raise ValueError
        except ValueError:
            self.lbl_error.configure(text="La talla debe ser numérica (ej. 27.5) y la cantidad entera")
            return

        self.lbl_error.configure(text="")
        self._agregar_fila_talla(talla, cant)
        self.entry_nueva_talla.delete(0, "end")
        self.entry_nuevo_stock.delete(0, "end")

    def _crear_campo(self, parent, etiqueta, valor_inicial):
        fila = ctk.CTkFrame(parent, fg_color="transparent")
        fila.pack(fill="x", padx=25, pady=4)
        ctk.CTkLabel(
            fila, text=etiqueta, width=115, anchor="w",
            font=("Arial", 12, "bold"), text_color=PRINCIPAL
        ).pack(side="left")
        entry = ctk.CTkEntry(
            fila, width=245, height=32, corner_radius=8,
            fg_color="white", border_color=BORDES
        )
        entry.insert(0, valor_inicial)
        entry.pack(side="right")
        return entry

    def _crear_selector(self, parent, etiqueta, opciones, valor_inicial):
        fila = ctk.CTkFrame(parent, fg_color="transparent")
        fila.pack(fill="x", padx=25, pady=4)
        ctk.CTkLabel(
            fila, text=etiqueta, width=115, anchor="w",
            font=("Arial", 12, "bold"), text_color=PRINCIPAL
        ).pack(side="left")
        selector = ctk.CTkOptionMenu(
            fila, values=opciones, width=245, height=32, corner_radius=8,
            fg_color="white", button_color=PRINCIPAL, button_hover_color=AZUL, text_color=PRINCIPAL
        )
        if valor_inicial in opciones:
            selector.set(valor_inicial)
        selector.pack(side="right")
        return selector

    def guardar_cambios(self):
        nombre = self.entry_nombre.get().strip()
        marca = self.opt_marca.get()
        categoria = self.opt_categoria.get()
        descripcion = self.entry_desc.get().strip()

        if not nombre:
            self.lbl_error.configure(text="El modelo es obligatorio")
            return

        try:
            precio = float(self.entry_precio.get().strip())
            if precio <= 0:
                raise ValueError
        except ValueError:
            self.lbl_error.configure(text="El precio debe ser un número mayor a 0")
            return

        tallas_stock = {}
        try:
            for talla, entry in self.entries_tallas.items():
                cant = int(entry.get().strip() or "0")
                if cant < 0:
                    raise ValueError
                tallas_stock[talla] = cant
        except ValueError:
            self.lbl_error.configure(text="Las existencias por talla deben ser números enteros válidos")
            return

        exito, mensaje = actualizar_producto_bd(
            self.producto["id_producto"], nombre, marca, categoria, descripcion, precio, tallas_stock
        )

        if not exito:
            self.lbl_error.configure(text=mensaje)
            return

        self.al_guardar_callback()
        self.destroy()

    def eliminar_producto(self):
        if not self.confirmado_eliminar:
            self.confirmado_eliminar = True
            self.btn_eliminar.configure(text="Clic de nuevo para confirmar borrado")
            return

        exito, mensaje = eliminar_producto_bd(self.producto["id_producto"])
        if not exito:
            self.lbl_error.configure(text=mensaje)
            self.confirmado_eliminar = False
            self.btn_eliminar.configure(text="Eliminar producto")
            return

        self.al_guardar_callback()
        self.destroy()