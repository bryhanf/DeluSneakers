import json
import os
import hashlib

ARCHIVO_USUARIOS = "usuarios.json"

def encriptar_password(password_plana):
    return hashlib.sha256(password_plana.encode("utf-8")).hexdigest()

def inicializar_usuarios():
    if not os.path.exists(ARCHIVO_USUARIOS):
        usuarios_iniciales = {
            "usuario": {
                "password": encriptar_password("contraseña"),
                "rol": "Cliente"
            },
            "admin": {
                "password": encriptar_password("patas"),
                "rol": "Administrador"
            }
        }
        guardar_usuarios(usuarios_iniciales)

def cargar_usuarios():
    inicializar_usuarios()
    with open(ARCHIVO_USUARIOS, "r", encoding="utf-8") as archivo:
        return json.load(archivo)

def guardar_usuarios(datos):
    with open(ARCHIVO_USUARIOS, "w", encoding="utf-8") as archivo:
        json.dump(datos, archivo, indent=4, ensure_ascii=False)

def validar_credenciales(usuario, password_plana):
    usuarios = cargar_usuarios()
    if usuario in usuarios:
        if usuarios[usuario]["password"] == encriptar_password(password_plana):
            return {"usuario": usuario, "rol": usuarios[usuario]["rol"]}
    return None

def registrar_nuevo_usuario(usuario, password_plana):
    usuarios = cargar_usuarios()
    if not usuario or not password_plana:
        return False, "Completa todos los campos"
    if usuario in usuarios:
        return False, "Ese nombre de usuario ya existe"
    
    usuarios[usuario] = {
        "password": encriptar_password(password_plana),
        "rol": "Cliente"
    }
    guardar_usuarios(usuarios)
    return True, "Registro exitoso. Ya puedes iniciar sesión"