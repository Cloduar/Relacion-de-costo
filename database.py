import sqlite3
from sqlite3 import Error
import os
import sys

# --- RUTA ABSOLUTA PARA LA BASE DE DATOS ---
# Determina la ruta correcta tanto para el script como para el ejecutable
if getattr(sys, 'frozen', False):
    # Estamos en un ejecutable (PyInstaller, etc.)
    application_path = os.path.dirname(sys.executable)
else:
    # Estamos ejecutando como un script normal
    application_path = os.path.dirname(os.path.abspath(__file__))

DB_FILE = os.path.join(application_path, "CostoProducto.db")

def crear_conexion():
    """Crea una conexión a la base de datos SQLite."""
    conn = None
    try:
        conn = sqlite3.connect(DB_FILE)
        return conn
    except Error as e:
        print(f"Error al conectar con la base de datos: {e}")
    return conn

# ... (el resto del archivo es idéntico, solo se cambia la definición de DB_FILE)

def crear_tablas():
    """Crea las tablas en la base de datos si no existen."""
    conn = crear_conexion()
    if conn is None: return

    # Definiciones de tablas
    sql_tabla_producto = """CREATE TABLE IF NOT EXISTS Producto (id_producto INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT NOT NULL UNIQUE, precio REAL NOT NULL, cantidad_peso REAL NOT NULL, fecha TEXT NOT NULL);"""
    sql_tabla_materiaprima = """CREATE TABLE IF NOT EXISTS MateriaPrima (id_materia INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT NOT NULL UNIQUE, unidad TEXT NOT NULL);"""
    sql_tabla_compras = """CREATE TABLE IF NOT EXISTS Compras (id_compra INTEGER PRIMARY KEY AUTOINCREMENT, id_materia INTEGER NOT NULL, cantidad REAL NOT NULL, precio_total REAL NOT NULL, fecha_compra TEXT NOT NULL, FOREIGN KEY (id_materia) REFERENCES MateriaPrima (id_materia));"""
    sql_tabla_compras_producto = """CREATE TABLE IF NOT EXISTS ComprasProducto (id_compra INTEGER PRIMARY KEY AUTOINCREMENT, id_producto INTEGER NOT NULL, cantidad REAL NOT NULL, precio_total REAL NOT NULL, fecha_compra TEXT NOT NULL, FOREIGN KEY (id_producto) REFERENCES Producto (id_producto));"""
    sql_tabla_ventas = """CREATE TABLE IF NOT EXISTS ventas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fecha_venta TEXT NOT NULL,
        producto_vendido TEXT NOT NULL,
        cantidad INTEGER NOT NULL,
        precio_costo REAL NOT NULL,
        precio_venta REAL NOT NULL
    );"""
    sql_tabla_formadepago = """CREATE TABLE IF NOT EXISTS formadepago (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        venta_id INTEGER NOT NULL,
        fecha TEXT NOT NULL,
        montoefectivo REAL DEFAULT 0,
        montoventapunto REAL DEFAULT 0,
        montopagomovil REAL DEFAULT 0,
        FOREIGN KEY (venta_id) REFERENCES ventas (id) ON DELETE CASCADE
    );"""
    sql_tabla_producto_a_elaborar = """CREATE TABLE IF NOT EXISTS ProductoAElaborar (id_elaborado INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT NOT NULL UNIQUE, descripcion TEXT, ganancia_porcentaje REAL NOT NULL);"""
    sql_tabla_receta = """CREATE TABLE IF NOT EXISTS Receta (id_receta INTEGER PRIMARY KEY AUTOINCREMENT, id_elaborado INTEGER NOT NULL, id_producto INTEGER NOT NULL, cantidad REAL NOT NULL, FOREIGN KEY (id_elaborado) REFERENCES ProductoAElaborar (id_elaborado) ON DELETE CASCADE, FOREIGN KEY (id_producto) REFERENCES Producto (id_producto) ON DELETE CASCADE);"""
    sql_tabla_receta_extra = """CREATE TABLE IF NOT EXISTS RecetaExtra (id_extra INTEGER PRIMARY KEY AUTOINCREMENT, id_elaborado INTEGER NOT NULL, id_producto INTEGER NOT NULL, cantidad REAL NOT NULL, FOREIGN KEY (id_elaborado) REFERENCES ProductoAElaborar (id_elaborado) ON DELETE CASCADE, FOREIGN KEY (id_producto) REFERENCES Producto (id_producto) ON DELETE CASCADE);"""
    
    try:
        cursor = conn.cursor()
        print("Creando y actualizando tablas en la ubicación correcta...")
        cursor.execute(sql_tabla_producto)
        cursor.execute(sql_tabla_materiaprima)
        cursor.execute(sql_tabla_compras)
        cursor.execute(sql_tabla_ventas)
        cursor.execute(sql_tabla_formadepago)
        cursor.execute(sql_tabla_producto_a_elaborar)
        cursor.execute(sql_tabla_receta)
        cursor.execute(sql_tabla_receta_extra)
        cursor.execute(sql_tabla_compras_producto)
        conn.commit()
        print("Tablas listas.")
    except Error as e:
        print(f"Error al crear las tablas: {e}")
    finally:
        if conn: conn.close()

