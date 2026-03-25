"""
Sistema de Generación de Reportes Empresariales
Patrones de Diseño: Observer + Strategy
Autor: Proyecto de Aplicación - Asturias Corporación Universitaria
"""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Dict


# =============================================================================
# PATRÓN STRATEGY
# Propósito: Define una familia de algoritmos (formatos de exportación),
# los encapsula y los hace intercambiables sin modificar el código cliente.
# =============================================================================

class EstrategiaExportacion(ABC):
    """Interfaz base para todas las estrategias de exportación."""

    @abstractmethod
    def exportar(self, datos: Dict) -> str:
        pass

    @abstractmethod
    def nombre_formato(self) -> str:
        pass


class EstrategiaCSV(EstrategiaExportacion):
    """Exporta el reporte en formato CSV."""

    def exportar(self, datos: Dict) -> str:
        lineas = ["Métrica,Valor,Fecha"]
        for metrica, valor in datos["metricas"].items():
            lineas.append(f"{metrica},{valor},{datos['fecha']}")
        resultado = "\n".join(lineas)
        print(f"  [CSV] Reporte exportado:\n{resultado}\n")
        return resultado

    def nombre_formato(self) -> str:
        return "CSV"


class EstrategiaJSON(EstrategiaExportacion):
    """Exporta el reporte en formato JSON."""

    def exportar(self, datos: Dict) -> str:
        import json
        resultado = json.dumps(datos, ensure_ascii=False, indent=2)
        print(f"  [JSON] Reporte exportado:\n{resultado}\n")
        return resultado

    def nombre_formato(self) -> str:
        return "JSON"


class EstrategiaHTML(EstrategiaExportacion):
    """Exporta el reporte en formato HTML."""

    def exportar(self, datos: Dict) -> str:
        filas = ""
        for metrica, valor in datos["metricas"].items():
            filas += f"<tr><td>{metrica}</td><td>{valor}</td></tr>\n"
        resultado = f"""<!DOCTYPE html>
<html>
<head><title>Reporte - {datos['titulo']}</title></head>
<body>
  <h1>{datos['titulo']}</h1>
  <p>Fecha: {datos['fecha']}</p>
  <table border="1">
    <tr><th>Métrica</th><th>Valor</th></tr>
    {filas}
  </table>
</body>
</html>"""
        print(f"  [HTML] Reporte exportado (primeras líneas):\n{resultado[:200]}...\n")
        return resultado

    def nombre_formato(self) -> str:
        return "HTML"


# =============================================================================
# PATRÓN OBSERVER
# Propósito: Define una dependencia uno-a-muchos entre objetos, de modo que
# cuando el sujeto (GeneradorReportes) cambia de estado, todos sus
# observadores son notificados automáticamente.
# =============================================================================

class ObservadorReporte(ABC):
    """Interfaz base para todos los observadores del sistema de reportes."""

    @abstractmethod
    def actualizar(self, evento: str, datos: Dict) -> None:
        pass


class ObservadorAuditoria(ObservadorReporte):
    """Registra en un log cada reporte generado (trazabilidad)."""

    def __init__(self):
        self.historial: List[str] = []

    def actualizar(self, evento: str, datos: Dict) -> None:
        entrada = f"[AUDITORÍA] {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Evento: {evento} | Reporte: {datos.get('titulo', 'N/A')} | Formato: {datos.get('formato', 'N/A')}"
        self.historial.append(entrada)
        print(entrada)

    def mostrar_historial(self):
        print("\n=== HISTORIAL DE AUDITORÍA ===")
        for entrada in self.historial:
            print(f"  {entrada}")


class ObservadorNotificaciones(ObservadorReporte):
    """Envía notificaciones cuando se genera un reporte crítico."""

    def actualizar(self, evento: str, datos: Dict) -> None:
        if evento == "REPORTE_CRITICO":
            print(f"  [NOTIFICACIÓN] ⚠️  ALERTA: Reporte crítico generado -> '{datos.get('titulo')}'. Notificando al equipo gerencial...")
        elif evento == "REPORTE_GENERADO":
            print(f"  [NOTIFICACIÓN] ✅ Reporte '{datos.get('titulo')}' disponible en formato {datos.get('formato')}.")


