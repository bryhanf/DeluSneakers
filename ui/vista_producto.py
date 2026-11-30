import os
import json
import random
from tkinter import filedialog
import customtkinter as ctk
from PIL import Image
from database.conexionDB import (
    obtener_tallas_producto,
    obtener_perfil_cliente,
    registrar_compra_completa,
)

FONDO = "#F6F2EE"
TEXTO_SECUNDARIO = "#77726E"
TARJETAS = "#CACBCD"
BORDES = "#B3B9C1"
BLOQUES_CLAROS = "#F2F2F2"
ACENTO = "#7CB9F2"
PRINCIPAL = "#323841"
AZUL = "#2F80C8"

METODOS_PAGO_MAP = {
    "Tarjeta de Débito": "tarjeta_debito",
    "Tarjeta de Crédito": "tarjeta_credito",
    "Transferencia Bancaria": "transferencia",
    "PayPal": "paypal",
    "Efectivo": "efectivo",
}

METODOS_PAGO_INVERSO = {v: k for k, v in METODOS_PAGO_MAP.items()}

MAPA_IMAGENES = {
    "air force 1": "assets/imgs/nikeairforce.png",
    "samba og": "assets/imgs/sambaog.png",
    "all star bota": "assets/imgs/conversechuck.png",
    "all star choclo": "assets/imgs/conversechucklow.png",
    "old skool": "assets/imgs/vansoldskool.png",
    "panda": "assets/imgs/nikedunk.png",
    "university blue": "assets/imgs/nikedunkgreen.png",
    "grey fog": "assets/imgs/nikedunkwhite.png",
    "rose whisper": "assets/imgs/nikedunkpink.png",
    "suede classic (black": "assets/imgs/pumasuede.png",
    "suede classic (peacoat": "assets/imgs/pumasuedetinto.png",
    "jordan 4": "assets/imgs/jordan4.png",
    "spezial": "assets/imgs/spezial.png",
    "chuck taylor 70": "assets/imgs/conversevintage.png",
    "530": "assets/imgs/newbalance530.png",
    "club c": "assets/imgs/rebookclubc.png",
}


def obtener_ruta_imagen(producto):
    if producto.get("imagen"):
        return producto["imagen"]
    nombre = producto.get("nombre_producto", "").lower()

    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ruta_json = os.path.join(raiz, "assets", "imagenes_extra.json")
    if os.path.exists(ruta_json):
        with open(ruta_json, "r", encoding="utf-8") as f:
            extras = json.load(f)
        if nombre in extras:
            return extras[nombre]

    for clave, ruta in MAPA_IMAGENES.items():
        if clave in nombre:
            return ruta
    return None


def cargar_ctk_imagen(producto_o_ruta, tamano=(180, 180)):
    if isinstance(producto_o_ruta, dict):
        ruta_relativa = obtener_ruta_imagen(producto_o_ruta)
    else:
        ruta_relativa = producto_o_ruta

    if not ruta_relativa:
        return None

    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ruta_completa = os.path.join(base_dir, ruta_relativa)

    if os.path.exists(ruta_completa):
        img_pil = Image.open(ruta_completa)
        return ctk.CTkImage(light_image=img_pil, dark_image=img_pil, size=tamano)
    return None


