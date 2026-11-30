"""
Genera tablas en formato Markdown listas para pegar en las secciones 5.1, 5.2 y 5.3
del Informe de Seguridad y Calidad (ISY1102 - Evaluación Parcial Nº 5 y Nº 6),
incluyendo comparativa de eficiencia (tiempo manual vs. automatizado).
"""
import json
from pathlib import Path

RESULTADOS_JSON = Path(__file__).parent / "reportes" / "resultados_ejecucion.json"
SALIDA_MD = Path(__file__).parent / "reportes" / "resumen_para_informe.md"

# Tiempo estimado de ejecución manual por caso (en segundos) para comparativa IE5 / IE6
TIEMPO_MANUAL_ESTIMADO_POR_CASO_SEG = 180  # 3 minutos por caso (setup + ejecución + evidencia)


def main():
    if not RESULTADOS_JSON.exists():
        print("Aún no existe resultados_ejecucion.json. Ejecuta primero: pytest")
        return

    data = json.loads(RESULTADOS_JSON.read_text(encoding="utf-8"))
    tot = data["totales"]
    casos = data["casos"]

    tiempo_manual_total = tot["ejecutados"] * TIEMPO_MANUAL_ESTIMADO_POR_CASO_SEG
    ahorro_pct = (
        round((1 - (tot["tiempo_total_seg"] / tiempo_manual_total)) * 100, 1)
        if tiempo_manual_total > 0
        else 0.0
    )

    lineas = [
        "# Resumen de Ejecución Selenium (Para Secciones 5.1, 5.2 y 5.3 del Informe)",
        "",
        f"- **Fecha de ejecución:** {data['fecha_ejecucion']}",
        f"- **Entorno probado:** Frontend `{data['base_url']}` | Backend `{data['api_url']}`",
        "",
        "## 5.1 Resumen de ejecución y eficiencia (IE5 / IE6)",
        "",
        "| Métrica | Valor |",
        "|---|---|",
        f"| Casos de prueba diseñados | {tot['disenados']} |",
        f"| Casos ejecutados | {tot['ejecutados']} |",
        f"| Casos que pasaron (PASÓ) | {tot['pasaron']} |",
        f"| Casos que fallaron / detectaron defecto (FALLÓ) | {tot['fallaron']} |",
        f"| Bloqueados / Sin ejecutar | {tot['bloqueados']} |",
        f"| Tiempo total automatizado (Selenium) | {tot['tiempo_total_seg']} s ({tot['tiempo_total_seg']/60:.2f} min) |",
        f"| Tiempo estimado ejecución manual (3 min/caso) | {tiempo_manual_total} s ({tiempo_manual_total/60:.1f} min) |",
        f"| **Reducción de tiempo con automatización** | **{ahorro_pct}%** |",
        "",
        "## 5.2 Detalle de ejecución de casos",
        "",
        "| CASO | TIPO DE PRUEBA | DESCRIPCIÓN | RESULTADO | DURACIÓN | EVIDENCIA | FECHA |",
        "|---|---|---|---|---|---|---|",
    ]

    for c in casos:
        lineas.append(
            f"| {c['id']} | {c['tipo']} | {c['nombre']} | **{c['resultado']}** | "
            f"{c['duracion_seg']} s | `{c['evidencia']}` | {c['fecha']} |"
        )

    lineas += [
        "",
        "## 5.3 Criticidad de incidentes identificados",
        "",
        "| CASO | TIPO | DESCRIPCIÓN DEL INCIDENTE | IMPACTO |",
        "|---|---|---|---|",
    ]

    for c in casos:
        if c["resultado"] == "FALLÓ":
            lineas.append(
                f"| {c['id']} | {c['tipo']} | {c['incidente']} | **{c['criticidad_si_falla']}** |"
            )

    texto = "\n".join(lineas) + "\n"
    SALIDA_MD.write_text(texto, encoding="utf-8")
    print(texto)
    print(f"\nArchivo guardado en: {SALIDA_MD}")


if __name__ == "__main__":
    main()
