"""
Genera tablas en formato Markdown listas para pegar en las secciones 5 y 6
del Informe de Evaluación Final Transversal (ISY1102 - Caso A: Atlas v2.0),
guardando el resultado directamente en `CodigoFuenteETA/capturas/resumen_para_informe.md`.
"""
import json
from pathlib import Path

CAPTURAS_DIR = Path(__file__).parent.parent / "capturas"
RESULTADOS_JSON = CAPTURAS_DIR / "resultados_ejecucion.json"
SALIDA_MD = CAPTURAS_DIR / "resumen_para_informe.md"

TIEMPO_MANUAL_ESTIMADO_POR_CASO_SEG = 180  # 3 minutos por caso (setup + ejecución + evidencia)


def main():
    if not RESULTADOS_JSON.exists():
        print("Aún no existe resultados_ejecucion.json en /capturas.")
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
        "# Resumen de Ejecución Automatizada (Selenium + Requests + SCA + Librería OWASP ZAP) — EFT Atlas v2.0",
        "",
        f"- **Fecha de ejecución:** {data['fecha_ejecucion']}",
        f"- **Entorno probado:** Frontend `{data['base_url']}` | Backend `{data['api_url']}` | ZAP Daemon `{data.get('zap_proxy_url', 'N/A')}`",
        "",
        "## 5.1 Resumen de ejecución y eficiencia (Iteración EFT)",
        "",
        "| Métrica | Eva 3 (`deprecado`) | EFT (`CodigoFuenteETA` v2.0) |",
        "|---|---|---|",
        f"| Casos de prueba diseñados | 14 | {tot['disenados']} |",
        f"| Casos ejecutados | 14 | {tot['ejecutados']} |",
        f"| Casos que pasaron (PASÓ) | 4 (28.6%) | {tot['pasaron']} ({tot['pasaron']/tot['ejecutados']*100:.1f}%) |",
        f"| Casos que fallaron / detectaron defecto (FALLÓ) | 10 (71.4%) | {tot['fallaron']} ({tot['fallaron']/tot['ejecutados']*100:.1f}%) |",
        f"| Bloqueados / Sin ejecutar | 0 | {tot['bloqueados']} |",
        f"| Tiempo total automatizado | 113.26 s (1.89 min) | {tot['tiempo_total_seg']} s ({tot['tiempo_total_seg']/60:.2f} min) |",
        f"| Tiempo estimado ejecución manual (3 min/caso) | 2520 s (42.0 min) | {tiempo_manual_total} s ({tiempo_manual_total/60:.1f} min) |",
        f"| **Reducción de tiempo con automatización** | **95.5%** | **{ahorro_pct}%** |",
        "",
        "## 5.2 Detalle de ejecución caso a caso",
        "",
        "| CASO | SUITE | TIPO DE PRUEBA | DESCRIPCIÓN | RESULTADO | DURACIÓN | EVIDENCIA | FECHA |",
        "|---|---|---|---|---|---|---|---|",
    ]

    for c in casos:
        lineas.append(
            f"| {c['id']} | {c.get('suite', 'Regresión')} | {c['tipo']} | {c['nombre']} | "
            f"**{c['resultado']}** | {c['duracion_seg']} s | `{c['evidencia']}` | {c['fecha']} |"
        )

    lineas += [
        "",
        "## 5.3 Incidentes y vulnerabilidades detectadas en la iteración EFT",
        "",
        "| CASO | SUITE | TIPO | DESCRIPCIÓN DEL HALLAZGO | CRITICIDAD |",
        "|---|---|---|---|---|",
    ]

    for c in casos:
        if c["resultado"] == "FALLÓ":
            lineas.append(
                f"| {c['id']} | {c.get('suite', 'Regresión')} | {c['tipo']} | {c['incidente']} | **{c['criticidad_si_falla']}** |"
            )

    texto = "\n".join(lineas) + "\n"
    SALIDA_MD.write_text(texto, encoding="utf-8")
    print(texto)
    print(f"\nArchivo guardado en: {SALIDA_MD}")


if __name__ == "__main__":
    main()
