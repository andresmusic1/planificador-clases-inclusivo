"""
Tests del catálogo estático de referentes curriculares MEN (EBC/DBA).

El catálogo no usa MongoDB (datos estáticos en memoria en
`app/data/referentes_catalogo.py`), así que los tests no necesitan
`clean_db`: hitkean los endpoints públicos vía TestClient sin token.
"""
import re

import pytest

from app.data import referentes_catalogo
from app.models.enums import TipoReferenteCurricular

GRADOS_ESPERADOS = [f"{i}°" for i in range(1, 12)]


class TestReferentesMeta:
    def test_meta_devuelve_las_tres_areas_y_los_grados_1_a_11(self, client):
        response = client.get("/api/v1/referentes/meta")
        assert response.status_code == 200
        data = response.json()
        assert data["areas"] == ["Matemáticas", "Lenguaje", "Ciencias Naturales"]
        assert data["grados"] == GRADOS_ESPERADOS
        for area in data["areas"]:
            assert len(data["componentes_por_area"][area]) > 0

    def test_meta_incluye_los_componentes_de_cada_area(self, client):
        data = client.get("/api/v1/referentes/meta").json()
        comps = data["componentes_por_area"]
        # Matemáticas: pensamientos
        for pensamiento in ["Numérico", "Espacial", "Métrico", "Aleatorio", "Variacional"]:
            assert pensamiento in comps["Matemáticas"]
        # Lenguaje: factores
        for factor in ["Producción", "Comprensión", "Literatura", "Medios y Ética"]:
            assert factor in comps["Lenguaje"]
        # Ciencias Naturales: entornos de primaria y disciplinas de secundaria
        for componente in ["Entorno Vivo", "Entorno Físico", "Biología", "Química", "Física"]:
            assert componente in comps["Ciencias Naturales"]


class TestReferentesList:
    def test_lista_completa_sin_filtros_es_publica(self, client):
        # Sin token de autenticación: el catálogo es de referencia pública.
        response = client.get("/api/v1/referentes/")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == len(referentes_catalogo.REFERENTES_CATALOGO)
        assert len(data) > 350

    def test_filtro_por_area_y_grado(self, client):
        data = client.get(
            "/api/v1/referentes/",
            params={"area": "Matemáticas", "grado": "5°"},
        ).json()
        assert data
        assert all(r["area"] == "Matemáticas" and r["grado"] == "5°" for r in data)
        # 5° tiene 5 pensamientos: 5 EBC y 12 DBA
        assert sum(1 for r in data if r["tipo"] == "ebc") == 5
        assert sum(1 for r in data if r["tipo"] == "dba") == 12

    def test_filtro_por_tipo_dba_solo_trae_codigos(self, client):
        data = client.get("/api/v1/referentes/", params={"tipo": "dba"}).json()
        assert data
        assert all(r["tipo"] == "dba" for r in data)
        assert all(re.match(r"^DBA \d+$", r["codigo"]) for r in data)

    def test_filtro_por_componente(self, client):
        data = client.get(
            "/api/v1/referentes/",
            params={"area": "Lenguaje", "grado": "3°", "componente": "Literatura"},
        ).json()
        assert data
        assert all(r["componente"] == "Literatura" for r in data)
        # 3° Literatura: 1 EBC + 2 DBA
        assert sum(1 for r in data if r["tipo"] == "ebc") == 1
        assert sum(1 for r in data if r["tipo"] == "dba") == 2

    def test_busqueda_por_descripcion_sin_distinguir_mayusculas(self, client):
        data = client.get("/api/v1/referentes/", params={"search": "FRACCIONES"}).json()
        assert data
        assert all("fracciones" in r["descripcion"].lower() for r in data)

    def test_busqueda_sin_coincidencias_devuelve_lista_vacia(self, client):
        data = client.get(
            "/api/v1/referentes/", params={"search": "zzz-termino-inexistente"}
        ).json()
        assert data == []

    def test_tipo_invalido_devuelve_422(self, client):
        response = client.get("/api/v1/referentes/", params={"tipo": "xyz"})
        assert response.status_code == 422


class TestIntegridadDelCatalogo:
    """Guardas de calidad sobre los datos transcritos de los .docx del MEN."""

    def test_cobertura_de_grados_por_area(self):
        for area in ["Matemáticas", "Lenguaje", "Ciencias Naturales"]:
            grados = {r.grado for r in referentes_catalogo.REFERENTES_CATALOGO if r.area == area}
            assert grados == set(GRADOS_ESPERADOS), f"{area} no cubre 1° a 11°"

    def test_dba_tienen_codigo_y_ebc_no(self):
        for r in referentes_catalogo.REFERENTES_CATALOGO:
            if r.tipo == TipoReferenteCurricular.DBA:
                assert r.codigo is not None and re.match(r"^DBA \d+$", r.codigo)
            else:
                assert r.codigo is None

    def test_componente_presente_salvo_dba_de_primaria_de_ciencias(self):
        for r in referentes_catalogo.REFERENTES_CATALOGO:
            if r.componente is None:
                # Únicos sin componente: DBA de primaria de Ciencias Naturales
                # (los documentos no los asignan a un entorno específico).
                assert r.area == "Ciencias Naturales"
                assert r.tipo == TipoReferenteCurricular.DBA
                assert r.grado in {"1°", "2°", "3°", "4°", "5°"}
            else:
                assert r.componente

    def test_todas_las_entradas_tienen_ciclo(self):
        assert all(r.ciclo for r in referentes_catalogo.REFERENTES_CATALOGO)

    def test_no_hay_entradas_duplicadas(self):
        claves = {
            (r.area, r.grado, r.componente, r.tipo, r.codigo)
            for r in referentes_catalogo.REFERENTES_CATALOGO
        }
        assert len(claves) == len(referentes_catalogo.REFERENTES_CATALOGO)

    def test_volumen_esperado_por_area(self):
        conteos = {}
        for r in referentes_catalogo.REFERENTES_CATALOGO:
            conteos[r.area] = conteos.get(r.area, 0) + 1
        assert conteos["Matemáticas"] == 169   # 52 EBC + 117 DBA
        assert conteos["Lenguaje"] == 143      # 44 EBC + 99 DBA
        assert conteos["Ciencias Naturales"] == 86  # 27 EBC + 59 DBA