def eliminar_base_datos():
    try:
        if os.path.exists(DB_FILE):
            os.remove(DB_FILE)
            return True
        return False
    except Exception as e:
        print(f"Error al eliminar la base de datos: {e}")
        return False

# --- Gestión de clave de acceso simple ---

CLAVE_FILE = os.path.join(application_path, ".clave_acceso")

def establecer_clave(clave):
    try:
        with open(CLAVE_FILE, 'w', encoding='utf-8') as f:
            f.write(clave.strip())
        return True
    except Exception as e:
        print(f"Error al establecer clave: {e}")
        return False

def obtener_clave():
    try:
        if os.path.exists(CLAVE_FILE):
            with open(CLAVE_FILE, 'r', encoding='utf-8') as f:
                return f.read().strip()
        return ""
    except Exception as e:
        print(f"Error al leer clave: {e}")
        return ""

# --- Funciones para ProductoAElaborar ---
# ... (el resto de las funciones se mantienen igual)

def agregar_producto_elaborar(nombre, descripcion, ganancia):
    sql = "INSERT INTO ProductoAElaborar(nombre, descripcion, ganancia_porcentaje) VALUES(?,?,?)"
    conn = crear_conexion()
    if not conn: return None
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (nombre, descripcion, ganancia))
        conn.commit()
        return cursor.lastrowid
    except Error as e:
        print(f"Error al agregar producto a elaborar: {e}")
        return None
    finally:
        if conn: conn.close()

def obtener_producto_por_id(id_producto):
    """Obtiene un producto específico por su ID."""
    sql = "SELECT id_producto, nombre, precio, cantidad_peso FROM Producto WHERE id_producto = ?"
    conn = crear_conexion()
    if not conn:
        return None
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (id_producto,))
        return cursor.fetchone()
    except Error as e:
        print(f"Error al obtener producto por ID: {e}")
        return None
    finally:
        if conn:
            conn.close()

def obtener_producto_por_nombre(nombre):
    """Obtiene un producto específico por su nombre."""
    sql = "SELECT * FROM Producto WHERE nombre = ?"
    conn = crear_conexion()
    if not conn:
        return None
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (nombre,))
        return cursor.fetchone()
    except Error as e:
        print(f"Error al obtener producto por nombre: {e}")
        return None
    finally:
        if conn:
            conn.close()

def obtener_productos_elaborar():
    conn = crear_conexion()
    if not conn: return []
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM ProductoAElaborar ORDER BY nombre")
        return cursor.fetchall()
    except Error as e:
        print(f"Error al obtener productos a elaborar: {e}")
        return []
    finally:
        if conn: conn.close()

