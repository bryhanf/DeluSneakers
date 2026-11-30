from datetime import datetime
from config import DATABASE_URL
import psycopg2


def obtener_conexion():
    try:
        return psycopg2.connect(DATABASE_URL, sslmode="require")
    except psycopg2.Error as error:
        print("Error al conectar con PostgreSQL:", error)
        return None


def probar_conexion():
    conexion = obtener_conexion()
    if conexion is not None:
        print("Conexión exitosa con PostgreSQL")
        conexion.close()
        return True
    return False


def registrar_cliente_bd(nombre, email, celular="", direccion=""):
    """Registra un cliente en PostgreSQL evitando duplicados por correo o nombre de usuario."""
    conexion = obtener_conexion()
    if conexion is None:
        return False, "No hay conexión con la base de datos"

    try:
        with conexion.cursor() as cursor:
            cursor.execute(
                "SELECT id_cliente FROM clientes WHERE LOWER(email) = LOWER(%s);",
                (email.strip(),)
            )
            if cursor.fetchone():
                return False, "Ese correo electrónico ya está registrado en la base de datos"

            cursor.execute(
                "SELECT id_cliente FROM clientes WHERE LOWER(nombre) = LOWER(%s);",
                (nombre.strip(),)
            )
            if cursor.fetchone():
                return False, "Ese nombre de usuario ya existe como cliente en la base de datos"

            cursor.execute("""
                INSERT INTO clientes (nombre, email, celular, direccion)
                VALUES (%s, %s, %s, %s)
                RETURNING id_cliente;
            """, (
                nombre.strip(),
                email.strip(),
                celular.strip() or None,
                direccion.strip() or None
            ))

        conexion.commit()
        return True, "Cliente registrado correctamente en PostgreSQL"

    except psycopg2.Error as error:
        conexion.rollback()
        return False, f"Error SQL al registrar cliente: {error}"
    finally:
        conexion.close()


def obtener_perfil_cliente(nombre_usuario, email=""):
    """Obtiene los datos del cliente desde PostgreSQL."""
    conexion = obtener_conexion()
    if conexion is None:
        return None

    try:
        with conexion.cursor() as cursor:
            cursor.execute("""
                SELECT id_cliente, nombre, email, celular, direccion
                FROM clientes
                WHERE LOWER(nombre) = LOWER(%s)
                   OR (LOWER(email) = LOWER(%s) AND %s <> '')
                LIMIT 1;
            """, (nombre_usuario.strip(), email.strip(), email.strip()))
            fila = cursor.fetchone()
            if not fila:
                return None
            return {
                "id_cliente": fila[0],
                "nombre": fila[1],
                "email": fila[2],
                "celular": fila[3] or "",
                "direccion": fila[4] or ""
            }
    except psycopg2.Error as error:
        print("Error al obtener perfil:", error)
        return None
    finally:
        conexion.close()


def actualizar_perfil_cliente(nombre_usuario, email, celular, direccion):
    """Actualiza teléfono y dirección del cliente en PostgreSQL."""
    conexion = obtener_conexion()
    if conexion is None:
        return False, "No hay conexión con la base de datos"

    try:
        with conexion.cursor() as cursor:
            cursor.execute(
                "SELECT id_cliente FROM clientes WHERE LOWER(nombre) = LOWER(%s);",
                (nombre_usuario.strip(),)
            )
            existe = cursor.fetchone()

            if existe:
                cursor.execute("""
                    UPDATE clientes
                    SET celular = %s,
                        direccion = %s
                    WHERE id_cliente = %s;
                """, (celular.strip() or None, direccion.strip() or None, existe[0]))
            else:
                correo_final = email.strip() or f"{nombre_usuario.strip()}@delusneakers.com"
                cursor.execute("""
                    INSERT INTO clientes (nombre, email, celular, direccion)
                    VALUES (%s, %s, %s, %s);
                """, (nombre_usuario.strip(), correo_final, celular.strip() or None, direccion.strip() or None))

        conexion.commit()
        return True, "Datos de perfil actualizados en PostgreSQL"
    except psycopg2.Error as error:
        conexion.rollback()
        return False, f"Error al actualizar perfil: {error}"
    finally:
        conexion.close()


