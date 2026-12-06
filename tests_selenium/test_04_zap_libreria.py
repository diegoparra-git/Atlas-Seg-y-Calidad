"""
Pruebas automatizadas DAST con OWASP ZAP a través de su librería oficial de Python (`zaproxy` / `ZAPv2`).
Guarda todos los reportes HTML y JSON directamente en `CodigoFuenteETA/capturas/`.
"""
import json
import time

import pytest
import requests
from zapv2 import ZAPv2

from conftest import (
    CAPTURAS_DIR,
    ZAP_API_KEY,
    ZAP_PROXY_URL,
    ZAP_TARGET_API_OPENAPI,
    ZAP_TARGET_FRONTEND,
)
from test_01_funcionales import caso


def _obtener_cliente_zap() -> ZAPv2:
    """Conecta con el daemon de OWASP ZAP mediante la librería oficial zaproxy."""
    try:
        resp = requests.get(f"{ZAP_PROXY_URL}/JSON/core/view/version/", timeout=5)
        resp.raise_for_status()
    except Exception as exc:
        pytest.skip(f"Daemon de OWASP ZAP no disponible en {ZAP_PROXY_URL}: {exc}")

    return ZAPv2(
        apikey=ZAP_API_KEY,
        proxies={"http": ZAP_PROXY_URL, "https": ZAP_PROXY_URL},
    )


@pytest.mark.zap
@caso("ZAP-01", "Escaneo DAST Spider + Pasivo en Frontend Atlas-ET vía librería zaproxy", "Seguridad DAST - OWASP ZAP", "MODERADO", "Regresión DAST")
def test_zap01_escaneo_frontend_libreria(request):
    zap = _obtener_cliente_zap()
    zap.core.new_session(name="atlas_et_frontend", overwrite=True)

    zap.urlopen(ZAP_TARGET_FRONTEND)
    time.sleep(1)

    scan_id = zap.spider.scan(ZAP_TARGET_FRONTEND)
    while int(zap.spider.status(scan_id)) < 100:
        time.sleep(1)

    while int(zap.pscan.records_to_scan) > 0:
        time.sleep(1)

    alertas = zap.core.alerts(baseurl=ZAP_TARGET_FRONTEND)
    reporte_html = CAPTURAS_DIR / "zap_libreria_frontend.html"
    reporte_json = CAPTURAS_DIR / "zap_libreria_frontend.json"

    reporte_html.write_text(zap.core.htmlreport(), encoding="utf-8")
    reporte_json.write_text(json.dumps(alertas, indent=2, ensure_ascii=False), encoding="utf-8")
    request.node._evidencia_custom = "capturas/zap_libreria_frontend.html"

    riesgos_altos_o_medios = [a for a in alertas if a.get("risk") in ("High", "Medium")]
    resumen_alertas = ", ".join(sorted({f"{a.get('alert')} [{a.get('risk')}]" for a in riesgos_altos_o_medios}))

    assert len(riesgos_altos_o_medios) == 0, (
        f"HALLAZGOS DAST FRONTEND PERSISTENTES ({len(riesgos_altos_o_medios)} instancias High/Medium vía librería ZAP): "
        f"{resumen_alertas}."
    )


@pytest.mark.zap
@caso("ZAP-02", "Auditoría DAST de API OpenAPI v2.0 Backend Atlas-ET vía librería zaproxy", "Seguridad DAST - OWASP ZAP", "MODERADO", "Regresión DAST")
def test_zap02_escaneo_api_openapi_libreria(request):
    zap = _obtener_cliente_zap()
    zap.core.new_session(name="atlas_et_api", overwrite=True)

    zap.openapi.import_url(ZAP_TARGET_API_OPENAPI)
    time.sleep(2)

    while int(zap.pscan.records_to_scan) > 0:
        time.sleep(1)

    base_api = ZAP_TARGET_API_OPENAPI.rsplit("/", 1)[0]
    alertas_api = zap.core.alerts(baseurl=base_api)

    reporte_html = CAPTURAS_DIR / "zap_libreria_api.html"
    reporte_json = CAPTURAS_DIR / "zap_libreria_api.json"

    reporte_html.write_text(zap.core.htmlreport(), encoding="utf-8")
    reporte_json.write_text(json.dumps(alertas_api, indent=2, ensure_ascii=False), encoding="utf-8")
    request.node._evidencia_custom = "capturas/zap_libreria_api.html"

    riesgos_altos_o_medios = [a for a in alertas_api if a.get("risk") in ("High", "Medium")]
    resumen_alertas = ", ".join(sorted({f"{a.get('alert')} [{a.get('risk')}]" for a in riesgos_altos_o_medios}))

    assert len(riesgos_altos_o_medios) == 0, (
        f"HALLAZGOS DAST API PERSISTENTES ({len(riesgos_altos_o_medios)} instancias High/Medium vía librería ZAP): "
        f"{resumen_alertas}."
    )
