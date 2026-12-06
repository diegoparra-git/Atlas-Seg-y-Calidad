"""
Genera capturas PNG de alta resolución de los reportes HTML (EVI-1 Pytest, EVI-9 ZAP Frontend,
EVI-10 ZAP API) y extrae el detalle estructurado de SCA (npm audit) y DAST (OWASP ZAP) hacia
`CodigoFuenteETA/capturas/` para completar directamente el Informe EFT.
"""
import html
import json
import time
from pathlib import Path

from selenium.webdriver.common.by import By

from conftest import CAPTURAS_DIR, crear_driver_navegador


def capturar_reportes_html():
    drv = crear_driver_navegador("chrome")
    tmp_html = CAPTURAS_DIR / "_tmp_render.html"
    try:
        drv.set_window_size(1440, 1200)

        # EVI-1: Tabla completa de reporte_selenium.html
        rep_sel = CAPTURAS_DIR / "reporte_selenium.html"
        if rep_sel.exists():
            drv.get(rep_sel.as_uri())
            time.sleep(1.0)
            altura = drv.execute_script("return Math.max(document.body.scrollHeight, 1300);")
            drv.set_window_size(1440, min(int(altura) + 120, 2600))
            time.sleep(0.5)
            drv.save_screenshot(str(CAPTURAS_DIR / "EVI-1_reporte_selenium_completo.png"))

        # EVI-2: Consola short test summary info (estilo oscuro igual a EVI-2 del borrador pág. 13)
        res_path = CAPTURAS_DIR / "resultados_ejecucion.json"
        if res_path.exists():
            res = json.loads(res_path.read_text(encoding="utf-8"))
            filas = [
                f'<div><span style="color:#f87171;font-weight:bold;">FAILED</span> '
                f'<span style="color:#93c5fd;">{html.escape(c["id"])}</span> ({html.escape(c["suite"])}) - '
                f'AssertionError: {html.escape(c["incidente"])}</div>'
                for c in res["casos"]
                if c["resultado"] == "FALLÓ"
            ]
            pie = (
                f"=================== {res['totales']['fallaron']} failed, "
                f"{res['totales']['pasaron']} passed in {res['totales']['tiempo_total_seg']}s ==================="
            )
            doc_evi2 = (
                '<!doctype html><html><body style="margin:0;background:#0c0c0c;color:#e5e5e5;'
                'font-family:Consolas,monospace;font-size:13px;padding:22px;line-height:1.6;">'
                '<div style="color:#38bdf8;font-weight:bold;margin-bottom:8px;">'
                "=========================== short test summary info (Iteración EFT v2.0) ==========================="
                "</div>"
                + "".join(filas)
                + f'<div style="color:#facc15;font-weight:bold;margin-top:10px;">{html.escape(pie)}</div>'
                "</body></html>"
            )
            tmp_html.write_text(doc_evi2, encoding="utf-8")
            drv.set_window_size(1520, 620)
            drv.get(tmp_html.as_uri())
            time.sleep(0.3)
            h_evi2 = drv.execute_script("return document.body.scrollHeight + 30;")
            drv.set_window_size(1520, max(int(h_evi2), 450))
            time.sleep(0.3)
            drv.save_screenshot(str(CAPTURAS_DIR / "EVI-2_consola_short_test_summary.png"))

        # EVI-9: Resumen de alertas de zap_frontend.html (formato idéntico al borrador pág. 17)
        rep_zap_fe = CAPTURAS_DIR / "zap_frontend.html"
        if rep_zap_fe.exists():
            drv.set_window_size(1440, 1500)
            drv.get(rep_zap_fe.as_uri())
            time.sleep(0.8)
            drv.save_screenshot(str(CAPTURAS_DIR / "EVI-9_zap_frontend_resumen.png"))

        # EVI-10: Resumen de alertas de zap_api.html (formato idéntico al borrador pág. 17)
        rep_zap_api = CAPTURAS_DIR / "zap_api.html"
        if rep_zap_api.exists():
            drv.set_window_size(1440, 1400)
            drv.get(rep_zap_api.as_uri())
            time.sleep(0.8)
            drv.save_screenshot(str(CAPTURAS_DIR / "EVI-10_zap_api_resumen.png"))

        # EVI-11: Resumen visual de SCA-01 (npm audit Backend y Frontend)
        sca_path = CAPTURAS_DIR / "detalle_sca_y_zap.json"
        if sca_path.exists():
            sca = json.loads(sca_path.read_text(encoding="utf-8"))
            lineas_sca = ["==================== SCA-01: AUDITORÍA NPM AUDIT (ATLAS v2.0 - BACKEND & FRONTEND) ===================="]
            for mod in ("backend", "frontend"):
                m = sca["sca"].get(mod, {})
                s = m.get("summary", {})
                lineas_sca.append(
                    f"\n[{mod.upper()}] Total vulnerabilidades: {s.get('total', 0)} "
                    f"(Critical: {s.get('critical', 0)} | High: {s.get('high', 0)} | "
                    f"Moderate: {s.get('moderate', 0)} | Low: {s.get('low', 0)})"
                )
                for p in m.get("packages", []):
                    advs = (
                        ", ".join(f"{a['title']} (CVSS {a['cvss']})" for a in p["advisories"][:2])
                        if p["advisories"]
                        else "Vulnerabilidad transitiva directa"
                    )
                    lineas_sca.append(f"  * {p['package']} ({p['range']}) -> [{p['severity'].upper()}] {advs}")
            doc_sca = (
                '<!doctype html><html><body style="margin:0;background:#0f172a;color:#e2e8f0;'
                'font-family:Consolas,monospace;font-size:12.5px;padding:22px;line-height:1.5;">'
                f'<pre style="margin:0;white-space:pre-wrap;">{html.escape(chr(10).join(lineas_sca))}</pre>'
                "</body></html>"
            )
            tmp_html.write_text(doc_sca, encoding="utf-8")
            drv.set_window_size(1520, 900)
            drv.get(tmp_html.as_uri())
            time.sleep(0.3)
            h_sca = drv.execute_script("return document.body.scrollHeight + 30;")
            drv.set_window_size(1520, min(max(int(h_sca), 500), 2200))
            time.sleep(0.3)
            drv.save_screenshot(str(CAPTURAS_DIR / "EVI-11_SCA-01_npm_audit_resumen.png"))
    finally:
        drv.quit()
        tmp_html.unlink(missing_ok=True)