class VentanaRecibo(ctk.CTkToplevel):
    def __init__(self, parent, datos_recibo):
        super().__init__(parent)
        self.datos_recibo = datos_recibo
        self.title(f"Comprobante de Compra - Pedido #{datos_recibo['id_pedido']}")
        self.geometry("490x600")
        self.configure(fg_color=FONDO)
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        contenedor = ctk.CTkFrame(
            self, corner_radius=15, fg_color="white",
            border_width=2, border_color=PRINCIPAL
        )
        contenedor.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(
            contenedor, text="DELUSNEAKERS",
            font=("Arial", 22, "bold"), text_color=PRINCIPAL
        ).pack(pady=(18, 2))

        ctk.CTkLabel(
            contenedor, text="Comprobante Oficial de Compra",
            font=("Arial", 13, "bold"), text_color=AZUL
        ).pack(pady=(0, 12))

        self.texto_recibo = self._construir_texto_recibo()

        caja_texto = ctk.CTkTextbox(
            contenedor, width=410, height=385, corner_radius=10,
            fg_color=BLOQUES_CLAROS, text_color=PRINCIPAL,
            font=("Consolas", 12)
        )
        caja_texto.pack(padx=18, pady=6)
        caja_texto.insert("1.0", self.texto_recibo)
        caja_texto.configure(state="disabled")

        self.lbl_guardado = ctk.CTkLabel(
            contenedor, text="", font=("Arial", 11, "bold"), text_color="green"
        )
        self.lbl_guardado.pack(pady=(4, 2))

        botones = ctk.CTkFrame(contenedor, fg_color="transparent")
        botones.pack(pady=(6, 14))

        ctk.CTkButton(
            botones, text="Guardar recibo (.txt)", width=180, height=38,
            fg_color=PRINCIPAL, hover_color=AZUL, font=("Arial", 13, "bold"),
            command=self.guardar_recibo_txt
        ).pack(side="left", padx=8)

        ctk.CTkButton(
            botones, text="Cerrar", width=110, height=38,
            fg_color="transparent", border_width=2, border_color=BORDES,
            text_color=PRINCIPAL, hover_color=FONDO, command=self.destroy
        ).pack(side="left", padx=8)

    def _construir_texto_recibo(self):
        r = self.datos_recibo
        metodo_legible = r.get("detalle_pago") or METODOS_PAGO_INVERSO.get(r["metodo_pago"], r["metodo_pago"])
        lineas = [
            "==========================================",
            "         DELUSNEAKERS - RECIBO            ",
            "==========================================",
            f"Folio Pedido : #{r['id_pedido']}",
            f"Guía Envío   : {r['num_seguimiento']}",
            f"Fecha        : {r['fecha']}",
            "------------------------------------------",
            f"Cliente      : {r['cliente']}",
            f"Correo       : {r['email']}",
            f"Teléfono     : {r['telefono']}",
            f"Dirección    : {r['direccion']}",
            f"Pago         : {metodo_legible}",
            "------------------------------------------",
            "ARTÍCULOS COMPRADOS:",
        ]
        for item in r["items"]:
            lineas.append(f"  {item['cantidad']}x {item['nombre']} (Talla {item['talla']})")
            lineas.append(f"     ${item['precio_unitario']:,.2f} c/u  ->  ${item['subtotal']:,.2f}")

        lineas.extend([
            "------------------------------------------",
            "Envío        : $0.00 MXN",
            f"TOTAL PAGADO : ${r['total']:,.2f} MXN",
            "Estado Pago  : COMPLETADO",
            "==========================================",
            "   Gracias por comprar en DeluSneakers    ",
        ])
        return "\n".join(lineas)

    def guardar_recibo_txt(self):
        nombre_sugerido = f"Recibo_DeluSneakers_Pedido_{self.datos_recibo['id_pedido']}.txt"
        ruta = filedialog.asksaveasfilename(
            title="Guardar recibo de compra",
            defaultextension=".txt",
            initialfile=nombre_sugerido,
            filetypes=[("Archivo de texto", "*.txt")]
        )
        if ruta:
            with open(ruta, "w", encoding="utf-8") as archivo:
                archivo.write(self.texto_recibo)
            self.lbl_guardado.configure(text="Recibo guardado correctamente")