def obtener_historial_pedidos_cliente(nombre_usuario):
    """Consulta pedidos, artículos comprados y estado de pago de un cliente."""
    conexion = obtener_conexion()
    if conexion is None:
        return []

    try:
        with conexion.cursor() as cursor:
            cursor.execute(
                "SELECT id_cliente FROM clientes WHERE LOWER(nombre) = LOWER(%s);",
                (nombre_usuario.strip(),)
            )
            res_cli = cursor.fetchone()
            if not res_cli:
                return []

            id_cliente = res_cli[0]
            cursor.execute("""
                SELECT
                    ped.id_pedido,
                    ped.fecha_pedido,
                    ped.total_pedido,
                    ped.estado_pedido::text,
                    ped.num_seguimiento,
                    COALESCE(pag.metodo_pago::text, 'No registrado') AS metodo_pago,
                    COALESCE(pag.estado_pago::text, 'pendiente') AS estado_pago
                FROM pedidos ped
                LEFT JOIN pagos pag ON ped.id_pedido = pag.id_pedido
                WHERE ped.id_cliente = %s
                ORDER BY ped.fecha_pedido DESC;
            """, (id_cliente,))

            pedidos = []
            for fila in cursor.fetchall():
                id_ped = fila[0]
                cursor.execute("""
                    SELECT p.nombre_producto, dp.cantidad_comprada, dp.precio_unitario
                    FROM detalle_pedidos dp
                    INNER JOIN productos p ON dp.id_producto = p.id_producto
                    WHERE dp.id_pedido = %s;
                """, (id_ped,))
                articulos = [
                    {
                        "nombre": item[0],
                        "cantidad": int(item[1]),
                        "precio_unitario": float(item[2])
                    }
                    for item in cursor.fetchall()
                ]

                pedidos.append({
                    "id_pedido": id_ped,
                    "fecha": fila[1],
                    "total": float(fila[2]),
                    "estado_pedido": fila[3],
                    "num_seguimiento": fila[4] or "Sin guía",
                    "metodo_pago": fila[5],
                    "estado_pago": fila[6],
                    "articulos": articulos
                })
            return pedidos
    except psycopg2.Error as error:
        print("Error al consultar historial de pedidos:", error)
        return []
    finally:
        conexion.close()


def obtener_metodos_pago_cliente(nombre_usuario):
    """Consulta los métodos de pago utilizados por el cliente en sus pedidos."""
    conexion = obtener_conexion()
    if conexion is None:
        return []

    try:
        with conexion.cursor() as cursor:
            cursor.execute("""
                SELECT
                    pag.metodo_pago::text,
                    COUNT(pag.id_pago) AS veces_usado,
                    MAX(pag.fecha_pago) AS ultimo_uso
                FROM pagos pag
                INNER JOIN pedidos ped ON pag.id_pedido = ped.id_pedido
                INNER JOIN clientes c ON ped.id_cliente = c.id_cliente
                WHERE LOWER(c.nombre) = LOWER(%s)
                GROUP BY pag.metodo_pago
                ORDER BY ultimo_uso DESC;
            """, (nombre_usuario.strip(),))
            return [
                {
                    "metodo": fila[0],
                    "veces_usado": int(fila[1]),
                    "ultimo_uso": fila[2]
                }
                for fila in cursor.fetchall()
            ]
    except psycopg2.Error as error:
        print("Error al consultar métodos de pago:", error)
        return []
    finally:
        conexion.close()