def actualizar_producto_elaborar(id_elaborado, nombre, descripcion, ganancia):
    sql = "UPDATE ProductoAElaborar SET nombre = ?, descripcion = ?, ganancia_porcentaje = ? WHERE id_elaborado = ?"
    conn = crear_conexion()
    if not conn: return
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (nombre, descripcion, ganancia, id_elaborado))
        conn.commit()
    except Error as e:
        print(f"Error al actualizar producto a elaborar: {e}")
    finally:
        if conn: conn.close()

def eliminar_producto_elaborar(id_elaborado):
    sql = "DELETE FROM ProductoAElaborar WHERE id_elaborado = ?"
    conn = crear_conexion()
    if not conn: return
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (id_elaborado,))
        conn.commit()
    except Error as e:
        print(f"Error al eliminar producto a elaborar: {e}")
    finally:
        if conn: conn.close()

# --- Funciones para Receta ---

def obtener_receta_completa(id_elaborado):
    sql = """
    SELECT r.id_receta, p.nombre, r.cantidad, r.id_producto
    FROM Receta r
    JOIN Producto p ON r.id_producto = p.id_producto
    WHERE r.id_elaborado = ?
    ORDER BY p.nombre
    """
    conn = crear_conexion()
    if not conn: return []
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (id_elaborado,))
        return cursor.fetchall()
    except Error as e:
        print(f"Error al obtener receta: {e}")
        return []
    finally:
        if conn: conn.close()

def get_full_recipe_details(id_elaborado):
    """
    Consulta optimizada que obtiene todos los ingredientes de una receta con sus detalles
    en una sola llamada. Soluciona el problema de N+1 consultas.
    """
    sql = """
    SELECT
        r.id_receta,
        p.nombre,
        r.cantidad,
        p.id_producto,
        p.precio,          -- Precio del producto/ingrediente
        p.cantidad_peso    -- Cantidad/peso base del producto
    FROM Receta r
    JOIN Producto p ON r.id_producto = p.id_producto
    WHERE r.id_elaborado = ?
    ORDER BY p.nombre
    """
    conn = crear_conexion()
    if not conn: return []
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (id_elaborado,))
        return cursor.fetchall()
    except Error as e:
        print(f"Error al obtener detalles completos de receta: {e}")
        return []
    finally:
        if conn: conn.close()

def get_full_extras_details(id_elaborado):
    """
    Consulta optimizada para obtener todos los extras y sus detalles.
    """
    sql = """
    SELECT
        re.id_extra,
        p.nombre,
        re.cantidad,
        p.id_producto,
        p.precio,
        p.cantidad_peso
    FROM RecetaExtra re
    JOIN Producto p ON re.id_producto = p.id_producto
    WHERE re.id_elaborado = ?
    ORDER BY p.nombre
    """
    conn = crear_conexion()
    if not conn: return []
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (id_elaborado,))
        return cursor.fetchall()
    except Error as e:
        print(f"Error al obtener detalles completos de extras: {e}")
        return []
    finally:
        if conn: conn.close()

def agregar_ingrediente(id_elaborado, id_producto, cantidad):
    sql = "INSERT INTO Receta(id_elaborado, id_producto, cantidad) VALUES(?,?,?)"
    conn = crear_conexion()
    if not conn: return None
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (id_elaborado, id_producto, cantidad))
        conn.commit()
        return cursor.lastrowid
    except Error as e:
        print(f"Error al agregar ingrediente: {e}")
        return None
    finally:
        if conn: conn.close()