class VentanaCheckout(ctk.CTkToplevel):
    def __init__(self, parent, usuario_actual, carrito, al_confirmar_callback):
        super().__init__(parent)
        self.usuario_actual = usuario_actual
        self.carrito = carrito
        self.al_confirmar_callback = al_confirmar_callback
        self.es_invitado = (usuario_actual == "invitado")
        self.referencia_oxxo = f"9300{random.randint(10000000, 99999999)}"

        self.title("Finalizar Compra - Datos de Envío y Pago")
        alto = 680 if self.es_invitado else 620
        self.geometry(f"510x{alto}")
        self.configure(fg_color=FONDO)
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        perfil = None if self.es_invitado else obtener_perfil_cliente(usuario_actual)

        contenedor = ctk.CTkFrame(
            self, corner_radius=15, fg_color=BLOQUES_CLAROS,
            border_width=2, border_color=PRINCIPAL
        )
        contenedor.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(
            contenedor, text="Finalizar Compra",
            font=("Arial", 21, "bold"), text_color=PRINCIPAL
        ).pack(pady=(14, 2))

        total = sum(float(i["producto"]["precio"]) * i["cantidad"] for i in carrito)
        total_pares = sum(i["cantidad"] for i in carrito)
        ctk.CTkLabel(
            contenedor,
            text=f"{total_pares} par(es)  •  Total a pagar: ${total:,.2f} MXN",
            font=("Arial", 13, "bold"), text_color=AZUL
        ).pack(pady=(0, 10))

        # --- SECCIÓN 1: DATOS DE ENVÍO ---
        ctk.CTkLabel(
            contenedor, text="1. DATOS DE ENVÍO",
            font=("Arial", 11, "bold"), text_color=TEXTO_SECUNDARIO
        ).pack(anchor="w", padx=25, pady=(2, 2))

        if self.es_invitado:
            self.entry_nombre = self._crear_campo(contenedor, "Nombre completo *:", "")
            self.entry_email = self._crear_campo(contenedor, "Correo electrónico *:", "")
        else:
            self.entry_nombre = None
            self.entry_email = None
            fila_cli = ctk.CTkFrame(contenedor, fg_color="transparent")
            fila_cli.pack(fill="x", padx=25, pady=3)
            ctk.CTkLabel(
                fila_cli, text="Cliente:", width=135, anchor="w",
                font=("Arial", 12, "bold"), text_color=TEXTO_SECUNDARIO
            ).pack(side="left")
            ctk.CTkLabel(
                fila_cli, text=usuario_actual, anchor="w",
                font=("Arial", 13, "bold"), text_color=PRINCIPAL
            ).pack(side="left")

        tel_inicial = perfil["celular"] if perfil else ""
        dir_inicial = perfil["direccion"] if perfil else ""

        self.entry_telefono = self._crear_campo(contenedor, "Teléfono *:", tel_inicial)
        self.entry_direccion = self._crear_campo(contenedor, "Dirección envío *:", dir_inicial)

        # --- SECCIÓN 2: MÉTODO DE PAGO ---
        ctk.CTkLabel(
            contenedor, text="2. INFORMACIÓN DE PAGO",
            font=("Arial", 11, "bold"), text_color=TEXTO_SECUNDARIO
        ).pack(anchor="w", padx=25, pady=(10, 2))

        fila_pago = ctk.CTkFrame(contenedor, fg_color="transparent")
        fila_pago.pack(fill="x", padx=25, pady=4)
        ctk.CTkLabel(
            fila_pago, text="Método de pago *:", width=135, anchor="w",
            font=("Arial", 12, "bold"), text_color=PRINCIPAL
        ).pack(side="left")

        self.opt_pago = ctk.CTkOptionMenu(
            fila_pago,
            values=list(METODOS_PAGO_MAP.keys()),
            width=260, height=34, corner_radius=8,
            fg_color="white", button_color=PRINCIPAL, button_hover_color=AZUL,
            text_color=PRINCIPAL,
            command=self._renderizar_campos_pago
        )
        self.opt_pago.set("Tarjeta de Débito")
        self.opt_pago.pack(side="right")

        # Contenedor dinámico según el método de pago seleccionado
        self.panel_pago_detalle = ctk.CTkFrame(
            contenedor, fg_color="white", corner_radius=10,
            border_width=1, border_color=BORDES, height=155
        )
        self.panel_pago_detalle.pack(fill="x", padx=25, pady=(6, 6))
        self.panel_pago_detalle.pack_propagate(False)

        self.campos_pago = {}
        self._renderizar_campos_pago("Tarjeta de Débito")

        self.lbl_error = ctk.CTkLabel(
            contenedor, text="", text_color="red", font=("Arial", 12, "bold"), wraplength=420
        )
        self.lbl_error.pack(pady=4)

        botones = ctk.CTkFrame(contenedor, fg_color="transparent")
        botones.pack(pady=(4, 12))

        ctk.CTkButton(
            botones, text="Confirmar y Pagar", width=185, height=40,
            fg_color="#2E7D32", hover_color="#1B5E20", font=("Arial", 14, "bold"),
            command=self.confirmar_pedido
        ).pack(side="left", padx=8)

        ctk.CTkButton(
            botones, text="Cancelar", width=110, height=40,
            fg_color="transparent", border_width=2, border_color=BORDES,
            text_color=PRINCIPAL, hover_color=FONDO, command=self.destroy
        ).pack(side="left", padx=8)

    def _crear_campo(self, parent, etiqueta, valor_inicial):
        fila = ctk.CTkFrame(parent, fg_color="transparent")
        fila.pack(fill="x", padx=25, pady=4)
        ctk.CTkLabel(
            fila, text=etiqueta, width=135, anchor="w",
            font=("Arial", 12, "bold"), text_color=PRINCIPAL
        ).pack(side="left")
        entry = ctk.CTkEntry(
            fila, width=260, height=32, corner_radius=8,
            fg_color="white", border_color=BORDES
        )
        if valor_inicial:
            entry.insert(0, valor_inicial)
        entry.pack(side="right")
        return entry

    def _formatear_tarjeta(self, event):
        entry = self.campos_pago.get("num_tarjeta")
        if not entry:
            return
        digitos = "".join(c for c in entry.get() if c.isdigit())[:16]
        bloques = [digitos[i:i + 4] for i in range(0, len(digitos), 4)]
        formateado = " ".join(bloques)
        if entry.get() != formateado:
            entry.delete(0, "end")
            entry.insert(0, formateado)

    def _formatear_expiracion(self, event):
        entry = self.campos_pago.get("expiracion")
        if not entry:
            return
        digitos = "".join(c for c in entry.get() if c.isdigit())[:4]
        if len(digitos) >= 3:
            formateado = f"{digitos[:2]}/{digitos[2:]}"
        else:
            formateado = digitos
        if entry.get() != formateado:
            entry.delete(0, "end")
            entry.insert(0, formateado)

    def _renderizar_campos_pago(self, metodo_seleccionado):
        for w in self.panel_pago_detalle.winfo_children():
            w.destroy()
        self.campos_pago.clear()

        if metodo_seleccionado in ("Tarjeta de Débito", "Tarjeta de Crédito"):
            f1 = ctk.CTkFrame(self.panel_pago_detalle, fg_color="transparent")
            f1.pack(fill="x", padx=14, pady=(12, 5))
            ctk.CTkLabel(
                f1, text="Titular:", width=110, anchor="w",
                font=("Arial", 12, "bold"), text_color=PRINCIPAL
            ).pack(side="left")
            ent_titular = ctk.CTkEntry(f1, placeholder_text="Nombre como aparece en la tarjeta", width=265, height=30)
            ent_titular.pack(side="right")
            self.campos_pago["titular"] = ent_titular

            f2 = ctk.CTkFrame(self.panel_pago_detalle, fg_color="transparent")
            f2.pack(fill="x", padx=14, pady=5)
            ctk.CTkLabel(
                f2, text="Número tarjeta:", width=110, anchor="w",
                font=("Arial", 12, "bold"), text_color=PRINCIPAL
            ).pack(side="left")
            ent_num = ctk.CTkEntry(f2, placeholder_text="0000 0000 0000 0000", width=265, height=30)
            ent_num.bind("<KeyRelease>", self._formatear_tarjeta)
            ent_num.pack(side="right")
            self.campos_pago["num_tarjeta"] = ent_num

            f3 = ctk.CTkFrame(self.panel_pago_detalle, fg_color="transparent")
            f3.pack(fill="x", padx=14, pady=(5, 10))
            ctk.CTkLabel(
                f3, text="Vencimiento:", width=110, anchor="w",
                font=("Arial", 12, "bold"), text_color=PRINCIPAL
            ).pack(side="left")
            ent_exp = ctk.CTkEntry(f3, placeholder_text="MM/AA", width=85, height=30, justify="center")
            ent_exp.bind("<KeyRelease>", self._formatear_expiracion)
            ent_exp.pack(side="left", padx=(6, 18))
            self.campos_pago["expiracion"] = ent_exp

            ctk.CTkLabel(
                f3, text="CVV:", font=("Arial", 12, "bold"), text_color=PRINCIPAL
            ).pack(side="left", padx=(4, 6))
            ent_cvv = ctk.CTkEntry(f3, placeholder_text="123", show="*", width=70, height=30, justify="center")
            ent_cvv.pack(side="left")
            self.campos_pago["cvv"] = ent_cvv

        elif metodo_seleccionado == "PayPal":
            ctk.CTkLabel(
                self.panel_pago_detalle,
                text="Inicia sesión con tu cuenta de PayPal para autorizar el cargo:",
                font=("Arial", 12), text_color=TEXTO_SECUNDARIO
            ).pack(anchor="w", padx=14, pady=(16, 8))

            f1 = ctk.CTkFrame(self.panel_pago_detalle, fg_color="transparent")
            f1.pack(fill="x", padx=14, pady=4)
            ctk.CTkLabel(
                f1, text="Correo PayPal:", width=110, anchor="w",
                font=("Arial", 12, "bold"), text_color=PRINCIPAL
            ).pack(side="left")
            ent_pp = ctk.CTkEntry(f1, placeholder_text="cliente@paypal.com", width=265, height=32)
            ent_pp.pack(side="right")
            self.campos_pago["paypal_email"] = ent_pp

        elif metodo_seleccionado == "Transferencia Bancaria":
            ctk.CTkLabel(
                self.panel_pago_detalle,
                text="CLABE DeluSneakers: 0121 8001 5489 3210 45  (BBVA)",
                font=("Arial", 12, "bold"), text_color=AZUL
            ).pack(anchor="w", padx=14, pady=(14, 4))

            ctk.CTkLabel(
                self.panel_pago_detalle,
                text="Realiza la transferencia e ingresa tu clave de rastreo o referencia:",
                font=("Arial", 11), text_color=TEXTO_SECUNDARIO
            ).pack(anchor="w", padx=14, pady=(0, 8))

            f1 = ctk.CTkFrame(self.panel_pago_detalle, fg_color="transparent")
            f1.pack(fill="x", padx=14, pady=4)
            ctk.CTkLabel(
                f1, text="Referencia:", width=110, anchor="w",
                font=("Arial", 12, "bold"), text_color=PRINCIPAL
            ).pack(side="left")
            ent_ref = ctk.CTkEntry(f1, placeholder_text="Ej. SPEI-849201", width=265, height=32)
            ent_ref.pack(side="right")
            self.campos_pago["referencia_spei"] = ent_ref

        elif metodo_seleccionado == "Efectivo":
            ctk.CTkLabel(
                self.panel_pago_detalle,
                text="Pago en efectivo en tiendas de conveniencia (OXXO / 7-Eleven)",
                font=("Arial", 12, "bold"), text_color=PRINCIPAL
            ).pack(anchor="w", padx=14, pady=(16, 6))

            ctk.CTkLabel(
                self.panel_pago_detalle,
                text=f"Referencia generada:  {self.referencia_oxxo}",
                font=("Consolas", 14, "bold"), text_color=AZUL
            ).pack(anchor="w", padx=14, pady=4)

            ctk.CTkLabel(
                self.panel_pago_detalle,
                text="Presenta este código en caja. Tu pedido se acreditará al instante.",
                font=("Arial", 11), text_color=TEXTO_SECUNDARIO
            ).pack(anchor="w", padx=14, pady=(4, 10))

    def _validar_datos_pago(self, metodo_seleccionado):
        if metodo_seleccionado in ("Tarjeta de Débito", "Tarjeta de Crédito"):
            titular = self.campos_pago["titular"].get().strip()
            num = "".join(c for c in self.campos_pago["num_tarjeta"].get() if c.isdigit())
            exp = self.campos_pago["expiracion"].get().strip()
            cvv = self.campos_pago["cvv"].get().strip()

            if len(titular) < 3:
                return False, "Ingresa el nombre completo del titular de la tarjeta", ""
            if len(num) != 16:
                return False, "El número de tarjeta debe tener 16 dígitos", ""
            if len(exp) != 5 or "/" not in exp:
                return False, "Ingresa la fecha de vencimiento en formato MM/AA", ""
            mes_str, anio_str = exp.split("/")
            if not (mes_str.isdigit() and anio_str.isdigit() and 1 <= int(mes_str) <= 12):
                return False, "Mes de vencimiento inválido (01 a 12)", ""
            if not (cvv.isdigit() and len(cvv) in (3, 4)):
                return False, "El CVV debe tener 3 o 4 dígitos numéricos", ""

            return True, "", f"{metodo_seleccionado} (•••• {num[-4:]})"

        if metodo_seleccionado == "PayPal":
            correo_pp = self.campos_pago["paypal_email"].get().strip()
            if "@" not in correo_pp or "." not in correo_pp:
                return False, "Ingresa un correo válido de PayPal", ""
            return True, "", f"PayPal ({correo_pp})"

        if metodo_seleccionado == "Transferencia Bancaria":
            ref = self.campos_pago["referencia_spei"].get().strip()
            if len(ref) < 4:
                return False, "Ingresa el folio o referencia de tu transferencia", ""
            return True, "", f"Transferencia SPEI (Ref: {ref})"

        return True, "", f"Efectivo (Ref: {self.referencia_oxxo})"

    def confirmar_pedido(self):
        if self.es_invitado:
            nombre = self.entry_nombre.get().strip()
            correo = self.entry_email.get().strip()
            if not nombre or not correo:
                self.lbl_error.configure(text="Ingresa tu nombre y correo electrónico")
                return
            if "@" not in correo or "." not in correo:
                self.lbl_error.configure(text="Ingresa un correo electrónico válido")
                return
        else:
            nombre = self.usuario_actual
            correo = ""

        telefono = self.entry_telefono.get().strip()
        direccion = self.entry_direccion.get().strip()

        if not telefono:
            self.lbl_error.configure(text="El teléfono de contacto es obligatorio para el envío")
            return

        if not direccion:
            self.lbl_error.configure(text="La dirección de envío es obligatoria")
            return

        metodo_visual = self.opt_pago.get()
        pago_valido, msg_error_pago, detalle_pago_recibo = self._validar_datos_pago(metodo_visual)
        if not pago_valido:
            self.lbl_error.configure(text=msg_error_pago)
            return

        metodo_bd = METODOS_PAGO_MAP.get(metodo_visual, "tarjeta_debito")

        exito, resultado = registrar_compra_completa(
            nombre_usuario=nombre,
            carrito=self.carrito,
            metodo_pago=metodo_bd,
            telefono=telefono,
            direccion=direccion,
            email_cliente=correo
        )

        if not exito:
            self.lbl_error.configure(text=resultado)
            return

        resultado["detalle_pago"] = detalle_pago_recibo
        self.destroy()
        self.al_confirmar_callback(resultado)