def extraer_detalle_sca_y_zap():
    salida = {"sca": {}, "zap_frontend": [], "zap_api": []}

    for mod in ("backend", "frontend"):
        p = CAPTURAS_DIR / f"npm_audit_{mod}.json"
        if p.exists():
            d = json.loads(p.read_text(encoding="utf-8"))
            paquetes = []
            for pkg, info in d.get("vulnerabilities", {}).items():
                advisories = []
                for v in info.get("via", []):
                    if isinstance(v, dict):
                        advisories.append(
                            {
                                "title": v.get("title"),
                                "severity": v.get("severity"),
                                "url": v.get("url"),
                                "cvss": v.get("cvss", {}).get("score"),
                                "cwe": v.get("cwe", []),
                            }
                        )
                paquetes.append(
                    {
                        "package": pkg,
                        "severity": info.get("severity"),
                        "range": info.get("range"),
                        "fixAvailable": bool(info.get("fixAvailable")),
                        "advisories": advisories,
                    }
                )
            salida["sca"][mod] = {
                "summary": d.get("metadata", {}).get("vulnerabilities", {}),
                "packages": paquetes,
            }

    for clave, archivo in (("zap_frontend", "zap_libreria_frontend.json"), ("zap_api", "zap_libreria_api.json")):
        p = CAPTURAS_DIR / archivo
        if p.exists():
            alertas = json.loads(p.read_text(encoding="utf-8"))
            agrupadas = {}
            for a in alertas:
                nombre = a.get("alert")
                if nombre not in agrupadas:
                    agrupadas[nombre] = {
                        "alert": nombre,
                        "risk": a.get("risk"),
                        "cweid": a.get("cweid"),
                        "wascid": a.get("wascid"),
                        "instances": 0,
                        "sample_url": a.get("url"),
                        "solution": a.get("solution", "")[:200],
                    }
                agrupadas[nombre]["instances"] += 1
            salida[clave] = list(agrupadas.values())

    destino = CAPTURAS_DIR / "detalle_sca_y_zap.json"
    destino.write_text(json.dumps(salida, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Detalle SCA y ZAP guardado en: {destino}")


if __name__ == "__main__":
    capturar_reportes_html()
    extraer_detalle_sca_y_zap()
