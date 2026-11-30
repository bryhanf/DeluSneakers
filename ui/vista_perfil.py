import customtkinter as ctk
from database.conexionDB import (
    obtener_perfil_cliente,
    actualizar_perfil_cliente,
    obtener_historial_pedidos_cliente,
    obtener_metodos_pago_cliente,
)

FONDO = "#F6F2EE"
TEXTO_SECUNDARIO = "#77726E"
TARJETAS = "#CACBCD"
BORDES = "#B3B9C1"
BLOQUES_CLAROS = "#F2F2F2"
ACENTO = "#7CB9F2"
PRINCIPAL = "#323841"
AZUL = "#2F80C8"


class VistaCuentaUsuario(ctk.CTkFrame):
    def __init__(self, parent, volver_callback):
        super().__init__(parent, fg_color="transparent")
        self.volver_callback = volver_callback
        self.sesion_actual = None

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, padx=20, pady=15, sticky="ew")
        header.grid_columnconfigure(1, weight=1)

        ctk.CTkButton(
            header, text="← Volver al catálogo", width=165, height=36,
            corner_radius=10, fg_color=PRINCIPAL, hover_color=AZUL,
            font=("Arial", 13, "bold"), command=self.volver_callback
        ).grid(row=0, column=0, sticky="w")

        self.lbl_titulo = ctk.CTkLabel(
            header, text="Mi Cuenta",
            font=("Arial", 22, "bold"), text_color=PRINCIPAL
        )
        self.lbl_titulo.grid(row=0, column=1, padx=15, sticky="w")

        self.contenedor = ctk.CTkScrollableFrame(self, fg_color=FONDO, corner_radius=14)
        self.contenedor.grid(row=1, column=0, padx=20, pady=(0, 18), sticky="nsew")
        self.contenedor.grid_columnconfigure(0, weight=1)

    def _limpiar(self):
        for w in self.contenedor.winfo_children():
            w.destroy()

    # =========================================================================
    # 1. INFORMACIÓN DEL PERFIL
    # =========================================================================
    def cargar_perfil(self, sesion):
        self.sesion_actual = sesion
        self.lbl_titulo.configure(text="Información del Perfil")
        self._limpiar()

        datos_bd = obtener_perfil_cliente(sesion["usuario"], sesion.get("email", ""))

        tarjeta = ctk.CTkFrame(
            self.contenedor, fg_color="white", corner_radius=14,
            border_width=1, border_color=BORDES
        )
        tarjeta.pack(fill="x", padx=20, pady=20)

        ctk.CTkLabel(
            tarjeta, text="Datos registrados en DeluSneakers",
            font=("Arial", 17, "bold"), text_color=PRINCIPAL
        ).pack(anchor="w", padx=25, pady=(20, 14))

        nombre_val = datos_bd["nombre"] if datos_bd else sesion["usuario"]
        email_val = datos_bd["email"] if datos_bd else (sesion.get("email") or "No especificado")
        celular_val = datos_bd["celular"] if datos_bd else ""
        direccion_val = datos_bd["direccion"] if datos_bd else ""

        self._fila_solo_lectura(tarjeta, "Nombre de usuario:", nombre_val)
        self._fila_solo_lectura(tarjeta, "Correo electrónico:", email_val)
        self._fila_solo_lectura(tarjeta, "Tipo de cuenta:", sesion["rol"])

        self.entry_celular = self._fila_editable(tarjeta, "Teléfono:", celular_val)
        self.entry_direccion = self._fila_editable(tarjeta, "Dirección de envío:", direccion_val)

        self.lbl_estado_perfil = ctk.CTkLabel(
            tarjeta, text="", font=("Arial", 12, "bold"), text_color="green"
        )
        self.lbl_estado_perfil.pack(anchor="w", padx=25, pady=(6, 4))

        ctk.CTkButton(
            tarjeta, text="Guardar cambios en perfil", width=210, height=38,
            corner_radius=10, fg_color=PRINCIPAL, hover_color=AZUL,
            font=("Arial", 13, "bold"), command=self._guardar_perfil
        ).pack(anchor="w", padx=25, pady=(6, 22))

    def _fila_solo_lectura(self, parent, etiqueta, valor):
        fila = ctk.CTkFrame(parent, fg_color="transparent")
        fila.pack(fill="x", padx=25, pady=6)
        ctk.CTkLabel(
            fila, text=etiqueta, width=170, anchor="w",
            font=("Arial", 13, "bold"), text_color=TEXTO_SECUNDARIO
        ).pack(side="left")
        ctk.CTkLabel(
            fila, text=valor, anchor="w",
            font=("Arial", 13, "bold"), text_color=PRINCIPAL
        ).pack(side="left")

    def _fila_editable(self, parent, etiqueta, valor_inicial):
        fila = ctk.CTkFrame(parent, fg_color="transparent")
        fila.pack(fill="x", padx=25, pady=6)
        ctk.CTkLabel(
            fila, text=etiqueta, width=170, anchor="w",
            font=("Arial", 13, "bold"), text_color=PRINCIPAL
        ).pack(side="left")
        entry = ctk.CTkEntry(
            fila, width=320, height=34, corner_radius=8,
            fg_color=BLOQUES_CLAROS, border_color=BORDES
        )
        if valor_inicial:
            entry.insert(0, valor_inicial)
        entry.pack(side="left")
        return entry

    def _guardar_perfil(self):
        if not self.sesion_actual:
            return
        ok, msg = actualizar_perfil_cliente(
            self.sesion_actual["usuario"],
            self.sesion_actual.get("email", ""),
            self.entry_celular.get(),
            self.entry_direccion.get()
        )
        self.lbl_estado_perfil.configure(text=msg, text_color="green" if ok else "red")

    # =========================================================================
    # 2. HISTORIAL DE PEDIDOS
    # =========================================================================
    def cargar_historial_pedidos(self, sesion):
        self.sesion_actual = sesion
        self.lbl_titulo.configure(text="Historial de Pedidos")
        self._limpiar()

        pedidos = obtener_historial_pedidos_cliente(sesion["usuario"])
        if not pedidos:
            ctk.CTkLabel(
                self.contenedor, text="Aún no tienes pedidos registrados en tu cuenta",
                font=("Arial", 16, "bold"), text_color=TEXTO_SECUNDARIO
            ).pack(pady=60)
            return

        for ped in pedidos:
            card = ctk.CTkFrame(
                self.contenedor, fg_color="white", corner_radius=12,
                border_width=1, border_color=BORDES
            )
            card.pack(fill="x", padx=15, pady=8)

            top = ctk.CTkFrame(card, fg_color="transparent")
            top.pack(fill="x", padx=18, pady=(12, 4))

            fecha_str = ped["fecha"].strftime("%d/%m/%Y %H:%M") if ped["fecha"] else "Sin fecha"
            ctk.CTkLabel(
                top, text=f"Pedido #{ped['id_pedido']}  •  {fecha_str}",
                font=("Arial", 14, "bold"), text_color=PRINCIPAL
            ).pack(side="left")

            ctk.CTkLabel(
                top, text=f"Total: ${ped['total']:,.2f} MXN",
                font=("Arial", 14, "bold"), text_color=AZUL
            ).pack(side="right")

            sub = (
                f"Estado: {ped['estado_pedido'].upper()}   |   "
                f"Guía: {ped['num_seguimiento']}   |   "
                f"Pago: {ped['metodo_pago']} ({ped['estado_pago']})"
            )
            ctk.CTkLabel(
                card, text=sub, font=("Arial", 12), text_color=TEXTO_SECUNDARIO
            ).pack(anchor="w", padx=18, pady=(0, 8))

            for art in ped["articulos"]:
                linea = f"  - {art['cantidad']}x {art['nombre']} (${art['precio_unitario']:,.2f} c/u)"
                ctk.CTkLabel(
                    card, text=linea, font=("Arial", 12, "bold"), text_color=PRINCIPAL
                ).pack(anchor="w", padx=18, pady=1)

            ctk.CTkLabel(card, text="", height=6).pack()

    # =========================================================================
    # 3. MÉTODOS DE PAGO REGISTRADOS
    # =========================================================================
    def cargar_metodos_pago(self, sesion):
        self.sesion_actual = sesion
        self.lbl_titulo.configure(text="Métodos de Pago Registrados")
        self._limpiar()

        metodos = obtener_metodos_pago_cliente(sesion["usuario"])

        nota = ctk.CTkFrame(
            self.contenedor, fg_color=BLOQUES_CLAROS, corner_radius=10,
            border_width=1, border_color=BORDES
        )
        nota.pack(fill="x", padx=15, pady=(15, 10))
        ctk.CTkLabel(
            nota,
            text="Nota: Por seguridad bancaria, se muestran los métodos de pago utilizados en tus pedidos completados.",
            font=("Arial", 12), text_color=TEXTO_SECUNDARIO, wraplength=760, justify="left"
        ).pack(anchor="w", padx=15, pady=10)

        if not metodos:
            ctk.CTkLabel(
                self.contenedor, text="Todavía no tienes métodos de pago registrados en compras anteriores",
                font=("Arial", 15, "bold"), text_color=TEXTO_SECUNDARIO
            ).pack(pady=45)
            return

        nombres_legibles = {
            "tarjeta_debito": "Tarjeta de Débito",
            "tarjeta_credito": "Tarjeta de Crédito",
            "transferencia": "Transferencia Bancaria",
            "paypal": "PayPal",
            "efectivo": "Efectivo"
        }

        for m in metodos:
            card = ctk.CTkFrame(
                self.contenedor, fg_color="white", corner_radius=12,
                border_width=1, border_color=BORDES
            )
            card.pack(fill="x", padx=15, pady=6)

            titulo_m = nombres_legibles.get(m["metodo"], m["metodo"].replace("_", " ").title())
            fecha_m = m["ultimo_uso"].strftime("%d/%m/%Y") if m["ultimo_uso"] else "Reciente"

            ctk.CTkLabel(
                card, text=titulo_m, font=("Arial", 15, "bold"), text_color=PRINCIPAL
            ).pack(anchor="w", padx=18, pady=(12, 2))

            ctk.CTkLabel(
                card, text=f"Utilizado en {m['veces_usado']} pedido(s)  •  Último uso: {fecha_m}",
                font=("Arial", 12), text_color=TEXTO_SECUNDARIO
            ).pack(anchor="w", padx=18, pady=(0, 12))