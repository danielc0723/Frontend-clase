
import sqlite3

class Plato:
    def __init__(self, nombre):
        self.nombre = nombre
    def __str__(self):
        return f"🍽️ {self.nombre}"

class GestorPlatos:
    def __init__(self, db_name):
        self.db_name = db_name
    def crear_tabla(self):
        with sqlite3.connect(self.db_name) as conn:
            conn.execute("PRAGMA foreign_keys = ON")
            conn.cursor().execute("CREATE TABLE IF NOT EXISTS platos (nombre TEXT PRIMARY KEY)")
            conn.commit()
    def crear(self, nombre):
        if not nombre.strip():
            return "❌ Nombre inválido"
        try:
            with sqlite3.connect(self.db_name) as conn:
                conn.execute("PRAGMA foreign_keys = ON")
                conn.cursor().execute("INSERT INTO platos VALUES (?)", (nombre,))
                conn.commit()
            return "✅ Plato registrado correctamente"
        except sqlite3.IntegrityError:
            return "❌ El plato ya existe"
    def leer(self, nombre):
        with sqlite3.connect(self.db_name) as conn:
            cur = conn.cursor()
            cur.execute("SELECT nombre FROM platos WHERE nombre=?", (nombre,))
            dato = cur.fetchone()
            return Plato(dato[0]) if dato else None
    def listar(self):
        with sqlite3.connect(self.db_name) as conn:
            cur = conn.cursor()
            cur.execute("SELECT nombre FROM platos ORDER BY nombre")
            return [Plato(d[0]) for d in cur.fetchall()]
    def eliminar(self, nombre):
        if not self.existe(nombre):
            return "❌ Plato no encontrado"
        with sqlite3.connect(self.db_name) as conn:
            conn.execute("PRAGMA foreign_keys = ON")
            conn.cursor().execute("DELETE FROM platos WHERE nombre=?", (nombre,))
            conn.commit()
        return "✅ Plato eliminado correctamente"
    def existe(self, nombre):
        return self.leer(nombre) is not None
    def total_platos(self):
        with sqlite3.connect(self.db_name) as conn:
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) FROM platos")
            return cur.fetchone()[0]
