# ============================================================
# database.py — Configuración SQLite Chef-Costos
# ============================================================
import sqlite3
import os

DB_NAME = os.path.join(os.path.dirname(__file__), "chef_costos.db")

def crear_base_datos():
    conexion = sqlite3.connect(DB_NAME)
    conexion.execute("PRAGMA foreign_keys = ON")
    cursor = conexion.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS ingredientes (
        nombre TEXT PRIMARY KEY,
        historico REAL NOT NULL,
        mercado REAL NOT NULL,
        unidad TEXT NOT NULL
    )""")
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS platos (
        nombre TEXT PRIMARY KEY
    )""")
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS recetas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        plato TEXT NOT NULL,
        ingrediente TEXT NOT NULL,
        cantidad REAL NOT NULL,
        UNIQUE(plato, ingrediente),
        FOREIGN KEY (plato) REFERENCES platos(nombre) ON DELETE CASCADE ON UPDATE CASCADE,
        FOREIGN KEY (ingrediente) REFERENCES ingredientes(nombre) ON DELETE CASCADE ON UPDATE CASCADE
    )""")
    conexion.commit()
    conexion.close()