def obtener_productos():
    conexion = obtener_conexion()
    if conexion is None:
        return []

    consulta = """
        SELECT
            p.id_producto,
            p.nombre_producto,
            pr.empresa AS marca,
            c.nombre_categoria AS categoria,
            p.genero_producto::text AS genero,
            p.descripcion_producto,
            p.precio,
            COALESCE(SUM(tp.stock_talla), 0)::INTEGER AS stock_total
        FROM productos p
        INNER JOIN proveedores pr ON p.id_proveedor = pr.id_proveedor
        INNER JOIN categorias c ON p.id_categoria = c.id_categoria
        LEFT JOIN tallas_productos tp ON p.id_producto = tp.id_producto
        GROUP BY p.id_producto, pr.empresa, c.nombre_categoria
        ORDER BY p.id_producto;
    """
    try:
        with conexion.cursor() as cursor:
            cursor.execute(consulta)
            columnas = [col[0] for col in cursor.description]
            return [dict(zip(columnas, fila)) for fila in cursor.fetchall()]
    except psycopg2.Error as error:
        print("Error al consultar productos:", error)
        return []
    finally:
        conexion.close()


def obtener_listas_catalogo():
    conexion = obtener_conexion()
    if conexion is None:
        return [], []
    try:
        with conexion.cursor() as cursor:
            cursor.execute("SELECT empresa FROM proveedores ORDER BY empresa;")
            marcas = [fila[0] for fila in cursor.fetchall()]

            cursor.execute("SELECT nombre_categoria FROM categorias ORDER BY nombre_categoria;")
            categorias = [fila[0] for fila in cursor.fetchall()]
            return marcas, categorias
    finally:
        conexion.close()


def obtener_tallas_producto(id_producto):
    conexion = obtener_conexion()
    if conexion is None:
        return []
    try:
        with conexion.cursor() as cursor:
            cursor.execute("""
                SELECT talla, stock_talla
                FROM tallas_productos
                WHERE id_producto = %s
                ORDER BY talla::NUMERIC;
            """, (id_producto,))
            return [{"talla": str(fila[0]), "stock": int(fila[1])} for fila in cursor.fetchall()]
    except psycopg2.Error as error:
        print("Error al consultar tallas:", error)
        return []
    finally:
        conexion.close()


def agregar_producto_bd(nombre, marca_empresa, nombre_categoria, genero, descripcion, precio, tallas_stock):
    """Inserta un producto nuevo junto con su desglose de stock por talla."""
    conexion = obtener_conexion()
    if conexion is None:
        return False, "No hay conexión con la base de datos"

    try:
        with conexion.cursor() as cursor:
            cursor.execute("SELECT id_proveedor FROM proveedores WHERE empresa = %s;", (marca_empresa,))
            res_prov = cursor.fetchone()
            cursor.execute("SELECT id_categoria FROM categorias WHERE nombre_categoria = %s;", (nombre_categoria,))
            res_cat = cursor.fetchone()

            if not res_prov or not res_cat:
                return False, "Marca o categoría inválida"

            cursor.execute("""
                INSERT INTO productos (
                    id_categoria, id_proveedor, nombre_producto,
                    genero_producto, descripcion_producto, precio, stock_minimo
                )
                VALUES (%s, %s, %s, %s, %s, %s, 5)
                RETURNING id_producto;
            """, (res_cat[0], res_prov[0], nombre, genero, descripcion, precio))

            nuevo_id = cursor.fetchone()[0]
            stock_total = 0

            for talla, cant in tallas_stock.items():
                if cant > 0:
                    cursor.execute(
                        "INSERT INTO tallas_productos (id_producto, talla, stock_talla) VALUES (%s, %s, %s);",
                        (nuevo_id, str(talla), cant)
                    )
                    stock_total += cant

            if stock_total > 0:
                cursor.execute("""
                    INSERT INTO movimientos (id_producto, tipo_movimiento, cantidad_movimiento, fecha_movimiento)
                    VALUES (%s, 'entrada', %s, NOW());
                """, (nuevo_id, stock_total))

        conexion.commit()
        return True, "Producto creado correctamente"

    except psycopg2.Error as error:
        conexion.rollback()
        return False, f"Error SQL: {error}"
    finally:
        conexion.close()


