import json
import hashlib
import os

RUTA_USUARIOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "usuarios.json")


def encriptar_password(password_plana):
    return hashlib.sha256(password_plana.encode("utf-8")).hexdigest()


def inicializar_usuarios():
    if not os.path.exists(RUTA_USUARIOS):
        usuarios_iniciales = {
            "admin": {
                "email": "admin@delusneakers.com",
                "password": encriptar_password("patas"),
                "rol": "Administrador"
            },
            "usuario": {
                "email": "usuario@delusneakers.com",
                "password": encriptar_password("contraseña"),
                "rol": "Cliente"
            }
        }
        guardar_usuarios(usuarios_iniciales)


def cargar_usuarios():
    inicializar_usuarios()
    with open(RUTA_USUARIOS, "r", encoding="utf-8") as archivo:
        return json.load(archivo)


def guardar_usuarios(usuarios):
    with open(RUTA_USUARIOS, "w", encoding="utf-8") as archivo:
        json.dump(usuarios, archivo, indent=4, ensure_ascii=False)


def usuario_existe(nombre, email=""):
    usuarios = cargar_usuarios()
    nombre_limpio = nombre.strip().lower()
    email_limpio = email.strip().lower()

    for u, datos in usuarios.items():
        if u.lower() == nombre_limpio:
            return True
        if email_limpio and datos.get("email", "").lower() == email_limpio:
            return True
    return False


def validar_credenciales(correo_o_usuario, password_plana):
    usuarios = cargar_usuarios()
    identificador = correo_o_usuario.strip().lower()
    pwd_hash = encriptar_password(password_plana)

    for usuario, datos in usuarios.items():
        email_guardado = datos.get("email", "").lower()
        if (identificador == email_guardado or identificador == usuario.lower()) and datos["password"] == pwd_hash:
            return {
                "usuario": usuario,
                "email": datos.get("email", ""),
                "rol": datos["rol"]
            }
    return None


def registrar_nuevo_usuario(nombre, email, password_plana, rol="Cliente"):
    usuarios = cargar_usuarios()
    nombre_limpio = nombre.strip()
    email_limpio = email.strip()

    if not nombre_limpio or not email_limpio or not password_plana:
        return False, "Completa todos los campos obligatorios"

    if usuario_existe(nombre_limpio, email_limpio):
        return False, "Ese nombre o correo ya está registrado"

    usuarios[nombre_limpio] = {
        "email": email_limpio,
        "password": encriptar_password(password_plana),
        "rol": rol
    }
    guardar_usuarios(usuarios)
    return True, f"Registro exitoso como {rol}. Ya puedes iniciar sesión"