class ObservadorEstadisticas(ObservadorReporte):
    """Lleva contadores estadísticos del sistema."""

    def __init__(self):
        self.total_reportes = 0
        self.por_formato: Dict[str, int] = {}

    def actualizar(self, evento: str, datos: Dict) -> None:
        if evento in ("REPORTE_GENERADO", "REPORTE_CRITICO"):
            self.total_reportes += 1
            fmt = datos.get("formato", "DESCONOCIDO")
            self.por_formato[fmt] = self.por_formato.get(fmt, 0) + 1

    def mostrar_estadisticas(self):
        print("\n=== ESTADÍSTICAS DEL SISTEMA ===")
        print(f"  Total reportes generados: {self.total_reportes}")
        for fmt, cantidad in self.por_formato.items():
            print(f"  Formato {fmt}: {cantidad} reporte(s)")


# =============================================================================
# SUJETO OBSERVABLE (usa Strategy internamente)
# =============================================================================

class GeneradorReportes:
    """
    Clase principal que actúa como:
    - Sujeto Observable (Observer): notifica a todos los observadores suscritos.
    - Contexto de Estrategia (Strategy): delega la exportación a la estrategia configurada.
    """

    def __init__(self):
        self._observadores: List[ObservadorReporte] = []
        self._estrategia: EstrategiaExportacion = EstrategiaCSV()  # Default

    # --- Métodos del patrón Observer ---

    def suscribir(self, observador: ObservadorReporte) -> None:
        self._observadores.append(observador)
        print(f"  [Observer] Observador '{type(observador).__name__}' suscrito.")

    def desuscribir(self, observador: ObservadorReporte) -> None:
        self._observadores.remove(observador)
        print(f"  [Observer] Observador '{type(observador).__name__}' removido.")

    def notificar(self, evento: str, datos: Dict) -> None:
        for obs in self._observadores:
            obs.actualizar(evento, datos)

    # --- Métodos del patrón Strategy ---

    def set_estrategia(self, estrategia: EstrategiaExportacion) -> None:
        self._estrategia = estrategia
        print(f"  [Strategy] Estrategia cambiada a: {estrategia.nombre_formato()}")

    # --- Lógica de negocio ---

    def generar_reporte(self, titulo: str, metricas: Dict, critico: bool = False) -> str:
        datos = {
            "titulo": titulo,
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "metricas": metricas,
            "formato": self._estrategia.nombre_formato()
        }

        print(f"\n>>> Generando reporte: '{titulo}' | Formato: {self._estrategia.nombre_formato()}")
        resultado = self._estrategia.exportar(datos)

        evento = "REPORTE_CRITICO" if critico else "REPORTE_GENERADO"
        self.notificar(evento, datos)

        return resultado


# =============================================================================
# DEMO DE EJECUCIÓN
# =============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("  SISTEMA DE REPORTES - DEMO DE PATRONES DE DISEÑO")
    print("=" * 60)

    # 1. Crear el generador (sujeto observable + contexto de estrategia)
    generador = GeneradorReportes()

    # 2. Crear y suscribir observadores
    print("\n[PASO 1] Suscribiendo observadores...")
    auditoria = ObservadorAuditoria()
    notificaciones = ObservadorNotificaciones()
    estadisticas = ObservadorEstadisticas()

    generador.suscribir(auditoria)
    generador.suscribir(notificaciones)
    generador.suscribir(estadisticas)

    # 3. Generar reporte en formato CSV (estrategia por defecto)
    print("\n[PASO 2] Generando reporte de ventas en CSV...")
    generador.generar_reporte(
        titulo="Reporte de Ventas Q1",
        metricas={"Ventas Totales": 15000, "Unidades Vendidas": 320, "Margen Bruto": "22%"}
    )

    # 4. Cambiar estrategia a JSON y generar otro reporte
    print("\n[PASO 3] Cambiando estrategia a JSON...")
    generador.set_estrategia(EstrategiaJSON())
    generador.generar_reporte(
        titulo="Reporte de Inventario",
        metricas={"Stock Disponible": 850, "Productos Críticos": 12, "Valor Inventario": 98000}
    )

    # 5. Cambiar estrategia a HTML y generar reporte CRÍTICO
    print("\n[PASO 4] Cambiando estrategia a HTML - Reporte Crítico...")
    generador.set_estrategia(EstrategiaHTML())
    generador.generar_reporte(
        titulo="Alerta Financiera - Déficit Detectado",
        metricas={"Déficit": -45000, "Área Afectada": "Logística", "Prioridad": "ALTA"},
        critico=True
    )

    # 6. Mostrar resúmenes de observadores
    auditoria.mostrar_historial()
    estadisticas.mostrar_estadisticas()

    print("\n" + "=" * 60)
    print("  FIN DE LA DEMO")
    print("=" * 60)