def actualizar_producto_bd(id_producto, nombre, marca_empresa, nombre_categoria, descripcion, precio, tallas_stock):
    """Actualiza datos del producto y sincroniza cada talla en tallas_productos."""
    conexion = obtener_conexion()
    if conexion is None:
        return False, "No hay conexión con la base de datos"

    try:
        with conexion.cursor() as cursor:
            cursor.execute("SELECT id_proveedor FROM proveedores WHERE empresa = %s;", (marca_empresa,))
            res_prov = cursor.fetchone()
            cursor.execute("SELECT id_categoria FROM categorias WHERE nombre_categoria = %s;", (nombre_categoria,))
            res_cat = cursor.fetchone()

            if not res_prov or not res_cat:
                return False, "Marca o categoría no encontrada en la BD"

            cursor.execute("""
                UPDATE productos
                SET nombre_producto = %s,
                    id_proveedor = %s,
                    id_categoria = %s,
                    descripcion_producto = %s,
                    precio = %s
                WHERE id_producto = %s;
            """, (nombre, res_prov[0], res_cat[0], descripcion, precio, id_producto))

            cursor.execute(
                "SELECT id_talla, talla, stock_talla FROM tallas_productos WHERE id_producto = %s;",
                (id_producto,)
            )
            existentes = {str(fila[1]): (fila[0], int(fila[2])) for fila in cursor.fetchall()}

            diferencia_neta = 0

            for talla, nuevo_stock in tallas_stock.items():
                talla_str = str(talla).strip()
                if talla_str in existentes:
                    id_talla, stock_anterior = existentes[talla_str]
                    diferencia_neta += (nuevo_stock - stock_anterior)
                    cursor.execute(
                        "UPDATE tallas_productos SET stock_talla = %s WHERE id_talla = %s;",
                        (nuevo_stock, id_talla)
                    )
                elif nuevo_stock > 0:
                    diferencia_neta += nuevo_stock
                    cursor.execute(
                        "INSERT INTO tallas_productos (id_producto, talla, stock_talla) VALUES (%s, %s, %s);",
                        (id_producto, talla_str, nuevo_stock)
                    )

            if diferencia_neta != 0:
                tipo_mov = "entrada" if diferencia_neta > 0 else "ajuste"
                cursor.execute("""
                    INSERT INTO movimientos (id_producto, tipo_movimiento, cantidad_movimiento, fecha_movimiento)
                    VALUES (%s, %s, %s, NOW());
                """, (id_producto, tipo_mov, abs(diferencia_neta)))

        conexion.commit()
        return True, "Producto y tallas actualizados en PostgreSQL"

    except psycopg2.Error as error:
        conexion.rollback()
        return False, f"Error SQL: {error}"
    finally:
        conexion.close()


def eliminar_producto_bd(id_producto):
    conexion = obtener_conexion()
    if conexion is None:
        return False, "No hay conexión con la base de datos"

    try:
        with conexion.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM detalle_pedidos WHERE id_producto = %s;", (id_producto,))
            if cursor.fetchone()[0] > 0:
                return False, "No se puede eliminar: el producto ya tiene ventas registradas"

            cursor.execute("DELETE FROM tallas_productos WHERE id_producto = %s;", (id_producto,))
            cursor.execute("DELETE FROM movimientos WHERE id_producto = %s;", (id_producto,))
            cursor.execute("DELETE FROM productos WHERE id_producto = %s;", (id_producto,))

        conexion.commit()
        return True, "Producto eliminado de la base de datos"

    except psycopg2.Error as error:
        conexion.rollback()
        return False, f"Error SQL: {error}"
    finally:
        conexion.close()


