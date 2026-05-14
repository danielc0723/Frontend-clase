
import sqlite3

class Receta:
    def __init__(self, plato, ingrediente, cantidad):
        self.plato = plato
        self.ingrediente = ingrediente
        self.cantidad = cantidad
    def __str__(self):
        return (f"🍽️ Plato: {self.plato:<20} | "
                f"Ingrediente: {self.ingrediente:<20} | Cantidad: {self.cantidad}")

class GestorRecetas:
    def __init__(self, db_name):
        self.db_name = db_name
    def crear_tabla(self):
        with sqlite3.connect(self.db_name) as conn:
            conn.execute("PRAGMA foreign_keys = ON")
            conn.cursor().execute("""CREATE TABLE IF NOT EXISTS recetas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                plato TEXT NOT NULL, ingrediente TEXT NOT NULL, cantidad REAL NOT NULL,
                UNIQUE(plato, ingrediente),
                FOREIGN KEY (plato) REFERENCES platos(nombre) ON DELETE CASCADE ON UPDATE CASCADE,
                FOREIGN KEY (ingrediente) REFERENCES ingredientes(nombre) ON DELETE CASCADE ON UPDATE CASCADE
            )""")
            conn.commit()
    def crear(self, plato, ingrediente, cantidad):
        if cantidad <= 0:
            return "❌ Cantidad inválida"
        if self.existe(plato, ingrediente):
            return "❌ El ingrediente ya está en la receta"
        try:
            with sqlite3.connect(self.db_name) as conn:
                conn.execute("PRAGMA foreign_keys = ON")
                conn.cursor().execute(
                    "INSERT INTO recetas (plato,ingrediente,cantidad) VALUES (?,?,?)",
                    (plato, ingrediente, cantidad))
                conn.commit()
            return "✅ Ingrediente agregado a la receta"
        except sqlite3.Error as e:
            return f"❌ Error: {e}"
    def leer_por_plato(self, plato):
        with sqlite3.connect(self.db_name) as conn:
            cur = conn.cursor()
            cur.execute("SELECT plato,ingrediente,cantidad FROM recetas WHERE plato=? ORDER BY ingrediente", (plato,))
            return [Receta(*d) for d in cur.fetchall()]
    def listar(self):
        with sqlite3.connect(self.db_name) as conn:
            cur = conn.cursor()
            cur.execute("SELECT plato,ingrediente,cantidad FROM recetas ORDER BY plato")
            return [Receta(*d) for d in cur.fetchall()]
    def actualizar(self, plato, ingrediente, nueva_cantidad):
        if nueva_cantidad <= 0:
            return "❌ Cantidad inválida"
        if not self.existe(plato, ingrediente):
            return "❌ El ingrediente no existe en la receta"
        with sqlite3.connect(self.db_name) as conn:
            conn.execute("PRAGMA foreign_keys = ON")
            conn.cursor().execute(
                "UPDATE recetas SET cantidad=? WHERE plato=? AND ingrediente=?",
                (nueva_cantidad, plato, ingrediente))
            conn.commit()
        return "✅ Cantidad actualizada correctamente"
    def eliminar(self, plato, ingrediente):
        if not self.existe(plato, ingrediente):
            return "❌ El ingrediente no existe en la receta"
        with sqlite3.connect(self.db_name) as conn:
            conn.execute("PRAGMA foreign_keys = ON")
            conn.cursor().execute("DELETE FROM recetas WHERE plato=? AND ingrediente=?", (plato,ingrediente))
            conn.commit()
        return "✅ Ingrediente eliminado de la receta"
    def existe(self, plato, ingrediente):
        with sqlite3.connect(self.db_name) as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM recetas WHERE plato=? AND ingrediente=?", (plato,ingrediente))
            return cur.fetchone() is not None
    def calcular_costo_plato(self, plato, gestor_ingredientes):
        recetas = self.leer_por_plato(plato)
        total = 0
        for receta in recetas:
            ing = gestor_ingredientes.leer(receta.ingrediente)
            if ing:
                total += ing.precio_mercado * receta.cantidad
        return total
    def precio_sugerido(self, plato, gestor_ingredientes, margen=35):
        costo = self.calcular_costo_plato(plato, gestor_ingredientes)
        return costo * (1 + margen / 100)
    def total_recetas(self):
        with sqlite3.connect(self.db_name) as conn:
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) FROM recetas")
            return cur.fetchone()[0]