def clonar_receta(id_origen, id_destino):
    """Copia todos los ingredientes y extras de un producto de origen a uno de destino."""
    conn = crear_conexion()
    if not conn: return

    try:
        cursor = conn.cursor()
        
        # 1. Borrar la receta y extras actuales del producto de destino
        cursor.execute("DELETE FROM Receta WHERE id_elaborado = ?", (id_destino,))
        cursor.execute("DELETE FROM RecetaExtra WHERE id_elaborado = ?", (id_destino,))
        
        # 2. Obtener los ingredientes de la receta de origen
        cursor.execute("SELECT id_producto, cantidad FROM Receta WHERE id_elaborado = ?", (id_origen,))
        ingredientes_origen = cursor.fetchall()
        
        # 3. Insertar esos ingredientes en la receta de destino
        if ingredientes_origen:
            sql_insert_receta = "INSERT INTO Receta(id_elaborado, id_producto, cantidad) VALUES (?, ?, ?)"
            ingredientes_a_insertar = [
                (id_destino, id_producto, cantidad) for id_producto, cantidad in ingredientes_origen
            ]
            cursor.executemany(sql_insert_receta, ingredientes_a_insertar)
        
        # 4. Obtener los extras de la receta de origen
        cursor.execute("SELECT id_producto, cantidad FROM RecetaExtra WHERE id_elaborado = ?", (id_origen,))
        extras_origen = cursor.fetchall()

        # 5. Insertar esos extras en la receta de destino
        if extras_origen:
            sql_insert_extra = "INSERT INTO RecetaExtra(id_elaborado, id_producto, cantidad) VALUES (?, ?, ?)"
            extras_a_insertar = [
                (id_destino, id_producto, cantidad) for id_producto, cantidad in extras_origen
            ]
            cursor.executemany(sql_insert_extra, extras_a_insertar)

        conn.commit()
        print(f"Receta y extras clonados de {id_origen} a {id_destino}.")

    except Error as e:
        print(f"Error al clonar la receta: {e}")
        conn.rollback()
    finally:
        if conn:
            conn.close()

def eliminar_ingrediente(id_receta):
    sql = "DELETE FROM Receta WHERE id_receta = ?"
    conn = crear_conexion()
    if not conn: return
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (id_receta,))
        conn.commit()
    except Error as e:
        print(f"Error al eliminar ingrediente: {e}")
    finally:
        if conn: conn.close()

# --- Funciones para RecetaExtra (extras/sabores por producto elaborado) ---

def obtener_extras(id_elaborado):
    sql = """
    SELECT re.id_extra, re.id_producto, re.cantidad
    FROM RecetaExtra re
    WHERE re.id_elaborado = ?
    """
    conn = crear_conexion()
    if not conn: return []
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (id_elaborado,))
        return cursor.fetchall()
    except Error as e:
        print(f"Error al obtener extras: {e}")
        return []
    finally:
        if conn: conn.close()

def agregar_extra(id_elaborado, id_producto, cantidad):
    sql = "INSERT INTO RecetaExtra(id_elaborado, id_producto, cantidad) VALUES(?,?,?)"
    conn = crear_conexion()
    if not conn: return None
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (id_elaborado, id_producto, cantidad))
        conn.commit()
        return cursor.lastrowid
    except Error as e:
        print(f"Error al agregar extra: {e}")
        return None
    finally:
        if conn: conn.close()

def eliminar_extra(id_extra):
    sql = "DELETE FROM RecetaExtra WHERE id_extra = ?"
    conn = crear_conexion()
    if not conn: return
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (id_extra,))
        conn.commit()
    except Error as e:
        print(f"Error al eliminar extra: {e}")
    finally:
        if conn: conn.close()

def obtener_producto_elaborar_por_id(id_elaborado):
    conn = crear_conexion()
    if not conn: return None
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM ProductoAElaborar WHERE id_elaborado = ?", (id_elaborado,))
        return cursor.fetchone()
    except Error as e:
        print(f"Error al obtener producto a elaborar por id: {e}")
        return None
    finally:
        if conn: conn.close()

def obtener_detalle_receta(id_elaborado):
    sql = """
    SELECT
        p.nombre,
        p.precio,
        p.cantidad_peso,
        r.cantidad
    FROM Receta r
    JOIN Producto p ON r.id_producto = p.id_producto
    WHERE r.id_elaborado = ?
    """
    conn = crear_conexion()
    if not conn: return []
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (id_elaborado,))
        return cursor.fetchall()
    except Error as e:
        print(f"Error al obtener detalle de receta: {e}")
        return []
    finally:
        if conn: conn.close()