def registrar_compra_completa(
    nombre_usuario,
    carrito,
    metodo_pago="tarjeta_debito",
    telefono="",
    direccion="",
    email_cliente=""
):
    """Sincroniza cliente, pedido, detalle, inventario, movimientos y pago, y devuelve datos del recibo."""
    conexion = obtener_conexion()
    if conexion is None:
        return False, "Sin conexión con PostgreSQL"

    nombre_limpio = nombre_usuario.strip() or "invitado"
    tel_limpio = telefono.strip()
    dir_limpia = direccion.strip()
    correo_limpio = email_cliente.strip() or f"{nombre_limpio.lower().replace(' ', '')}@delusneakers.com"

    try:
        with conexion.cursor() as cursor:
            cursor.execute(
                "SELECT id_cliente, email, celular, direccion FROM clientes WHERE LOWER(nombre) = LOWER(%s);",
                (nombre_limpio,)
            )
            res_cli = cursor.fetchone()

            if res_cli:
                id_cliente = res_cli[0]
                correo_final = res_cli[1] or correo_limpio
                tel_final = tel_limpio or (res_cli[2] or "No registrado")
                dir_final = dir_limpia or (res_cli[3] or "Entrega en tienda")

                cursor.execute("""
                    UPDATE clientes
                    SET celular = %s,
                        direccion = %s
                    WHERE id_cliente = %s;
                """, (tel_final, dir_final, id_cliente))
            else:
                correo_final = correo_limpio
                tel_final = tel_limpio or "No registrado"
                dir_final = dir_limpia or "Entrega en tienda"

                cursor.execute("""
                    INSERT INTO clientes (nombre, email, celular, direccion)
                    VALUES (%s, %s, %s, %s)
                    RETURNING id_cliente;
                """, (nombre_limpio, correo_final, tel_final, dir_final))
                id_cliente = cursor.fetchone()[0]

            total = sum(float(item["producto"]["precio"]) * item["cantidad"] for item in carrito)
            num_seguimiento = f"DS-{id_cliente}-{datetime.now().strftime('%Y%m%d%H%M')}"

            cursor.execute("""
                INSERT INTO pedidos (id_cliente, fecha_pedido, total_pedido, costo_envio, estado_pedido, num_seguimiento)
                VALUES (%s, NOW(), %s, 0.00, 'pendiente', %s)
                RETURNING id_pedido, fecha_pedido;
            """, (id_cliente, total, num_seguimiento))
            fila_pedido = cursor.fetchone()
            id_pedido = fila_pedido[0]
            fecha_pedido = fila_pedido[1]

            items_recibo = []
            for item in carrito:
                prod = item["producto"]
                cant = item["cantidad"]
                talla = str(item["talla"])
                precio_u = float(prod["precio"])

                cursor.execute("""
                    INSERT INTO detalle_pedidos (id_pedido, id_producto, cantidad_comprada, precio_unitario)
                    VALUES (%s, %s, %s, %s);
                """, (id_pedido, prod["id_producto"], cant, precio_u))

                cursor.execute("""
                    UPDATE tallas_productos
                    SET stock_talla = GREATEST(0, stock_talla - %s)
                    WHERE id_producto = %s AND talla = %s;
                """, (cant, prod["id_producto"], talla))

                cursor.execute("""
                    INSERT INTO movimientos (id_producto, tipo_movimiento, cantidad_movimiento, fecha_movimiento)
                    VALUES (%s, 'salida', %s, NOW());
                """, (prod["id_producto"], cant))

                items_recibo.append({
                    "nombre": prod["nombre_producto"],
                    "talla": talla,
                    "cantidad": cant,
                    "precio_unitario": precio_u,
                    "subtotal": precio_u * cant
                })

            cursor.execute("""
                INSERT INTO pagos (id_pedido, metodo_pago, monto, fecha_pago, estado_pago)
                VALUES (%s, %s, %s, NOW(), 'completado');
            """, (id_pedido, metodo_pago, total))

        conexion.commit()

        datos_recibo = {
            "id_pedido": id_pedido,
            "fecha": fecha_pedido.strftime("%d/%m/%Y %H:%M:%S") if fecha_pedido else datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
            "num_seguimiento": num_seguimiento,
            "cliente": nombre_limpio,
            "email": correo_final,
            "telefono": tel_final,
            "direccion": dir_final,
            "metodo_pago": metodo_pago,
            "items": items_recibo,
            "total": total
        }
        return True, datos_recibo

    except psycopg2.Error as error:
        conexion.rollback()
        return False, f"Error al procesar compra: {error}"
    finally:
        conexion.close()