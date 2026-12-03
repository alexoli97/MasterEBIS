"""Servidor MCP de ejemplo: KPIs de una empresa ficticia (Bicis Nube)."""
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("KPIs Bicis Nube")

KPIS = {
    "ventas": {"ingresos_eur": 142000, "clientes_nuevos": 38, "ticket_medio_eur": 3740},
    "marketing": {"leads": 520, "conversion_pct": 7.3, "coste_lead_eur": 42},
    "operaciones": {"viajes": 18400, "averias": 61, "satisfaccion": 4.6},
}


@mcp.tool()
def consultar_kpi(departamento: str, mes: str) -> dict:
    """Devuelve los KPIs de un departamento en un mes.

    Args:
        departamento: ventas, marketing u operaciones.
        mes: mes en formato AAAA-MM, por ejemplo 2026-10.
    """
    dept = departamento.lower()
    if dept not in KPIS:
        return {"error": f"Departamento '{departamento}' no existe. Opciones: {', '.join(KPIS)}."}
    return {"departamento": dept, "mes": mes, **KPIS[dept]}


@mcp.tool()
def convertir_divisa(importe: float, origen: str, destino: str) -> dict:
    """Convierte un importe entre EUR, USD, GBP y JPY con tasas de referencia."""
    tasas = {"EUR": 1.0, "USD": 1.08, "GBP": 0.86, "JPY": 160.0}
    o, d = origen.upper(), destino.upper()
    if o not in tasas or d not in tasas:
        return {"error": f"Divisa no soportada. Opciones: {list(tasas)}"}
    return {"resultado": round(importe / tasas[o] * tasas[d], 2), "divisa": d}


@mcp.tool()
def calcular_roi(inversion_eur: float, beneficio_eur: float) -> dict:
    """Calcula el ROI (%) de una inversión a partir de lo invertido y lo recuperado."""
    if inversion_eur <= 0:
        return {"error": "La inversión debe ser mayor que 0."}
    return {"roi_pct": round((beneficio_eur - inversion_eur) / inversion_eur * 100, 2)}


@mcp.resource("kpis://departamentos")
def departamentos() -> str:
    """Lista de departamentos disponibles."""
    return ", ".join(KPIS)


@mcp.prompt()
def informe_mensual(departamento: str) -> str:
    """Plantilla para pedir un informe mensual de un departamento."""
    return (f"Consulta los KPIs de {departamento} del último mes y escribe un informe de 5 líneas "
            "para dirección: qué va bien, qué va mal y una recomendación.")


if __name__ == "__main__":
    import sys
    if "--stdio" in sys.argv:
        # Lo lanza el propio cliente (Claude Desktop, Cursor…) y hablan por entrada/salida estándar
        mcp.run(transport="stdio")
    else:
        # python mcp_server_demo.py  -> servidor HTTP en http://localhost:8000/mcp (Inspector, agy, URL)
        # Sin estado y con respuestas JSON (como pide la especificación de 2026): así funciona con más clientes
        mcp.run(transport="streamable-http", port=8000, stateless_http=True, json_response=True)