def obtener_detalle_extras(id_elaborado):
    sql = """
    SELECT
        p.nombre,
        p.precio,
        p.cantidad_peso,
        re.cantidad
    FROM RecetaExtra re
    JOIN Producto p ON re.id_producto = p.id_producto
    WHERE re.id_elaborado = ?
    """
    conn = crear_conexion()
    if not conn: return []
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (id_elaborado,))
        return cursor.fetchall()
    except Error as e:
        print(f"Error al obtener detalle de extras: {e}")
        return []
    finally:
        if conn: conn.close()

def calcular_costo_receta(id_elaborado):
    """Calcula el costo de la receta base y los extras para un producto a elaborar.

    Fórmula por ingrediente o extra:
      costo = (precio_producto / cantidad_peso_producto) * cantidad_en_receta
    Devuelve (costo_base, costo_extras, costo_total).
    """
    conn = crear_conexion()
    if not conn: return (0.0, 0.0, 0.0)
    try:
        cursor = conn.cursor()

        # Costo base (tabla Receta)
        cursor.execute(
            """
            SELECT COALESCE(SUM((p.precio / NULLIF(p.cantidad_peso, 0)) * r.cantidad), 0)
            FROM Receta r
            JOIN Producto p ON r.id_producto = p.id_producto
            WHERE r.id_elaborado = ?
            """,
            (id_elaborado,)
        )
        costo_base = cursor.fetchone()[0] or 0.0

        # Costo extras (tabla RecetaExtra)
        cursor.execute(
            """
            SELECT COALESCE(SUM((p.precio / NULLIF(p.cantidad_peso, 0)) * re.cantidad), 0)
            FROM RecetaExtra re
            JOIN Producto p ON re.id_producto = p.id_producto
            WHERE re.id_elaborado = ?
            """,
            (id_elaborado,)
        )
        costo_extras = cursor.fetchone()[0] or 0.0

        total = (costo_base or 0.0) + (costo_extras or 0.0)
        return (round(costo_base, 4), round(costo_extras, 4), round(total, 4))
    except Error as e:
        print(f"Error al calcular costo de receta: {e}")
        return (0.0, 0.0, 0.0)
    finally:
        if conn:
            conn.close()

# --- Funciones CRUD para Producto (Actualizadas) ---

def agregar_producto(nombre, precio, cantidad_peso, fecha):
    """Agrega un nuevo producto."""
    sql = "INSERT INTO Producto(nombre, precio, cantidad_peso, fecha) VALUES(?,?,?,?)"
    conn = crear_conexion()
    if not conn: return None
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (nombre, precio, cantidad_peso, fecha))
        conn.commit()
        return cursor.lastrowid
    except Error as e:
        print(f"Error al agregar producto: {e}")
        return None
    finally:
        if conn: conn.close()

def obtener_productos():
    """Obtiene todos los productos."""
    conn = crear_conexion()
    if not conn: return []
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Producto ORDER BY nombre")
        return cursor.fetchall()
    except Error as e:
        print(f"Error al obtener productos: {e}")
        return []
    finally:
        if conn: conn.close()

def producto_nombre_existe(nombre, id_actual=None):
    """Verifica si un nombre de producto ya existe, excluyendo un ID actual."""
    conn = crear_conexion()
    if not conn: return False
    try:
        cursor = conn.cursor()
        if id_actual:
            sql = "SELECT id_producto FROM Producto WHERE nombre = ? AND id_producto != ?"
            cursor.execute(sql, (nombre, id_actual))
        else:
            sql = "SELECT id_producto FROM Producto WHERE nombre = ?"
            cursor.execute(sql, (nombre,))
        
        if cursor.fetchone():
            return True
        return False
    except Error as e:
        print(f"Error al verificar si el nombre del producto existe: {e}")
        return False
    finally:
        if conn: conn.close()

def actualizar_producto(id_producto, nombre, precio, cantidad_peso, fecha):
    """Actualiza un producto existente."""
    sql = "UPDATE Producto SET nombre = ?, precio = ?, cantidad_peso = ?, fecha = ? WHERE id_producto = ?"
    conn = crear_conexion()
    if not conn: return
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (nombre, precio, cantidad_peso, fecha, id_producto))
        conn.commit()
    except Error as e:
        print(f"Error al actualizar producto: {e}")
    finally:
        if conn: conn.close()

