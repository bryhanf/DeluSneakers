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
                "password": encriptar_password("patas"),
                "rol": "Administrador"
            },
            "usuario": {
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


def validar_credenciales(usuario, password_plana):
    usuarios = cargar_usuarios()
    if usuario in usuarios:
        if usuarios[usuario]["password"] == encriptar_password(password_plana):
            return {"usuario": usuario, "rol": usuarios[usuario]["rol"]}
    return None


def registrar_nuevo_usuario(usuario, password_plana, rol="Cliente"):
    usuarios = cargar_usuarios()
    if not usuario or not password_plana:
        return False, "Completa todos los campos"
    if usuario in usuarios:
        return False, "Ese nombre de usuario ya existe"

    usuarios[usuario] = {
        "password": encriptar_password(password_plana),
        "rol": rol
    }
    guardar_usuarios(usuarios)
    return True, f"Registro exitoso como {rol}. Ya puedes iniciar sesión"