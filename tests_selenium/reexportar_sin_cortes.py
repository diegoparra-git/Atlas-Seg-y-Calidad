"""
Re-exporta sin barras de scroll ni recortes (usando Emulation.setDeviceMetricsOverride):
- EVI-1_reporte_selenium_completo.png (con 'Hide all details' para mostrar las 23 filas igual al borrador pág. 13)
- EVI-2_consola_short_test_summary.png
- EVI-9_zap_frontend_resumen.png
- EVI-10_zap_api_resumen.png
- EVI-11_SCA-01_npm_audit_resumen.png
- GRAFICO_5_1_eficiencia_y_regresion.png
- DIAGRAMA_3_7_pipeline_devsecops.png
"""
import base64
import time
from conftest import CAPTURAS_DIR, crear_driver_navegador
from generar_graficos_informe import HTML_DIAGRAMA_3_7, HTML_GRAFICO_5_1


def screenshot_full_element(drv, width: int, destino, max_h: int = 3200):
    drv.execute_cdp_cmd(
        "Emulation.setDeviceMetricsOverride",
        {"width": width, "height": 900, "deviceScaleFactor": 1.5, "mobile": False},
    )
    time.sleep(0.25)
    h = drv.execute_script("return Math.ceil(document.documentElement.scrollHeight);")
    altura = min(max(int(h) + 24, 380), max_h)
    drv.execute_cdp_cmd(
        "Emulation.setDeviceMetricsOverride",
        {"width": width, "height": altura, "deviceScaleFactor": 1.5, "mobile": False},
    )
    time.sleep(0.25)
    png_b64 = drv.execute_cdp_cmd("Page.captureScreenshot", {"format": "png"})["data"]
    destino.write_bytes(base64.b64decode(png_b64))


def main():
    drv = crear_driver_navegador("chrome")
    tmp = CAPTURAS_DIR / "_tmp_clean.html"
    try:
        # 1) EVI-1: reporte_selenium.html colapsado (tabla compacta de los 23 casos igual al borrador pág. 13)
        rep_sel = CAPTURAS_DIR / "reporte_selenium.html"
        if rep_sel.exists():
            drv.get(rep_sel.as_uri())
            time.sleep(0.8)
            drv.execute_script(
                """
                const btn = Array.from(document.querySelectorAll('a, button, span'))
                    .find(el => el.textContent && el.textContent.includes('Hide all details'));
                if (btn) btn.click();
                """
            )
            time.sleep(0.4)
            screenshot_full_element(drv, 1360, CAPTURAS_DIR / "EVI-1_reporte_selenium_completo.png", max_h=2400)

        # 2) GRAFICO_5_1 sin recortes ni barras de scroll
        tmp.write_text(HTML_GRAFICO_5_1, encoding="utf-8")
        drv.get(tmp.as_uri())
        screenshot_full_element(drv, 1260, CAPTURAS_DIR / "GRAFICO_5_1_eficiencia_y_regresion.png")

        # 3) DIAGRAMA_3_7 sin recortes ni barras de scroll
        tmp.write_text(HTML_DIAGRAMA_3_7, encoding="utf-8")
        drv.get(tmp.as_uri())
        screenshot_full_element(drv, 1340, CAPTURAS_DIR / "DIAGRAMA_3_7_pipeline_devsecops.png")

        # 4) EVI-9 y EVI-10 (ZAP Frontend y API completos sin scrollbar)
        for nombre_html, nombre_png in (
            ("zap_frontend.html", "EVI-9_zap_frontend_resumen.png"),
            ("zap_api.html", "EVI-10_zap_api_resumen.png"),
        ):
            p = CAPTURAS_DIR / nombre_html
            if p.exists():
                drv.get(p.as_uri())
                time.sleep(0.5)
                # Ocultar el detalle largo de instancias al final para dejar Summary + Insights + Alerts nítidos como pág. 17
                drv.execute_script(
                    """
                    const h3s = Array.from(document.querySelectorAll('h3'));
                    const detailHeader = h3s.find(h => h.textContent.includes('Alert Detail'));
                    if (detailHeader) {
                        let el = detailHeader;
                        while (el) {
                            const next = el.nextElementSibling;
                            el.style.display = 'none';
                            el = next;
                        }
                    }
                    """
                )
                screenshot_full_element(drv, 1380, CAPTURAS_DIR / nombre_png, max_h=2200)
    finally:
        drv.quit()
        tmp.unlink(missing_ok=True)
    print("Imágenes re-exportadas sin recortes ni scrollbars.")


if __name__ == "__main__":
    main()