class VistaDetalleProducto(ctk.CTkScrollableFrame):
    def __init__(self, parent, volver_callback, agregar_carrito_callback):
        super().__init__(parent, fg_color="transparent")
        self.volver_callback = volver_callback
        self.agregar_carrito_callback = agregar_carrito_callback
        self.producto_actual = None
        self.talla_seleccionada = None
        self.botones_tallas = {}
        self.stock_por_talla = {}
        self.modo_movil = None

        self.grid_columnconfigure(0, weight=1)

        barra_sup = ctk.CTkFrame(self, fg_color="transparent")
        barra_sup.grid(row=0, column=0, padx=20, pady=(12, 5), sticky="ew")

        ctk.CTkButton(
            barra_sup, text="← Volver al catálogo", width=165, height=36,
            corner_radius=10, fg_color=PRINCIPAL, hover_color=AZUL,
            font=("Arial", 13, "bold"), command=self.volver_callback
        ).pack(side="left")

        self.tarjeta_detalle = ctk.CTkFrame(
            self, corner_radius=20, fg_color=FONDO,
            border_width=2, border_color=BORDES
        )
        self.tarjeta_detalle.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")

        self.panel_img = ctk.CTkFrame(
            self.tarjeta_detalle, corner_radius=16, fg_color="white",
            border_width=1, border_color=BORDES, height=380
        )
        self.panel_img.pack_propagate(False)

        self.lbl_imagen_grande = ctk.CTkLabel(
            self.panel_img, text="[Sin imagen]", font=("Arial", 18, "bold"), text_color=TEXTO_SECUNDARIO
        )
        self.lbl_imagen_grande.place(relx=0.5, rely=0.53, anchor="center")

        self.lbl_badge_cat = ctk.CTkLabel(
            self.panel_img, text="CATEGORÍA", font=("Arial", 12, "bold"),
            fg_color=ACENTO, text_color=PRINCIPAL, corner_radius=8, padx=12, pady=4
        )
        self.lbl_badge_cat.place(relx=0.05, rely=0.05, anchor="nw")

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

        ctk.CTkLabel(
            self.panel_info, text="Selecciona tu talla (MX):",
            font=("Arial", 14, "bold"), text_color=PRINCIPAL
        ).pack(anchor="w", pady=(4, 8))

        self.frame_tallas = ctk.CTkFrame(self.panel_info, fg_color="transparent")
        self.frame_tallas.pack(anchor="w", pady=(0, 16))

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
            self.panel_info, text="Agregar al carrito", width=260, height=48,
            corner_radius=12, fg_color=PRINCIPAL, hover_color=AZUL,
            text_color="white", font=("Arial", 16, "bold"),
            command=self.confirmar_agregar
        )
        self.btn_agregar.pack(anchor="w", pady=(4, 15))

        self.actualizar_disposicion(es_movil=False)

    def actualizar_disposicion(self, es_movil):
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

        for w in self.frame_tallas.winfo_children():
            w.destroy()
        self.botones_tallas.clear()
        self.stock_por_talla.clear()

        tallas_bd = obtener_tallas_producto(producto["id_producto"])
        if not tallas_bd:
            tallas_bd = [{"talla": t, "stock": 0} for t in ["25", "26", "27", "28"]]

        for i, item_t in enumerate(tallas_bd):
            t = str(item_t["talla"])
            disp = item_t["stock"]
            self.stock_por_talla[t] = disp

            btn = ctk.CTkButton(
                self.frame_tallas, text=t, width=52, height=38, corner_radius=8,
                fg_color="white" if disp > 0 else "#E0E0E0",
                hover_color=ACENTO,
                border_width=2, border_color=BORDES,
                text_color=PRINCIPAL if disp > 0 else TEXTO_SECUNDARIO,
                font=("Arial", 12, "bold"),
                state="normal" if disp > 0 else "disabled",
                command=lambda talla_val=t: self.seleccionar_talla(talla_val)
            )
            btn.grid(row=i // 5, column=i % 5, padx=4, pady=4)
            self.botones_tallas[t] = btn

        tam = (240, 240) if self.modo_movil else (340, 340)
        img_ctk = cargar_ctk_imagen(producto, tamano=tam)
        if img_ctk:
            self.lbl_imagen_grande.configure(image=img_ctk, text="")
        else:
            self.lbl_imagen_grande.configure(image=None, text="[Sin imagen]")

        self.lbl_marca.configure(text=producto["marca"].upper())
        self.lbl_nombre.configure(text=producto["nombre_producto"])
        self.lbl_badge_cat.configure(text=producto.get("categoria", "General").upper())
        self.lbl_precio.configure(text=f"${float(producto['precio']):,.2f} MXN")

        stock = producto.get("stock_total", 0)
        if stock > 0:
            self.lbl_stock.configure(text=f"En stock total: {stock} pares disponibles", text_color="green")
            self.btn_agregar.configure(state="normal", text="Agregar al carrito")
        else:
            self.lbl_stock.configure(text="Producto agotado", text_color="red")
            self.btn_agregar.configure(state="disabled", text="Sin existencias")

    def seleccionar_talla(self, talla):
        self.talla_seleccionada = talla
        self.var_cantidad.set(1)
        disp = self.stock_por_talla.get(talla, 0)
        self.lbl_stock.configure(text=f"Talla {talla} MX: {disp} pares disponibles", text_color="green")
        self.lbl_estado.configure(text="")

        for t, btn in self.botones_tallas.items():
            if btn.cget("state") == "disabled":
                continue
            if t == talla:
                btn.configure(fg_color=PRINCIPAL, border_color=AZUL, text_color="white")
            else:
                btn.configure(fg_color="white", border_color=BORDES, text_color=PRINCIPAL)

    def cambiar_cantidad(self, delta):
        if not self.producto_actual or not self.talla_seleccionada:
            return
        max_stock = max(1, self.stock_por_talla.get(self.talla_seleccionada, 1))
        nueva = self.var_cantidad.get() + delta
        if 1 <= nueva <= max_stock:
            self.var_cantidad.set(nueva)

    def confirmar_agregar(self):
        if not self.talla_seleccionada:
            self.lbl_estado.configure(text="Por favor selecciona una talla primero", text_color="red")
            return

        cantidad = self.var_cantidad.get()
        self.agregar_carrito_callback(self.producto_actual, self.talla_seleccionada, cantidad)
        self.lbl_estado.configure(
            text=f"Agregado: {cantidad}x {self.producto_actual['nombre_producto']} (Talla {self.talla_seleccionada})",
            text_color="green"
        )


class VistaCarrito(ctk.CTkFrame):
    def __init__(self, parent, carrito, volver_callback, al_finalizar_compra_callback, obtener_usuario_actual=None):
        super().__init__(parent, fg_color="transparent")
        self.carrito = carrito
        self.volver_callback = volver_callback
        self.al_finalizar_compra_callback = al_finalizar_compra_callback
        self.obtener_usuario_actual = obtener_usuario_actual or (lambda: "invitado")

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
            header, text="Tu Carrito",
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
            font=("Arial", 14, "bold"), command=self.abrir_checkout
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
                self.lista_frame, text="Tu carrito está vacío",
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

            mini_img = cargar_ctk_imagen(prod, tamano=(55, 55))
            if mini_img:
                ctk.CTkLabel(fila, image=mini_img, text="").pack(side="left", padx=12, pady=8)
            else:
                ctk.CTkLabel(fila, text="[Img]", font=("Arial", 12, "bold"), text_color=TEXTO_SECUNDARIO).pack(side="left", padx=12, pady=10)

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

    def abrir_checkout(self):
        if not self.carrito:
            return
        usuario = self.obtener_usuario_actual() or "invitado"
        VentanaCheckout(
            parent=self.winfo_toplevel(),
            usuario_actual=usuario,
            carrito=self.carrito,
            al_confirmar_callback=self.al_completar_compra
        )

    def al_completar_compra(self, datos_recibo):
        self.carrito.clear()
        self.refrescar()
        self.lbl_mensaje_compra.configure(
            text=f"Pedido #{datos_recibo['id_pedido']} confirmado y sincronizado",
            text_color="green"
        )
        self.al_finalizar_compra_callback(solo_actualizar_contador=False)
        VentanaRecibo(self.winfo_toplevel(), datos_recibo)