def eliminar_producto(id_producto):
    """Elimina un producto."""
    sql = "DELETE FROM Producto WHERE id_producto = ?"
    conn = crear_conexion()
    if not conn: return
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (id_producto,))
        conn.commit()
    except Error as e:
        print(f"Error al eliminar producto: {e}")
    finally:
        if conn: conn.close()

# --- Funciones CRUD para MateriaPrima ---

def agregar_materiaprima(nombre, unidad):
    """Agrega una nueva materia prima."""
    sql = "INSERT INTO MateriaPrima(nombre, unidad) VALUES(?,?)"
    conn = crear_conexion()
    if not conn: return None
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (nombre, unidad))
        conn.commit()
        return cursor.lastrowid
    except Error as e:
        print(f"Error al agregar materia prima: {e}")
        return None
    finally:
        if conn: conn.close()

def obtener_materiasprimas():
    """Obtiene todas las materias primas."""
    conn = crear_conexion()
    if not conn: return []
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM MateriaPrima ORDER BY nombre")
        return cursor.fetchall()
    except Error as e:
        print(f"Error al obtener materias primas: {e}")
        return []
    finally:
        if conn: conn.close()

def actualizar_materiaprima(id_materia, nombre, unidad):
    """Actualiza una materia prima existente."""
    sql = "UPDATE MateriaPrima SET nombre = ?, unidad = ? WHERE id_materia = ?"
    conn = crear_conexion()
    if not conn: return
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (nombre, unidad, id_materia))
        conn.commit()
    except Error as e:
        print(f"Error al actualizar materia prima: {e}")
    finally:
        if conn: conn.close()

def eliminar_materiaprima(id_materia):
    """Elimina una materia prima."""
    sql = "DELETE FROM MateriaPrima WHERE id_materia = ?"
    conn = crear_conexion()
    if not conn: return
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (id_materia,))
        conn.commit()
    except Error as e:
        print(f"Error al eliminar materia prima: {e}")
    finally:
        if conn: conn.close()

# --- Funciones para Compras ---

def agregar_compra(id_materia, cantidad, precio_total, fecha_compra):
    """Registra una nueva compra en la base de datos."""
    sql = "INSERT INTO Compras(id_materia, cantidad, precio_total, fecha_compra) VALUES(?,?,?,?)"
    conn = crear_conexion()
    if not conn: return None
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (id_materia, cantidad, precio_total, fecha_compra))
        conn.commit()
        return cursor.lastrowid
    except Error as e:
        print(f"Error al registrar la compra: {e}")
        return None
    finally:
        if conn: conn.close()

def obtener_compras_con_detalle():
    """Obtiene el historial de compras con el nombre de la materia prima."""
    sql = """
    SELECT c.id_compra, c.fecha_compra, mp.nombre, c.cantidad, mp.unidad, c.precio_total
    FROM Compras c
    JOIN MateriaPrima mp ON c.id_materia = mp.id_materia
    ORDER BY c.fecha_compra DESC, c.id_compra DESC
    """
    conn = crear_conexion()
    if not conn: return []
    try:
        cursor = conn.cursor()
        cursor.execute(sql)
        return cursor.fetchall()
    except Error as e:
        print(f"Error al obtener el historial de compras: {e}")
        return []
    finally:
        if conn: conn.close()

# --- Compras por Producto ---

def agregar_compra_producto(id_producto, cantidad, precio_total, fecha_compra):
    sql = "INSERT INTO ComprasProducto(id_producto, cantidad, precio_total, fecha_compra) VALUES(?,?,?,?)"
    conn = crear_conexion()
    if not conn: return None
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (id_producto, cantidad, precio_total, fecha_compra))
        # Actualizar precio y fecha del producto con los datos de la compra
        cursor.execute(
            "UPDATE Producto SET precio = ?, fecha = ? WHERE id_producto = ?",
            (precio_total, fecha_compra, id_producto)
        )
        conn.commit()
        return cursor.lastrowid
    except Error as e:
        print(f"Error al registrar la compra (producto): {e}")
        return None
    finally:
        if conn: conn.close()

