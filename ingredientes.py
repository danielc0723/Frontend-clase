
import sqlite3
import os
DB_NAME = os.path.join(os.path.dirname(__file__), "chef_costos.db")

class Ingrediente:
    def __init__(self, nombre, precio_historico, precio_mercado, unidad):
        self.nombre = nombre
        self.precio_historico = precio_historico
        self.precio_mercado = precio_mercado
        self.unidad = unidad
    def calcular_inflacion(self):
        if self.precio_historico <= 0:
            return 0
        return ((self.precio_mercado - self.precio_historico) / self.precio_historico) * 100
    def tiene_alerta(self, umbral=20):
        return self.calcular_inflacion() > umbral
    def __str__(self):
        return (f"{self.nombre:<25} | Histórico: ${self.precio_historico:,.0f} | "
                f"Mercado: ${self.precio_mercado:,.0f} | Unidad: {self.unidad}")

class GestorIngredientes:
    def __init__(self, db_name):
        self.db_name = db_name
    def crear_tabla(self):
        with sqlite3.connect(self.db_name) as conn:
            conn.execute("PRAGMA foreign_keys = ON")
            conn.cursor().execute("""CREATE TABLE IF NOT EXISTS ingredientes (
                nombre TEXT PRIMARY KEY, historico REAL NOT NULL,
                mercado REAL NOT NULL, unidad TEXT NOT NULL)""")
            conn.commit()
    def crear(self, nombre, historico, mercado, unidad):
        if not nombre.strip():
            return "❌ Nombre inválido"
        if historico <= 0 or mercado <= 0:
            return "❌ Los precios deben ser mayores a cero"
        try:
            with sqlite3.connect(self.db_name) as conn:
                conn.execute("PRAGMA foreign_keys = ON")
                conn.cursor().execute("INSERT INTO ingredientes VALUES (?,?,?,?)",
                                      (nombre, historico, mercado, unidad))
                conn.commit()
            return "✅ Ingrediente registrado correctamente"
        except sqlite3.IntegrityError:
            return "❌ El ingrediente ya existe"
    def leer(self, nombre):
        with sqlite3.connect(self.db_name) as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM ingredientes WHERE nombre=?", (nombre,))
            dato = cur.fetchone()
            if dato:
                return Ingrediente(dato[0], dato[1], dato[2], dato[3])
            return None
    def listar(self):
        with sqlite3.connect(self.db_name) as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM ingredientes ORDER BY nombre")
            return [Ingrediente(d[0],d[1],d[2],d[3]) for d in cur.fetchall()]
    def actualizar(self, nombre, historico=None, mercado=None, unidad=None):
        ing = self.leer(nombre)
        if not ing:
            return "❌ Ingrediente no encontrado"
        historico = historico if historico is not None else ing.precio_historico
        mercado   = mercado   if mercado   is not None else ing.precio_mercado
        unidad    = unidad    if unidad    is not None else ing.unidad
        if historico <= 0 or mercado <= 0:
            return "❌ Los precios deben ser mayores a cero"
        with sqlite3.connect(self.db_name) as conn:
            conn.execute("PRAGMA foreign_keys = ON")
            conn.cursor().execute(
                "UPDATE ingredientes SET historico=?,mercado=?,unidad=? WHERE nombre=?",
                (historico, mercado, unidad, nombre))
            conn.commit()
        return "✅ Ingrediente actualizado correctamente"
    def eliminar(self, nombre):
        if not self.existe(nombre):
            return "❌ Ingrediente no encontrado"
        with sqlite3.connect(self.db_name) as conn:
            conn.execute("PRAGMA foreign_keys = ON")
            conn.cursor().execute("DELETE FROM ingredientes WHERE nombre=?", (nombre,))
            conn.commit()
        return "✅ Ingrediente eliminado correctamente"
    def existe(self, nombre):
        return self.leer(nombre) is not None
    def cargar_datos_iniciales(self, datos):
        with sqlite3.connect(self.db_name) as conn:
            conn.execute("PRAGMA foreign_keys = ON")
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) FROM ingredientes")
            if cur.fetchone()[0] == 0:
                for nombre, info in datos.items():
                    cur.execute("INSERT INTO ingredientes VALUES (?,?,?,?)",
                                (nombre, info["historico"], info["mercado"], info["unidad"]))
                conn.commit()
    def total_ingredientes(self):
        with sqlite3.connect(self.db_name) as conn:
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) FROM ingredientes")
            return cur.fetchone()[0]
