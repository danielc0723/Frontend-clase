# 🍴 Chef-Costos — Sistema de Gestión de Costos

**Proyecto Corte 3 | Fundamentos de Programación**  
Alejandra León · Samuel Simancas · Daniel Camacho

---

## 📁 Estructura del Proyecto

```
Proyecto_Corte3/
│
├── main.py                         ← Orquestador principal (punto de entrada)
│
├── Backend/
│   ├── __init__.py
│   ├── database.py                 ← Configuración SQLite y creación de tablas
│   ├── ingredientes.py             ← CRUD de ingredientes + cálculo de inflación
│   ├── platos.py                   ← CRUD de platos del menú
│   ├── recetas.py                  ← CRUD de recetas + cálculo de costos
│   ├── alertas.py                  ← Sistema de alertas por inflación
│   ├── reportes.py                 ← Generación de reportes
│   └── chef_costos.db              ← Base de datos SQLite (se genera automáticamente)
│
└── Frontend/
    ├── __init__.py
    ├── interfaz.py                 ← GUI completa con Tkinter + Pillow
    └── imagenes/
        └── logo.png                ← Logo del sistema
```

---

## 🚀 Cómo ejecutar

### 1. Instalar dependencias
```bash
pip install Pillow
```

### 2. Ejecutar desde la raíz
```bash
python main.py
```

---

## 🖥️ Pantallas de la aplicación

| Pestaña | Función |
|---|---|
| 🥬 Ingredientes | Registrar, ver y eliminar ingredientes con precios históricos y de mercado |
| 🍽️ Platos | Gestionar platos del menú y ver su costo/precio sugerido |
| 📋 Recetas | Asociar ingredientes a platos con cantidades específicas |
| 🚨 Alertas | Ver ingredientes cuya inflación supera el umbral (20%) |
| 📊 Reportes | Reporte financiero: costos, ventas proyectadas y ganancias |

---

## ✅ Requisitos del proyecto cubiertos

- [x] Estructura `Backend/`, `Frontend/`, `main.py` en raíz
- [x] GUI con `Label`, `Entry`, `Button` (Registrar + Limpiar)
- [x] Logo integrado con **Pillow** (`Frontend/imagenes/logo.png`)
- [x] Validaciones con `try-except` y `messagebox` (errores y éxito)
- [x] Datos persistidos en **SQLite** (`chef_costos.db`)
- [x] Módulos Backend: `database`, `ingredientes`, `platos`, `recetas`, `alertas`

---

## 🛠 Tecnologías

| Herramienta | Uso |
|---|---|
| Python 3.x | Lenguaje principal |
| Tkinter | Interfaz gráfica (GUI) |
| Pillow (PIL) | Logo de la aplicación |
| SQLite3 | Base de datos local |
| ttk.Treeview | Tablas interactivas |
