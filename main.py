"""
main.py — Orquestador principal de Chef-Costos.

Ejecutar desde la raíz del proyecto:
    python main.py
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from Frontend.interfaz import iniciar


def main():
    print("=" * 55)
    print("  🍴 Chef-Costos — Gestión de Costos para Restaurantes")
    print("  Alejandra León | Samuel Simancas | Daniel Camacho")
    print("=" * 55)
    print("Iniciando interfaz gráfica...")
    iniciar()
    print("Aplicación cerrada. ¡Hasta pronto!")


if __name__ == "__main__":
    main()
