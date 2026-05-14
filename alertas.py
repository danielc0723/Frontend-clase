
from datetime import datetime

class Alerta:
    def __init__(self, ingrediente, inflacion, umbral):
        self.ingrediente = ingrediente
        self.inflacion = inflacion
        self.umbral = umbral
        self.fecha = datetime.now().strftime("%d/%m/%Y %H:%M")
    def __str__(self):
        return (f"⚠️ [{self.fecha}] {self.ingrediente:<25} Inflación: {self.inflacion:.1f}%")

class GestorAlertas:
    def __init__(self, umbral=20):
        self.umbral = umbral
        self.historial = []
    def analizar(self, gestor_ingredientes):
        alertas = []
        for ingrediente in gestor_ingredientes.listar():
            inflacion = ingrediente.calcular_inflacion()
            if inflacion > self.umbral:
                alerta = Alerta(ingrediente.nombre, inflacion, self.umbral)
                alertas.append(alerta)
                if not any(a.ingrediente == alerta.ingrediente for a in self.historial):
                    self.historial.append(alerta)
        return alertas
    def total_alertas(self):
        return len(self.historial)
    def limpiar_historial(self):
        self.historial.clear()
        return "✅ Historial de alertas eliminado"
    def hay_alertas(self):
        return len(self.historial) > 0