def obtener_compras_producto_con_detalle():
    sql = """
    SELECT c.id_compra, c.fecha_compra, p.nombre, c.cantidad, p.cantidad_peso, c.precio_total
    FROM ComprasProducto c
    JOIN Producto p ON c.id_producto = p.id_producto
    ORDER BY c.fecha_compra DESC, c.id_compra DESC
    """
    conn = crear_conexion()
    if not conn: return []
    try:
        cursor = conn.cursor()
        cursor.execute(sql)
        return cursor.fetchall()
    except Error as e:
        print(f"Error al obtener compras de producto: {e}")
        return []
    finally:
        if conn: conn.close()

def obtener_compras_por_rango_fecha(fecha_inicio, fecha_fin):
    """Obtiene el historial de compras con detalle de producto para un rango de fechas."""
    sql = """
    SELECT c.id_compra, c.fecha_compra, p.nombre, c.cantidad, p.cantidad_peso, c.precio_total
    FROM ComprasProducto c
    JOIN Producto p ON c.id_producto = p.id_producto
    WHERE c.fecha_compra BETWEEN ? AND ?
    ORDER BY c.fecha_compra DESC, c.id_compra DESC
    """
    conn = crear_conexion()
    if not conn: return []
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (fecha_inicio, fecha_fin))
        return cursor.fetchall()
    except Error as e:
        print(f"Error al obtener compras de producto por fecha: {e}")
        return []
    finally:
        if conn: conn.close()

def actualizar_compra_producto(id_compra, id_producto, cantidad, precio_total, fecha_compra):
    sql = "UPDATE ComprasProducto SET id_producto = ?, cantidad = ?, precio_total = ?, fecha_compra = ? WHERE id_compra = ?"
    conn = crear_conexion()
    if not conn: return
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (id_producto, cantidad, precio_total, fecha_compra, id_compra))
        conn.commit()
    except Error as e:
        print(f"Error al actualizar compra (producto): {e}")
    finally:
        if conn: conn.close()

def eliminar_compra_producto(id_compra):
    sql = "DELETE FROM ComprasProducto WHERE id_compra = ?"
    conn = crear_conexion()
    if not conn: return
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (id_compra,))
        conn.commit()
    except Error as e:
        print(f"Error al eliminar compra (producto): {e}")
    finally:
        if conn: conn.close()

# --- Funciones para el nuevo sistema de Ventas ---
def agregar_venta(fecha_venta, producto_vendido, cantidad, precio_costo, precio_venta):
    sql = "INSERT INTO ventas(fecha_venta, producto_vendido, cantidad, precio_costo, precio_venta) VALUES(?,?,?,?,?)"
    conn = crear_conexion()
    if not conn: return None
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (fecha_venta, producto_vendido, cantidad, precio_costo, precio_venta))
        conn.commit()
        return cursor.lastrowid
    except Error as e:
        print(f"Error al registrar la venta: {e}")
        return None
    finally:
        if conn: conn.close()

def agregar_forma_pago(venta_id, fecha, monto_efectivo, monto_punto, monto_movil):
    sql = "INSERT INTO formadepago(venta_id, fecha, montoefectivo, montoventapunto, montopagomovil) VALUES(?,?,?,?,?)"
    conn = crear_conexion()
    if not conn: return None
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (venta_id, fecha, monto_efectivo, monto_punto, monto_movil))
        conn.commit()
        return cursor.lastrowid
    except Error as e:
        print(f"Error al registrar la forma de pago: {e}")
        return None
    finally:
        if conn: conn.close()

