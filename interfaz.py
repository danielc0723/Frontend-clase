"""
interfaz.py — Frontend de Chef-Costos
GUI construida con Tkinter + Pillow.
Conecta directamente con los módulos Backend del proyecto.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os

# ── Path al Backend ────────────────────────────────────────────────────────────
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from Backend.database    import crear_base_datos, DB_NAME
from Backend.ingredientes import GestorIngredientes
from Backend.platos       import GestorPlatos
from Backend.recetas      import GestorRecetas
from Backend.alertas      import GestorAlertas

try:
    from PIL import Image, ImageTk
    PILLOW_OK = True
except ImportError:
    PILLOW_OK = False

# ══════════════════════════════════════════════════════════════════════════════
#  PALETA DE COLORES — tema restaurante oscuro/cálido
# ══════════════════════════════════════════════════════════════════════════════
C = {
    "fondo":       "#1A1008",   # Café muy oscuro
    "panel":       "#241508",   # Panel lateral
    "panel2":      "#2E1D0E",   # Panel secundario
    "acento":      "#DC5028",   # Naranja/rojo chef
    "acento2":     "#E8A040",   # Dorado
    "verde":       "#4CAF7D",   # Éxito
    "rojo":        "#E05050",   # Error / alerta
    "texto":       "#F5ECD8",   # Crema
    "subtexto":    "#A8906A",   # Marrón claro
    "entrada":     "#3A2410",   # Fondo de campos
    "borde":       "#5A3820",   # Bordes
    "tabla_par":   "#2A1A0C",
    "tabla_impar": "#221408",
    "sel":         "#DC5028",
}

F = {
    "titulo":    ("Segoe UI", 13, "bold"),
    "label":     ("Segoe UI", 9, "bold"),
    "entry":     ("Segoe UI", 10),
    "btn":       ("Segoe UI", 9, "bold"),
    "tabla":     ("Segoe UI", 9),
    "header":    ("Segoe UI", 10, "bold"),
    "pequeño":   ("Segoe UI", 8),
}

# ══════════════════════════════════════════════════════════════════════════════
#  DATOS INICIALES
# ══════════════════════════════════════════════════════════════════════════════
INGREDIENTES_INICIALES = {
    "Pechuga de pollo": {"historico": 12000, "mercado": 15500, "unidad": "kg"},
    "Arroz blanco":     {"historico": 2500,  "mercado": 3200,  "unidad": "kg"},
    "Aceite vegetal":   {"historico": 8000,  "mercado": 11000, "unidad": "litro"},
    "Papa criolla":     {"historico": 1800,  "mercado": 2100,  "unidad": "kg"},
}
PLATOS_INICIALES = {
    "Bandeja Paisa": {"Arroz blanco": 0.2, "Pechuga de pollo": 0.25, "Aceite vegetal": 0.05},
    "Ajiaco":        {"Papa criolla": 0.3, "Pechuga de pollo": 0.2},
}
UMBRAL_INFLACION = 20
MARGEN_VENTA     = 35


# ══════════════════════════════════════════════════════════════════════════════
#  UTILIDADES DE ESTILO
# ══════════════════════════════════════════════════════════════════════════════
def estilo_treeview(nombre_estilo):
    s = ttk.Style()
    s.theme_use("clam")
    s.configure(f"{nombre_estilo}.Treeview",
                background=C["tabla_impar"], foreground=C["texto"],
                fieldbackground=C["tabla_impar"], font=F["tabla"],
                rowheight=24, borderwidth=0)
    s.configure(f"{nombre_estilo}.Treeview.Heading",
                background=C["panel"], foreground=C["acento2"],
                font=F["header"], relief="flat")
    s.map(f"{nombre_estilo}.Treeview",
          background=[("selected", C["sel"])],
          foreground=[("selected", "white")])
    return s

def separador(parent, color=None):
    tk.Frame(parent, bg=color or C["acento"], height=2).pack(fill="x", padx=16, pady=(2, 10))

def titulo_seccion(parent, texto, icono=""):
    f = tk.Frame(parent, bg=C["panel2"])
    f.pack(fill="x", padx=16, pady=(14, 0))
    tk.Label(f, text=f"{icono} {texto}", bg=C["panel2"],
             fg=C["texto"], font=F["titulo"]).pack(side="left")
    separador(parent)
    return f

def campo(parent, label, bg=None):
    bg = bg or C["panel2"]
    tk.Label(parent, text=label, bg=bg, fg=C["subtexto"], font=F["label"]).pack(
        anchor="w", padx=16, pady=(6, 1))
    e = tk.Entry(parent, bg=C["entrada"], fg=C["texto"], font=F["entry"],
                 insertbackground=C["texto"], relief="flat", bd=6)
    e.pack(fill="x", padx=16, ipady=5)
    return e

def boton(parent, texto, cmd, color=None, fg="white"):
    color = color or C["acento"]
    b = tk.Button(parent, text=texto, command=cmd,
                  bg=color, fg=fg, font=F["btn"],
                  relief="flat", cursor="hand2", bd=0,
                  padx=10, pady=7,
                  activebackground=C["borde"], activeforeground="white")
    return b


# ══════════════════════════════════════════════════════════════════════════════
#  VENTANA PRINCIPAL
# ══════════════════════════════════════════════════════════════════════════════
class ChefCostosApp:

    def __init__(self, root: tk.Tk):
        self.root = root
        # ── Gestores ──────────────────────────────────────────────────────────
        crear_base_datos()
        self.gi  = GestorIngredientes(DB_NAME)
        self.gp  = GestorPlatos(DB_NAME)
        self.grc = GestorRecetas(DB_NAME)
        self.ga  = GestorAlertas(UMBRAL_INFLACION)
        self.gi.crear_tabla()
        self.gp.crear_tabla()
        self.grc.crear_tabla()
        self._cargar_datos_iniciales()
        # ── UI ────────────────────────────────────────────────────────────────
        self._configurar_ventana()
        self._construir_ui()

    # ─────────────────────────────────────────────────────────────────────────
    def _configurar_ventana(self):
        self.root.title("Chef-Costos — Gestión de Costos")
        self.root.geometry("1100x700")
        self.root.minsize(900, 600)
        self.root.configure(bg=C["fondo"])
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth()  - 1100) // 2
        y = (self.root.winfo_screenheight() - 700)  // 2
        self.root.geometry(f"1100x700+{x}+{y}")

    def _cargar_datos_iniciales(self):
        self.gi.cargar_datos_iniciales(INGREDIENTES_INICIALES)
        for plato, receta in PLATOS_INICIALES.items():
            if not self.gp.existe(plato):
                self.gp.crear(plato)
                for ing, cant in receta.items():
                    self.grc.crear(plato, ing, cant)

    # ─────────────────────────────────────────────────────────────────────────
    #  ESTRUCTURA PRINCIPAL
    # ─────────────────────────────────────────────────────────────────────────
    def _construir_ui(self):
        self._barra_superior()
        # Contenedor principal: sidebar + notebook
        main = tk.Frame(self.root, bg=C["fondo"])
        main.pack(fill="both", expand=True)
        self._sidebar(main)
        self._area_contenido(main)

    # ─────────────────────────────────────────────────────────────────────────
    #  BARRA SUPERIOR CON LOGO (Pillow)
    # ─────────────────────────────────────────────────────────────────────────
    def _barra_superior(self):
        barra = tk.Frame(self.root, bg=C["panel"], height=80)
        barra.pack(fill="x")
        barra.pack_propagate(False)

        logo_path = os.path.join(
            os.path.dirname(__file__), "imagenes", "logo.png"
        )
        if PILLOW_OK and os.path.exists(logo_path):
            try:
                img = Image.open(logo_path).resize((380, 70), Image.LANCZOS)
                self._logo = ImageTk.PhotoImage(img)
                tk.Label(barra, image=self._logo, bg=C["panel"]).pack(
                    side="left", padx=18, pady=5)
            except Exception:
                self._logo_texto(barra)
        else:
            self._logo_texto(barra)

        # Indicadores de estado
        estado = tk.Frame(barra, bg=C["panel"])
        estado.pack(side="right", padx=18)
        alertas = self.ga.analizar(self.gi)
        color_alerta = C["rojo"] if alertas else C["verde"]
        txt_alerta   = f"⚠ {len(alertas)} alertas activas" if alertas else "✅ Sin alertas"
        tk.Label(estado, text=txt_alerta,  bg=C["panel"], fg=color_alerta,
                 font=("Segoe UI", 9, "bold")).pack(anchor="e")
        tk.Label(estado, text="Base de datos conectada", bg=C["panel"],
                 fg=C["subtexto"], font=F["pequeño"]).pack(anchor="e")

    def _logo_texto(self, parent):
        f = tk.Frame(parent, bg=C["panel"])
        f.pack(side="left", padx=18, pady=10)
        tk.Label(f, text="🍴 Chef-Costos", bg=C["panel"],
                 fg=C["acento"], font=("Segoe UI", 20, "bold")).pack(anchor="w")
        tk.Label(f, text="Gestión de Costos para Restaurantes", bg=C["panel"],
                 fg=C["subtexto"], font=F["pequeño"]).pack(anchor="w")

    # ─────────────────────────────────────────────────────────────────────────
    #  SIDEBAR
    # ─────────────────────────────────────────────────────────────────────────
    def _sidebar(self, parent):
        self.sidebar = tk.Frame(parent, bg=C["panel"], width=170)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        tk.Label(self.sidebar, text="MENÚ", bg=C["panel"],
                 fg=C["subtexto"], font=("Segoe UI", 8, "bold")).pack(pady=(18, 4))
        tk.Frame(self.sidebar, bg=C["borde"], height=1).pack(fill="x", padx=12)

        self.tab_actual = tk.StringVar(value="ingredientes")
        tabs = [
            ("🥬", "Ingredientes",  "ingredientes"),
            ("🍽️", "Platos",       "platos"),
            ("📋", "Recetas",       "recetas"),
            ("🚨", "Alertas",       "alertas"),
            ("📊", "Reportes",      "reportes"),
        ]
        self.btns_sidebar = {}
        for icono, label, clave in tabs:
            b = tk.Button(
                self.sidebar, text=f"  {icono}  {label}",
                command=lambda c=clave: self._cambiar_tab(c),
                bg=C["panel"], fg=C["texto"], font=("Segoe UI", 10),
                relief="flat", cursor="hand2", anchor="w", bd=0,
                padx=8, pady=10,
                activebackground=C["acento"], activeforeground="white"
            )
            b.pack(fill="x", padx=4, pady=1)
            self.btns_sidebar[clave] = b

        self._resaltar_sidebar("ingredientes")

    def _resaltar_sidebar(self, activo):
        for clave, btn in self.btns_sidebar.items():
            if clave == activo:
                btn.configure(bg=C["acento"], fg="white")
            else:
                btn.configure(bg=C["panel"], fg=C["texto"])

    def _cambiar_tab(self, clave):
        self.tab_actual.set(clave)
        self._resaltar_sidebar(clave)
        for frame in self.frames.values():
            frame.pack_forget()
        self.frames[clave].pack(fill="both", expand=True)
        # Refrescar tablas al cambiar
        if clave == "ingredientes": self._refrescar_tabla_ingredientes()
        if clave == "platos":       self._refrescar_tabla_platos()
        if clave == "recetas":      self._refrescar_tabla_recetas()
        if clave == "alertas":      self._refrescar_alertas()
        if clave == "reportes":     self._refrescar_reportes()

    # ─────────────────────────────────────────────────────────────────────────
    #  ÁREA DE CONTENIDO (frames por sección)
    # ─────────────────────────────────────────────────────────────────────────
    def _area_contenido(self, parent):
        self.contenido = tk.Frame(parent, bg=C["fondo"])
        self.contenido.pack(side="left", fill="both", expand=True, padx=8, pady=8)

        self.frames = {
            "ingredientes": tk.Frame(self.contenido, bg=C["fondo"]),
            "platos":       tk.Frame(self.contenido, bg=C["fondo"]),
            "recetas":      tk.Frame(self.contenido, bg=C["fondo"]),
            "alertas":      tk.Frame(self.contenido, bg=C["fondo"]),
            "reportes":     tk.Frame(self.contenido, bg=C["fondo"]),
        }
        self._tab_ingredientes(self.frames["ingredientes"])
        self._tab_platos(      self.frames["platos"])
        self._tab_recetas(     self.frames["recetas"])
        self._tab_alertas(     self.frames["alertas"])
        self._tab_reportes(    self.frames["reportes"])

        # Mostrar la primera tab
        self.frames["ingredientes"].pack(fill="both", expand=True)

    # ══════════════════════════════════════════════════════════════════════════
    #  TAB: INGREDIENTES
    # ══════════════════════════════════════════════════════════════════════════
    def _tab_ingredientes(self, parent):
        parent.columnconfigure(0, weight=1)
        parent.columnconfigure(1, weight=2)
        parent.rowconfigure(0, weight=1)

        # ── Panel formulario ──────────────────────────────────────────────────
        pf = tk.Frame(parent, bg=C["panel2"])
        pf.grid(row=0, column=0, sticky="nsew", padx=(0, 6))

        titulo_seccion(pf, "Registrar Ingrediente", "🥬")

        self.ing_nombre    = campo(pf, "Nombre *")
        self.ing_historico = campo(pf, "Precio histórico (COP) *")
        self.ing_mercado   = campo(pf, "Precio de mercado (COP) *")
        self.ing_unidad    = campo(pf, "Unidad (kg, litro, etc.) *")

        fb = tk.Frame(pf, bg=C["panel2"])
        fb.pack(fill="x", padx=16, pady=(16, 6))
        boton(fb, "✔  Registrar", self._registrar_ingrediente).pack(
            side="left", expand=True, fill="x", padx=(0, 4))
        boton(fb, "↺  Limpiar", self._limpiar_ingrediente,
              color=C["entrada"]).pack(side="left", expand=True, fill="x")

        boton(pf, "🗑  Eliminar seleccionado",
              self._eliminar_ingrediente, color=C["rojo"]
              ).pack(fill="x", padx=16, pady=(8, 4))

        self.lbl_ing_status = tk.Label(pf, text="", bg=C["panel2"],
                                       fg=C["subtexto"], font=F["pequeño"])
        self.lbl_ing_status.pack(pady=(4, 8))

        # ── Panel tabla ───────────────────────────────────────────────────────
        pt = tk.Frame(parent, bg=C["panel2"])
        pt.grid(row=0, column=1, sticky="nsew")

        titulo_seccion(pt, "Ingredientes Registrados", "📋")

        estilo_treeview("Ing")
        cols = ("Nombre", "Histórico", "Mercado", "Unidad", "Inflación %", "Estado")
        ft = tk.Frame(pt, bg=C["panel2"])
        ft.pack(fill="both", expand=True, padx=16, pady=(0, 10))
        sb = ttk.Scrollbar(ft, orient="vertical")
        self.tabla_ing = ttk.Treeview(ft, columns=cols, show="headings",
                                      style="Ing.Treeview", yscrollcommand=sb.set)
        sb.config(command=self.tabla_ing.yview)
        sb.pack(side="right", fill="y")
        self.tabla_ing.pack(fill="both", expand=True)

        anchos = {"Nombre": 160, "Histórico": 90, "Mercado": 90,
                  "Unidad": 65, "Inflación %": 80, "Estado": 70}
        for col in cols:
            self.tabla_ing.heading(col, text=col)
            self.tabla_ing.column(col, width=anchos[col], anchor="center")
        self.tabla_ing.tag_configure("alerta", foreground="#FF8C66")
        self.tabla_ing.tag_configure("ok",     foreground=C["verde"])

        self._refrescar_tabla_ingredientes()

    def _registrar_ingrediente(self):
        nombre    = self.ing_nombre.get().strip()
        hist_str  = self.ing_historico.get().strip()
        merc_str  = self.ing_mercado.get().strip()
        unidad    = self.ing_unidad.get().strip()
        try:
            if not nombre:
                raise ValueError("El nombre no puede estar vacío.")
            if len(nombre) < 2:
                raise ValueError("El nombre debe tener al menos 2 caracteres.")
            if not unidad:
                raise ValueError("La unidad no puede estar vacía.")
            try:
                historico = float(hist_str.replace(",", "."))
            except ValueError:
                raise ValueError("El precio histórico debe ser un número (Ej: 12000).")
            try:
                mercado = float(merc_str.replace(",", "."))
            except ValueError:
                raise ValueError("El precio de mercado debe ser un número (Ej: 15500).")
            if historico <= 0 or mercado <= 0:
                raise ValueError("Los precios deben ser mayores a cero.")

            resultado = self.gi.crear(nombre, historico, mercado, unidad)

            if "❌" in resultado:
                messagebox.showerror("Error al registrar", resultado)
            else:
                messagebox.showinfo("✔ Registro exitoso",
                                    f"El ingrediente '{nombre}' fue registrado correctamente.")
                self._limpiar_ingrediente()
                self._refrescar_tabla_ingredientes()
                self._actualizar_status_ing()

        except ValueError as e:
            messagebox.showerror("⚠ Error de validación", str(e))
        except Exception as e:
            messagebox.showerror("Error inesperado", f"Error al guardar:\n{e}")

    def _limpiar_ingrediente(self):
        for e in [self.ing_nombre, self.ing_historico, self.ing_mercado, self.ing_unidad]:
            e.delete(0, tk.END)
        self.ing_nombre.focus()

    def _eliminar_ingrediente(self):
        sel = self.tabla_ing.selection()
        if not sel:
            messagebox.showwarning("Sin selección",
                                   "Selecciona un ingrediente de la tabla para eliminarlo.")
            return
        nombre = self.tabla_ing.item(sel[0])["values"][0]
        if messagebox.askyesno("Confirmar",
                               f"¿Eliminar '{nombre}'?\nEsto también eliminará sus recetas asociadas."):
            try:
                resultado = self.gi.eliminar(nombre)
                if "❌" in resultado:
                    messagebox.showerror("Error", resultado)
                else:
                    messagebox.showinfo("Eliminado", resultado)
                    self._refrescar_tabla_ingredientes()
                    self._actualizar_status_ing()
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo eliminar:\n{e}")

    def _refrescar_tabla_ingredientes(self):
        for row in self.tabla_ing.get_children():
            self.tabla_ing.delete(row)
        try:
            for ing in self.gi.listar():
                inf  = ing.calcular_inflacion()
                tag  = "alerta" if inf > UMBRAL_INFLACION else "ok"
                est  = "⚠ ALERTA" if inf > UMBRAL_INFLACION else "✅ OK"
                self.tabla_ing.insert("", "end", tags=(tag,), values=(
                    ing.nombre,
                    f"${ing.precio_historico:,.0f}",
                    f"${ing.precio_mercado:,.0f}",
                    ing.unidad,
                    f"{inf:.1f}%",
                    est,
                ))
            self._actualizar_status_ing()
        except Exception as e:
            messagebox.showerror("Error BD", str(e))

    def _actualizar_status_ing(self):
        try:
            total = self.gi.total_ingredientes()
            alertas = sum(1 for i in self.gi.listar() if i.calcular_inflacion() > UMBRAL_INFLACION)
            self.lbl_ing_status.config(
                text=f"Total: {total} ingredientes  |  ⚠ {alertas} en alerta")
        except Exception:
            pass

    # ══════════════════════════════════════════════════════════════════════════
    #  TAB: PLATOS
    # ══════════════════════════════════════════════════════════════════════════
    def _tab_platos(self, parent):
        parent.columnconfigure(0, weight=1)
        parent.columnconfigure(1, weight=2)
        parent.rowconfigure(0, weight=1)

        # ── Formulario ────────────────────────────────────────────────────────
        pf = tk.Frame(parent, bg=C["panel2"])
        pf.grid(row=0, column=0, sticky="nsew", padx=(0, 6))

        titulo_seccion(pf, "Registrar Plato", "🍽️")

        self.plato_nombre = campo(pf, "Nombre del plato *")

        fb = tk.Frame(pf, bg=C["panel2"])
        fb.pack(fill="x", padx=16, pady=(14, 6))
        boton(fb, "✔  Registrar", self._registrar_plato).pack(
            side="left", expand=True, fill="x", padx=(0,4))
        boton(fb, "↺  Limpiar", lambda: self.plato_nombre.delete(0, tk.END),
              color=C["entrada"]).pack(side="left", expand=True, fill="x")

        boton(pf, "🗑  Eliminar seleccionado",
              self._eliminar_plato, color=C["rojo"]).pack(
            fill="x", padx=16, pady=(10, 4))

        # Costos del plato seleccionado
        tk.Frame(pf, bg=C["borde"], height=1).pack(fill="x", padx=16, pady=8)
        tk.Label(pf, text="COSTO DEL PLATO SELECCIONADO",
                 bg=C["panel2"], fg=C["subtexto"], font=F["pequeño"]).pack(padx=16, anchor="w")
        self.lbl_costo_plato = tk.Label(pf, text="—", bg=C["panel2"],
                                        fg=C["acento2"], font=("Segoe UI", 14, "bold"))
        self.lbl_costo_plato.pack(padx=16, pady=(2, 4))
        self.lbl_venta_plato = tk.Label(pf, text="", bg=C["panel2"],
                                        fg=C["verde"], font=("Segoe UI", 10))
        self.lbl_venta_plato.pack(padx=16)
        self.tabla_platos = None  # se asigna abajo

        # ── Tabla ─────────────────────────────────────────────────────────────
        pt = tk.Frame(parent, bg=C["panel2"])
        pt.grid(row=0, column=1, sticky="nsew")
        titulo_seccion(pt, "Platos Registrados", "📋")

        estilo_treeview("Plato")
        cols = ("Nombre", "Costo (COP)", "Precio sugerido", "Ganancia")
        ft = tk.Frame(pt, bg=C["panel2"])
        ft.pack(fill="both", expand=True, padx=16, pady=(0, 10))
        sb = ttk.Scrollbar(ft, orient="vertical")
        self.tabla_platos = ttk.Treeview(ft, columns=cols, show="headings",
                                         style="Plato.Treeview", yscrollcommand=sb.set)
        sb.config(command=self.tabla_platos.yview)
        sb.pack(side="right", fill="y")
        self.tabla_platos.pack(fill="both", expand=True)
        anchos = {"Nombre": 180, "Costo (COP)": 120, "Precio sugerido": 130, "Ganancia": 110}
        for col in cols:
            self.tabla_platos.heading(col, text=col)
            self.tabla_platos.column(col, width=anchos[col], anchor="center")
        self.tabla_platos.bind("<<TreeviewSelect>>", self._on_plato_select)
        self._refrescar_tabla_platos()

    def _registrar_plato(self):
        nombre = self.plato_nombre.get().strip()
        try:
            if not nombre:
                raise ValueError("El nombre del plato no puede estar vacío.")
            if len(nombre) < 2:
                raise ValueError("El nombre debe tener al menos 2 caracteres.")
            resultado = self.gp.crear(nombre)
            if "❌" in resultado:
                messagebox.showerror("Error", resultado)
            else:
                messagebox.showinfo("✔ Registrado", resultado)
                self.plato_nombre.delete(0, tk.END)
                self._refrescar_tabla_platos()
        except ValueError as e:
            messagebox.showerror("⚠ Validación", str(e))
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _eliminar_plato(self):
        if not self.tabla_platos:
            return
        sel = self.tabla_platos.selection()
        if not sel:
            messagebox.showwarning("Sin selección", "Selecciona un plato para eliminar.")
            return
        nombre = self.tabla_platos.item(sel[0])["values"][0]
        if messagebox.askyesno("Confirmar", f"¿Eliminar el plato '{nombre}' y su receta?"):
            resultado = self.gp.eliminar(nombre)
            if "❌" in resultado:
                messagebox.showerror("Error", resultado)
            else:
                messagebox.showinfo("Eliminado", resultado)
                self._refrescar_tabla_platos()

    def _refrescar_tabla_platos(self):
        if not self.tabla_platos:
            return
        for row in self.tabla_platos.get_children():
            self.tabla_platos.delete(row)
        try:
            for plato in self.gp.listar():
                costo = self.grc.calcular_costo_plato(plato.nombre, self.gi)
                venta = self.grc.precio_sugerido(plato.nombre, self.gi, MARGEN_VENTA)
                ganancia = venta - costo
                self.tabla_platos.insert("", "end", values=(
                    plato.nombre,
                    f"${costo:,.0f}",
                    f"${venta:,.0f}",
                    f"${ganancia:,.0f}",
                ))
        except Exception as e:
            messagebox.showerror("Error BD", str(e))

    def _on_plato_select(self, event):
        sel = self.tabla_platos.selection()
        if not sel:
            return
        nombre = self.tabla_platos.item(sel[0])["values"][0]
        costo  = self.grc.calcular_costo_plato(nombre, self.gi)
        venta  = self.grc.precio_sugerido(nombre, self.gi, MARGEN_VENTA)
        self.lbl_costo_plato.config(text=f"Costo: ${costo:,.0f} COP")
        self.lbl_venta_plato.config(text=f"Precio sugerido: ${venta:,.0f}  |  Margen: {MARGEN_VENTA}%")

    # ══════════════════════════════════════════════════════════════════════════
    #  TAB: RECETAS
    # ══════════════════════════════════════════════════════════════════════════
    def _tab_recetas(self, parent):
        parent.columnconfigure(0, weight=1)
        parent.columnconfigure(1, weight=2)
        parent.rowconfigure(0, weight=1)

        pf = tk.Frame(parent, bg=C["panel2"])
        pf.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        titulo_seccion(pf, "Agregar a Receta", "📋")

        self.rec_plato      = campo(pf, "Nombre del plato *")
        self.rec_ingrediente = campo(pf, "Ingrediente *")
        self.rec_cantidad   = campo(pf, "Cantidad (kg, litros...) *")

        fb = tk.Frame(pf, bg=C["panel2"])
        fb.pack(fill="x", padx=16, pady=(14, 4))
        boton(fb, "✔  Agregar", self._agregar_receta).pack(
            side="left", expand=True, fill="x", padx=(0,4))
        boton(fb, "↺  Limpiar", self._limpiar_receta,
              color=C["entrada"]).pack(side="left", expand=True, fill="x")

        boton(pf, "🗑  Eliminar seleccionado",
              self._eliminar_receta, color=C["rojo"]).pack(
            fill="x", padx=16, pady=(10, 4))

        # Ingredientes disponibles
        tk.Frame(pf, bg=C["borde"], height=1).pack(fill="x", padx=16, pady=8)
        tk.Label(pf, text="INGREDIENTES DISPONIBLES:", bg=C["panel2"],
                 fg=C["subtexto"], font=F["pequeño"]).pack(padx=16, anchor="w")
        self.lista_ing_disponibles = tk.Listbox(
            pf, bg=C["entrada"], fg=C["texto"], font=F["pequeño"],
            selectbackground=C["acento"], height=7, relief="flat", bd=0)
        self.lista_ing_disponibles.pack(fill="x", padx=16, pady=(4, 10))
        self.lista_ing_disponibles.bind("<<ListboxSelect>>", self._on_ing_select)
        self._actualizar_lista_ingredientes()

        # Tabla
        pt = tk.Frame(parent, bg=C["panel2"])
        pt.grid(row=0, column=1, sticky="nsew")
        titulo_seccion(pt, "Recetas Registradas", "📋")

        estilo_treeview("Rec")
        cols = ("Plato", "Ingrediente", "Cantidad", "Subtotal COP")
        ft = tk.Frame(pt, bg=C["panel2"])
        ft.pack(fill="both", expand=True, padx=16, pady=(0, 10))
        sb = ttk.Scrollbar(ft, orient="vertical")
        self.tabla_rec = ttk.Treeview(ft, columns=cols, show="headings",
                                      style="Rec.Treeview", yscrollcommand=sb.set)
        sb.config(command=self.tabla_rec.yview)
        sb.pack(side="right", fill="y")
        self.tabla_rec.pack(fill="both", expand=True)
        anchos = {"Plato": 160, "Ingrediente": 160, "Cantidad": 80, "Subtotal COP": 110}
        for col in cols:
            self.tabla_rec.heading(col, text=col)
            self.tabla_rec.column(col, width=anchos[col], anchor="center")
        self._refrescar_tabla_recetas()

    def _agregar_receta(self):
        plato       = self.rec_plato.get().strip()
        ingrediente = self.rec_ingrediente.get().strip()
        cant_str    = self.rec_cantidad.get().strip()
        try:
            if not plato:
                raise ValueError("El nombre del plato no puede estar vacío.")
            if not self.gp.existe(plato):
                raise ValueError(f"El plato '{plato}' no existe. Regístralo primero.")
            if not ingrediente:
                raise ValueError("El ingrediente no puede estar vacío.")
            if not self.gi.existe(ingrediente):
                raise ValueError(f"El ingrediente '{ingrediente}' no existe.")
            try:
                cantidad = float(cant_str.replace(",", "."))
            except ValueError:
                raise ValueError("La cantidad debe ser un número decimal (Ej: 0.25).")
            if cantidad <= 0:
                raise ValueError("La cantidad debe ser mayor a cero.")

            resultado = self.grc.crear(plato, ingrediente, cantidad)
            if "❌" in resultado:
                messagebox.showerror("Error", resultado)
            else:
                messagebox.showinfo("✔ Agregado", resultado)
                self._limpiar_receta()
                self._refrescar_tabla_recetas()
        except ValueError as e:
            messagebox.showerror("⚠ Validación", str(e))
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _limpiar_receta(self):
        for e in [self.rec_plato, self.rec_ingrediente, self.rec_cantidad]:
            e.delete(0, tk.END)
        self.rec_plato.focus()

    def _eliminar_receta(self):
        sel = self.tabla_rec.selection()
        if not sel:
            messagebox.showwarning("Sin selección", "Selecciona una receta para eliminar.")
            return
        vals  = self.tabla_rec.item(sel[0])["values"]
        plato = vals[0]; ingrediente = vals[1]
        if messagebox.askyesno("Confirmar", f"¿Eliminar '{ingrediente}' de la receta de '{plato}'?"):
            resultado = self.grc.eliminar(plato, ingrediente)
            if "❌" in resultado:
                messagebox.showerror("Error", resultado)
            else:
                messagebox.showinfo("Eliminado", resultado)
                self._refrescar_tabla_recetas()

    def _refrescar_tabla_recetas(self):
        for row in self.tabla_rec.get_children():
            self.tabla_rec.delete(row)
        try:
            for rec in self.grc.listar():
                ing = self.gi.leer(rec.ingrediente)
                subtotal = (ing.precio_mercado * rec.cantidad) if ing else 0
                self.tabla_rec.insert("", "end", values=(
                    rec.plato, rec.ingrediente, rec.cantidad, f"${subtotal:,.0f}"))
        except Exception as e:
            messagebox.showerror("Error BD", str(e))

    def _actualizar_lista_ingredientes(self):
        self.lista_ing_disponibles.delete(0, tk.END)
        for ing in self.gi.listar():
            self.lista_ing_disponibles.insert(tk.END, f"{ing.nombre}  ({ing.unidad})")

    def _on_ing_select(self, event):
        sel = self.lista_ing_disponibles.curselection()
        if sel:
            nombre = self.lista_ing_disponibles.get(sel[0]).split("  (")[0]
            self.rec_ingrediente.delete(0, tk.END)
            self.rec_ingrediente.insert(0, nombre)

    # ══════════════════════════════════════════════════════════════════════════
    #  TAB: ALERTAS
    # ══════════════════════════════════════════════════════════════════════════
    def _tab_alertas(self, parent):
        titulo_seccion(parent, f"Alertas de Inflación  (umbral > {UMBRAL_INFLACION}%)", "🚨")

        # Stats
        stats = tk.Frame(parent, bg=C["fondo"])
        stats.pack(fill="x", padx=6, pady=(0, 10))
        self.lbl_total_alertas = tk.Label(stats, text="", bg=C["panel2"],
                                          fg=C["rojo"], font=("Segoe UI", 28, "bold"),
                                          width=6, pady=12)
        self.lbl_total_alertas.pack(side="left", padx=(0, 8))
        self.lbl_desc_alertas = tk.Label(stats, text="", bg=C["panel2"],
                                         fg=C["texto"], font=("Segoe UI", 11),
                                         justify="left")
        self.lbl_desc_alertas.pack(side="left", padx=10)

        estilo_treeview("Alert")
        cols = ("Ingrediente", "Precio Histórico", "Precio Mercado", "Inflación %", "Umbral")
        ft = tk.Frame(parent, bg=C["fondo"])
        ft.pack(fill="both", expand=True, padx=6, pady=(0, 8))
        sb = ttk.Scrollbar(ft, orient="vertical")
        self.tabla_alertas = ttk.Treeview(ft, columns=cols, show="headings",
                                          style="Alert.Treeview", yscrollcommand=sb.set)
        sb.config(command=self.tabla_alertas.yview)
        sb.pack(side="right", fill="y")
        self.tabla_alertas.pack(fill="both", expand=True)
        for col in cols:
            self.tabla_alertas.heading(col, text=col)
            self.tabla_alertas.column(col, width=160, anchor="center")
        self.tabla_alertas.tag_configure("critica", foreground="#FF6B4A")

        boton(parent, "🔄  Analizar ahora", self._refrescar_alertas,
              color=C["acento"]).pack(padx=6, pady=4, anchor="e")

        self._refrescar_alertas()

    def _refrescar_alertas(self):
        for row in self.tabla_alertas.get_children():
            self.tabla_alertas.delete(row)
        try:
            alertas = self.ga.analizar(self.gi)
            for alerta in alertas:
                ing = self.gi.leer(alerta.ingrediente)
                if ing:
                    self.tabla_alertas.insert("", "end", tags=("critica",), values=(
                        alerta.ingrediente,
                        f"${ing.precio_historico:,.0f}",
                        f"${ing.precio_mercado:,.0f}",
                        f"{alerta.inflacion:.1f}%",
                        f"> {alerta.umbral}%",
                    ))
            n = len(alertas)
            self.lbl_total_alertas.config(text=str(n) if n else "0",
                                          fg=C["rojo"] if n else C["verde"])
            if n == 0:
                self.lbl_desc_alertas.config(
                    text="✅ Sin alertas activas\nTodos los ingredientes dentro del umbral.",
                    fg=C["verde"])
            else:
                self.lbl_desc_alertas.config(
                    text=f"{'ingrediente' if n==1 else 'ingredientes'} superan\nel umbral de inflación del {UMBRAL_INFLACION}%.\nRevisa los precios urgentemente.",
                    fg=C["rojo"])
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ══════════════════════════════════════════════════════════════════════════
    #  TAB: REPORTES
    # ══════════════════════════════════════════════════════════════════════════
    def _tab_reportes(self, parent):
        titulo_seccion(parent, "Reporte Financiero", "📊")

        # Cards de resumen
        cards = tk.Frame(parent, bg=C["fondo"])
        cards.pack(fill="x", padx=6, pady=(0, 10))
        self.card_vals = {}
        card_defs = [
            ("ingredientes", "🥬", "Ingredientes"),
            ("platos",       "🍽️", "Platos"),
            ("recetas",      "📋", "Recetas"),
            ("alerta_count", "⚠", "En alerta"),
        ]
        for i, (clave, icono, label) in enumerate(card_defs):
            f = tk.Frame(cards, bg=C["panel2"], padx=12, pady=10)
            f.grid(row=0, column=i, padx=4, sticky="ew")
            cards.columnconfigure(i, weight=1)
            tk.Label(f, text=icono, bg=C["panel2"], fg=C["acento2"],
                     font=("Segoe UI", 18)).pack()
            lv = tk.Label(f, text="—", bg=C["panel2"],
                          fg=C["texto"], font=("Segoe UI", 20, "bold"))
            lv.pack()
            tk.Label(f, text=label, bg=C["panel2"],
                     fg=C["subtexto"], font=F["pequeño"]).pack()
            self.card_vals[clave] = lv

        # Tabla financiera por plato
        estilo_treeview("Rep")
        cols = ("Plato", "Costo ingredientes", "Precio sugerido", "Ganancia", "Margen %")
        ft = tk.Frame(parent, bg=C["fondo"])
        ft.pack(fill="both", expand=True, padx=6, pady=(0, 8))
        sb = ttk.Scrollbar(ft, orient="vertical")
        self.tabla_rep = ttk.Treeview(ft, columns=cols, show="headings",
                                      style="Rep.Treeview", yscrollcommand=sb.set)
        sb.config(command=self.tabla_rep.yview)
        sb.pack(side="right", fill="y")
        self.tabla_rep.pack(fill="both", expand=True)
        anchos = {"Plato": 170, "Costo ingredientes": 140,
                  "Precio sugerido": 140, "Ganancia": 120, "Margen %": 90}
        for col in cols:
            self.tabla_rep.heading(col, text=col)
            self.tabla_rep.column(col, width=anchos[col], anchor="center")

        # Totales
        self.lbl_total_costo  = tk.Label(parent, text="", bg=C["fondo"],
                                         fg=C["subtexto"], font=("Segoe UI", 10))
        self.lbl_total_costo.pack(anchor="e", padx=10)
        self.lbl_total_venta  = tk.Label(parent, text="", bg=C["fondo"],
                                         fg=C["acento2"], font=("Segoe UI", 10, "bold"))
        self.lbl_total_venta.pack(anchor="e", padx=10)

        boton(parent, "🔄  Actualizar reporte", self._refrescar_reportes,
              color=C["acento"]).pack(padx=6, pady=4, anchor="e")
        self._refrescar_reportes()

    def _refrescar_reportes(self):
        for row in self.tabla_rep.get_children():
            self.tabla_rep.delete(row)
        try:
            total_c = 0; total_v = 0
            for plato in self.gp.listar():
                costo   = self.grc.calcular_costo_plato(plato.nombre, self.gi)
                venta   = self.grc.precio_sugerido(plato.nombre, self.gi, MARGEN_VENTA)
                ganancia = venta - costo
                self.tabla_rep.insert("", "end", values=(
                    plato.nombre,
                    f"${costo:,.0f}",
                    f"${venta:,.0f}",
                    f"${ganancia:,.0f}",
                    f"{MARGEN_VENTA}%",
                ))
                total_c += costo; total_v += venta

            # Cards
            n_alerta = sum(1 for i in self.gi.listar()
                           if i.calcular_inflacion() > UMBRAL_INFLACION)
            self.card_vals["ingredientes"].config(text=str(self.gi.total_ingredientes()))
            self.card_vals["platos"].config(text=str(self.gp.total_platos()))
            self.card_vals["recetas"].config(text=str(self.grc.total_recetas()))
            self.card_vals["alerta_count"].config(
                text=str(n_alerta),
                fg=C["rojo"] if n_alerta else C["verde"])

            self.lbl_total_costo.config(text=f"Costos totales acumulados: ${total_c:,.0f} COP")
            self.lbl_total_venta.config(
                text=f"Ventas proyectadas: ${total_v:,.0f}  |  Ganancia: ${total_v-total_c:,.0f} COP")
        except Exception as e:
            messagebox.showerror("Error", str(e))


# ══════════════════════════════════════════════════════════════════════════════
#  PUNTO DE ENTRADA
# ══════════════════════════════════════════════════════════════════════════════
def iniciar():
    root = tk.Tk()
    ChefCostosApp(root)
    root.mainloop()