def obtener_ventas_por_rango_fecha(fecha_inicio, fecha_fin):
    """Obtiene todas las ventas dentro de un rango de fechas, incluyendo el detalle del pago."""
    sql = """
    SELECT
        v.id,
        v.fecha_venta,
        v.producto_vendido,
        v.cantidad,
        v.precio_costo,
        v.precio_venta,
        (v.precio_venta - (v.precio_costo * v.cantidad)) as ganancia,
        fp.montoefectivo,
        fp.montoventapunto,
        fp.montopagomovil
    FROM ventas v
    LEFT JOIN formadepago fp ON v.id = fp.venta_id
    WHERE v.fecha_venta BETWEEN ? AND ?
    ORDER BY v.fecha_venta DESC, v.id DESC;
    """
    conn = crear_conexion()
    if not conn: return []
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (fecha_inicio, fecha_fin))
        return cursor.fetchall()
    except Error as e:
        print(f"Error al obtener ventas por fecha: {e}")
        return []
    finally:
        if conn: conn.close()

def eliminar_ventas_por_rango_fecha(fecha_inicio, fecha_fin):
    """Elimina todas las ventas y sus pagos asociados dentro de un rango de fechas."""
    sql = "DELETE FROM ventas WHERE fecha_venta BETWEEN ? AND ?"
    conn = crear_conexion()
    if not conn: return 0
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (fecha_inicio, fecha_fin))
        conn.commit()
        return cursor.rowcount # Devuelve el número de filas eliminadas
    except Error as e:
        print(f"Error al eliminar ventas por fecha: {e}")
        return 0
    finally:
        if conn: conn.close()

def obtener_resumen_productos_vendidos(fecha_inicio, fecha_fin):
    """
    Obtiene un resumen de productos vendidos en un rango de fechas,
    agrupando por producto y sumando cantidades y totales.
    """
    sql = """
    SELECT
        producto_vendido,
        SUM(cantidad) as total_cantidad,
        SUM(precio_venta) as total_vendido
    FROM ventas
    WHERE fecha_venta BETWEEN ? AND ?
    GROUP BY producto_vendido
    ORDER BY total_vendido DESC;
    """
    conn = crear_conexion()
    if not conn: return []
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (fecha_inicio, fecha_fin))
        return cursor.fetchall()
    except Error as e:
        print(f"Error al obtener resumen de productos vendidos: {e}")
        return []
    finally:
        if conn: conn.close()




if __name__ == '__main__':
    crear_tablas()

# --- Funciones de Verificación ---

def ingrediente_existe(id_elaborado, id_producto):
    """Verifica si un ingrediente ya existe en una receta."""
    sql = "SELECT COUNT(*) FROM Receta WHERE id_elaborado = ? AND id_producto = ?"
    conn = crear_conexion()
    if not conn: return False
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (id_elaborado, id_producto))
        count = cursor.fetchone()[0]
        return count > 0
    except Error as e:
        print(f"Error al verificar ingrediente: {e}")
        return False
    finally:
        if conn: conn.close()

def extra_existe(id_elaborado, id_producto):
    """Verifica si un extra ya existe en una receta."""
    sql = "SELECT COUNT(*) FROM RecetaExtra WHERE id_elaborado = ? AND id_producto = ?"
    conn = crear_conexion()
    if not conn: return False
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (id_elaborado, id_producto))
        count = cursor.fetchone()[0]
        return count > 0
    except Error as e:
        print(f"Error al verificar extra: {e}")
        return False
    finally:
        if conn: conn.close()

def actualizar_cantidad_ingrediente(id_receta, nueva_cantidad):
    """Actualiza la cantidad de un ingrediente en la receta."""
    sql = "UPDATE Receta SET cantidad = ? WHERE id_receta = ?"
    conn = crear_conexion()
    if not conn: return
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (nueva_cantidad, id_receta))
        conn.commit()
    except Error as e:
        print(f"Error al actualizar cantidad de ingrediente: {e}")
    finally:
        if conn: conn.close()

def actualizar_cantidad_extra(id_extra, nueva_cantidad):
    """Actualiza la cantidad de un extra en la receta."""
    sql = "UPDATE RecetaExtra SET cantidad = ? WHERE id_extra = ?"
    conn = crear_conexion()
    if not conn: return
    try:
        cursor = conn.cursor()
        cursor.execute(sql, (nueva_cantidad, id_extra))
        conn.commit()
    except Error as e:
        print(f"Error al actualizar cantidad de extra: {e}")
    finally:
        if conn: conn.close()