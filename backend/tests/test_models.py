import pytest
from datetime import datetime
from pydantic import ValidationError
from app.models.student import PerfilEstudiante
from app.models.activity import Actividad, Adaptacion
from app.models.class_moment import MomentoClase
from app.models.lesson_plan import (
    Planificacion, Recurso, CriterioEvaluacion, 
    Evaluacion, AdaptacionDUA, CumplimientoNormativo, ReferenteCurricular
)
from app.models.enums import (
    TipoEstudiante, TipoMomento, TipoActividad, 
    PrincipioDUA, EstadoPlanificacion, TipoRecurso, TipoEvaluacion,
    CategoriaPerfil, TipoReferenteCurricular, FaseMEN, FormatoAccesible
)


class TestPerfilEstudiante:
    """Tests for PerfilEstudiante model"""
    
    def test_perfil_estudiante_valid(self):
        """Test creating a valid student profile"""
        perfil = PerfilEstudiante(
            tipo=TipoEstudiante.DISCAPACIDAD_VISUAL,
            necesidades_especiales=["Material en braille"],
            adaptaciones_requeridas=["Software lector de pantalla"],
            fortalezas=["Excelente memoria auditiva"],
            desafios=["Acceso a material visual"]
        )
        assert perfil.tipo == TipoEstudiante.DISCAPACIDAD_VISUAL
        assert len(perfil.necesidades_especiales) == 1
        assert len(perfil.adaptaciones_requeridas) == 1
    
    def test_perfil_estudiante_defaults(self):
        """Test student profile with default values"""
        perfil = PerfilEstudiante(tipo=TipoEstudiante.REGULAR)
        assert perfil.necesidades_especiales == []
        assert perfil.adaptaciones_requeridas == []
        assert perfil.fortalezas == []
        assert perfil.desafios == []
        assert perfil.descripcion_adicional is None
    
    def test_perfil_estudiante_invalid_tipo(self):
        """Test student profile with invalid type"""
        with pytest.raises(ValidationError):
            PerfilEstudiante(tipo="invalid_type")


class TestAdaptacion:
    """Tests for Adaptacion model"""
    
    def test_adaptacion_valid(self):
        """Test creating a valid adaptation"""
        adaptacion = Adaptacion(
            descripcion="Uso de figuras texturizadas",
            tipo_estudiante="discapacidad_visual",
            recursos_adicionales=["Figuras geométricas texturizadas"]
        )
        assert adaptacion.descripcion == "Uso de figuras texturizadas"
        assert adaptacion.tipo_estudiante == "discapacidad_visual"
        assert len(adaptacion.recursos_adicionales) == 1
    
    def test_adaptacion_empty_recursos(self):
        """Test adaptation with empty additional resources"""
        adaptacion = Adaptacion(
            descripcion="Adaptación básica",
            tipo_estudiante="regular"
        )
        assert adaptacion.recursos_adicionales == []


class TestActividad:
    """Tests for Actividad model"""
    
    def test_actividad_valid(self):
        """Test creating a valid activity"""
        actividad = Actividad(
            nombre="Exploración geométrica",
            descripcion="Los estudiantes exploran figuras geométricas usando material manipulativo",
            duracion_minutos=30,
            tipo_actividad=TipoActividad.GRUPAL,
            principios_dua=[PrincipioDUA.OPCIONES_PERCEPCION],
            recursos=["Figuras geométricas", "Hojas de trabajo"]
        )
        assert actividad.nombre == "Exploración geométrica"
        assert actividad.duracion_minutos == 30
        assert actividad.tipo_actividad == TipoActividad.GRUPAL
        assert len(actividad.principios_dua) == 1
        assert len(actividad.recursos) == 2
    
    def test_actividad_invalid_duracion(self):
        """Test activity with invalid duration"""
        with pytest.raises(ValidationError):
            Actividad(
                nombre="Test",
                descripcion="Test description",
                duracion_minutos=0,  # Invalid: must be >= 1
                tipo_actividad=TipoActividad.INDIVIDUAL
            )
        
        with pytest.raises(ValidationError):
            Actividad(
                nombre="Test",
                descripcion="Test description",
                duracion_minutos=200,  # Invalid: must be <= 180
                tipo_actividad=TipoActividad.INDIVIDUAL
            )
    
    def test_actividad_nombre_length(self):
        """Test activity name length validation"""
        with pytest.raises(ValidationError):
            Actividad(
                nombre="",  # Invalid: too short
                descripcion="Test description",
                duracion_minutos=30,
                tipo_actividad=TipoActividad.INDIVIDUAL
            )
        
        with pytest.raises(ValidationError):
            Actividad(
                nombre="x" * 201,  # Invalid: too long
                descripcion="Test description",
                duracion_minutos=30,
                tipo_actividad=TipoActividad.INDIVIDUAL
            )
    
    def test_actividad_descripcion_length(self):
        """Test activity description length validation"""
        with pytest.raises(ValidationError):
            Actividad(
                nombre="Test",
                descripcion="Short",  # Invalid: too short (< 10 chars)
                duracion_minutos=30,
                tipo_actividad=TipoActividad.INDIVIDUAL
            )


class TestMomentoClase:
    """Tests for MomentoClase model"""
    
    def test_momento_clase_valid(self):
        """Test creating a valid class moment"""
        actividad = Actividad(
            nombre="Saludo",
            descripcion="Saludo grupal y activación",
            duracion_minutos=10,
            tipo_actividad=TipoActividad.PLENARIA
        )
        
        momento = MomentoClase(
            tipo=TipoMomento.INICIO,
            duracion_minutos=10,
            actividades=[actividad],
            principios_dua=[PrincipioDUA.OPCIONES_INTERES],
            recursos_necesarios=["Música de fondo"]
        )
        
        assert momento.tipo == TipoMomento.INICIO
        assert momento.duracion_minutos == 10
        assert len(momento.actividades) == 1
        assert len(momento.principios_dua) == 1
    
    def test_momento_clase_sin_actividades(self):
        """Test class moment without activities (should fail)"""
        with pytest.raises(ValidationError):
            MomentoClase(
                tipo=TipoMomento.INICIO,
                duracion_minutos=10,
                actividades=[]  # Invalid: must have at least one activity
            )
    
    def test_momento_clase_duracion_incoherente(self):
        """Test class moment with incoherent duration"""
        actividad = Actividad(
            nombre="Test",
            descripcion="Test description",
            duracion_minutos=10,
            tipo_actividad=TipoActividad.INDIVIDUAL
        )
        
        with pytest.raises(ValidationError):
            MomentoClase(
                tipo=TipoMomento.INICIO,
                duracion_minutos=20,  # Incoherent with activity duration (10)
                actividades=[actividad]
            )
    
    def test_momento_clase_duracion_tolerancia(self):
        """Test class moment duration tolerance"""
        actividad = Actividad(
            nombre="Test",
            descripcion="Test description",
            duracion_minutos=10,
            tipo_actividad=TipoActividad.INDIVIDUAL
        )
        
        # Should pass with 5-minute tolerance
        momento = MomentoClase(
            tipo=TipoMomento.INICIO,
            duracion_minutos=12,  # Within tolerance
            actividades=[actividad]
        )
        assert momento.duracion_minutos == 12


class TestRecurso:
    """Tests for Recurso model"""
    
    def test_recurso_valid(self):
        """Test creating a valid resource"""
        recurso = Recurso(
            nombre="Proyector",
            tipo=TipoRecurso.HERRAMIENTA_TECNOLOGICA,
            descripcion="Proyector para presentaciones",
            cantidad=1,
            disponible=True
        )
        assert recurso.nombre == "Proyector"
        assert recurso.tipo == TipoRecurso.HERRAMIENTA_TECNOLOGICA
        assert recurso.cantidad == 1
        assert recurso.disponible is True
    
    def test_recurso_defaults(self):
        """Test resource with default values"""
        recurso = Recurso(
            nombre="Tablero",
            tipo=TipoRecurso.MATERIAL_FISICO
        )
        assert recurso.cantidad == 1
        assert recurso.disponible is True
        assert recurso.descripcion is None
    
    def test_recurso_cantidad_invalid(self):
        """Test resource with invalid quantity"""
        with pytest.raises(ValidationError):
            Recurso(
                nombre="Test",
                tipo=TipoRecurso.MATERIAL_FISICO,
                cantidad=0  # Invalid: must be >= 1
            )


class TestCriterioEvaluacion:
    """Tests for CriterioEvaluacion model"""
    
    def test_criterio_evaluacion_valid(self):
        """Test creating a valid evaluation criterion"""
        criterio = CriterioEvaluacion(
            descripcion="Participación activa",
            peso=30.0,
            indicadores=["Hace preguntas", "Responde correctamente"]
        )
        assert criterio.descripcion == "Participación activa"
        assert criterio.peso == 30.0
        assert len(criterio.indicadores) == 2
    
    def test_criterio_evaluacion_peso_invalid(self):
        """Test evaluation criterion with invalid weight"""
        with pytest.raises(ValidationError):
            CriterioEvaluacion(
                descripcion="Test",
                peso=-1.0  # Invalid: must be >= 0
            )
        
        with pytest.raises(ValidationError):
            CriterioEvaluacion(
                descripcion="Test",
                peso=101.0  # Invalid: must be <= 100
            )


class TestEvaluacion:
    """Tests for Evaluacion model"""
    
    def test_evaluacion_valid(self):
        """Test creating a valid evaluation"""
        criterio = CriterioEvaluacion(
            descripcion="Participación",
            peso=50.0
        )
        
        evaluacion = Evaluacion(
            tipo=TipoEvaluacion.FORMATIVA,
            criterios=[criterio],
            instrumentos=["Rúbrica", "Observación"],
            adaptaciones_evaluacion=["Tiempo adicional"]
        )
        
        assert evaluacion.tipo == TipoEvaluacion.FORMATIVA
        assert len(evaluacion.criterios) == 1
        assert len(evaluacion.instrumentos) == 2
        assert len(evaluacion.adaptaciones_evaluacion) == 1


class TestAdaptacionDUA:
    """Tests for AdaptacionDUA model"""
    
    def test_adaptacion_dua_valid(self):
        """Test creating a valid DUA adaptation"""
        adaptacion = AdaptacionDUA(
            principio=PrincipioDUA.OPCIONES_PERCEPCION,
            descripcion="Uso de material visual y auditivo",
            estudiantes_objetivo=["discapacidad_visual"],
            recursos_adicionales=["Audio descriptivo"]
        )
        
        assert adaptacion.principio == PrincipioDUA.OPCIONES_PERCEPCION
        assert adaptacion.descripcion == "Uso de material visual y auditivo"
        assert len(adaptacion.estudiantes_objetivo) == 1
        assert len(adaptacion.recursos_adicionales) == 1


class TestCumplimientoNormativo:
    """Tests for CumplimientoNormativo model"""
    
    def test_cumplimiento_normativo_valid(self):
        """Test creating a valid normative compliance"""
        cumplimiento = CumplimientoNormativo(
            decreto_1421=True,
            estandares_basicos=True,
            dua_completo=False,
            observaciones=["Falta completar adaptaciones DUA"]
        )
        
        assert cumplimiento.decreto_1421 is True
        assert cumplimiento.estandares_basicos is True
        assert cumplimiento.dua_completo is False
        assert len(cumplimiento.observaciones) == 1
    
    def test_cumplimiento_normativo_defaults(self):
        """Test normative compliance with default values"""
        cumplimiento = CumplimientoNormativo()
        assert cumplimiento.decreto_1421 is False
        assert cumplimiento.estandares_basicos is False
        assert cumplimiento.dua_completo is False
        assert cumplimiento.observaciones == []


class TestPlanificacion:
    """Tests for Planificacion model"""
    
    def test_planificacion_valid(self):
        """Test creating a valid lesson plan"""
        planificacion = Planificacion(
            titulo="Introducción a las figuras geométricas",
            area_conocimiento="Matemáticas",
            grado="3°",
            duracion_minutos=90,
            objetivo_general="Identificar y clasificar figuras geométricas básicas",
            objetivos_especificos=["Reconocer triángulos", "Clasificar figuras"],
            docente_id="507f1f77bcf86cd799439011"
        )
        
        assert planificacion.titulo == "Introducción a las figuras geométricas"
        assert planificacion.area_conocimiento == "Matemáticas"
        assert planificacion.grado == "3°"
        assert planificacion.duracion_minutos == 90
        assert len(planificacion.objetivos_especificos) == 2
        assert planificacion.estado == EstadoPlanificacion.BORRADOR
        assert isinstance(planificacion.fecha_creacion, datetime)
    
    def test_planificacion_titulo_length(self):
        """Test lesson plan title length validation"""
        with pytest.raises(ValidationError):
            Planificacion(
                titulo="Test",  # Invalid: too short (< 5 chars)
                area_conocimiento="Matemáticas",
                grado="3°",
                duracion_minutos=90,
                objetivo_general="Test objective",
                objetivos_especificos=["Test"],
                docente_id="507f1f77bcf86cd799439011"
            )
        
        with pytest.raises(ValidationError):
            Planificacion(
                titulo="x" * 201,  # Invalid: too long (> 200 chars)
                area_conocimiento="Matemáticas",
                grado="3°",
                duracion_minutos=90,
                objetivo_general="Test objective",
                objetivos_especificos=["Test"],
                docente_id="507f1f77bcf86cd799439011"
            )
    
    def test_planificacion_duracion_invalid(self):
        """Test lesson plan with invalid duration"""
        with pytest.raises(ValidationError):
            Planificacion(
                titulo="Test Plan",
                area_conocimiento="Matemáticas",
                grado="3°",
                duracion_minutos=20,  # Invalid: < 30
                objetivo_general="Test objective",
                objetivos_especificos=["Test"],
                docente_id="507f1f77bcf86cd799439011"
            )
        
        with pytest.raises(ValidationError):
            Planificacion(
                titulo="Test Plan",
                area_conocimiento="Matemáticas",
                grado="3°",
                duracion_minutos=400,  # Invalid: > 300
                objetivo_general="Test objective",
                objetivos_especificos=["Test"],
                docente_id="507f1f77bcf86cd799439011"
            )
    
    def test_planificacion_objetivo_general_length(self):
        """Test lesson plan general objective length validation"""
        with pytest.raises(ValidationError):
            Planificacion(
                titulo="Test Plan",
                area_conocimiento="Matemáticas",
                grado="3°",
                duracion_minutos=90,
                objetivo_general="Short",  # Invalid: < 20 chars
                objetivos_especificos=["Test"],
                docente_id="507f1f77bcf86cd799439011"
            )
    
    def test_planificacion_sin_objetivos_especificos(self):
        """Test lesson plan without specific objectives (strict: non-borrador)"""
        with pytest.raises(ValidationError):
            Planificacion(
                titulo="Test Plan",
                area_conocimiento="Matemáticas",
                grado="3°",
                duracion_minutos=90,
                objetivo_general="This is a valid general objective",
                objetivos_especificos=[],  # Invalid: must have at least one
                docente_id="507f1f77bcf86cd799439011",
                estado=EstadoPlanificacion.FINALIZADO  # strict validation applies
            )
    
    def test_planificacion_borrador_sin_objetivos_especificos(self):
        """Borrador permite guardado parcial: no exige objetivos específicos"""
        planificacion = Planificacion(
            titulo="Borrador incompleto",
            area_conocimiento="Matemáticas",
            grado="3°",
            duracion_minutos=90,
            objetivo_general="Objetivo general lo bastante largo para validar",
            objetivos_especificos=[],  # allowed while in draft
            docente_id="507f1f77bcf86cd799439011"
            # estado defaults to BORRADOR
        )
        assert planificacion.estado == EstadoPlanificacion.BORRADOR
        assert planificacion.objetivos_especificos == []
    
    def test_planificacion_duracion_coherente_momentos(self):
        """Test lesson plan duration coherence with class moments"""
        actividad = Actividad(
            nombre="Test",
            descripcion="Test description",
            duracion_minutos=30,
            tipo_actividad=TipoActividad.INDIVIDUAL
        )
        
        momento_inicio = MomentoClase(
            tipo=TipoMomento.INICIO,
            duracion_minutos=30,
            actividades=[actividad]
        )
        
        # Should fail due to incoherent total duration (strict: non-borrador)
        with pytest.raises(ValidationError):
            Planificacion(
                titulo="Test Plan",
                area_conocimiento="Matemáticas",
                grado="3°",
                duracion_minutos=90,  # Incoherent with moment duration (30)
                objetivo_general="This is a valid general objective",
                objetivos_especificos=["Test objective"],
                docente_id="507f1f77bcf86cd799439011",
                momento_inicio=momento_inicio,
                estado=EstadoPlanificacion.FINALIZADO
            )
    
    def test_planificacion_borrador_duracion_incoherente(self):
        """Borrador permite guardado parcial: no exige coherencia de duraciones"""
        actividad = Actividad(
            nombre="Test",
            descripcion="Test description",
            duracion_minutos=30,
            tipo_actividad=TipoActividad.INDIVIDUAL
        )
        momento_inicio = MomentoClase(
            tipo=TipoMomento.INICIO,
            duracion_minutos=30,
            actividades=[actividad]
        )
        # Incoherent (30 vs 90) but allowed while in draft
        planificacion = Planificacion(
            titulo="Borrador con momentos parciales",
            area_conocimiento="Matemáticas",
            grado="3°",
            duracion_minutos=90,
            objetivo_general="Objetivo general lo bastante largo para validar",
            objetivos_especificos=["Test objective"],
            docente_id="507f1f77bcf86cd799439011",
            momento_inicio=momento_inicio
        )
        assert planificacion.duracion_minutos == 90
    
    def test_planificacion_duracion_tolerancia_momentos(self):
        """Test lesson plan duration tolerance with class moments"""
        actividad = Actividad(
            nombre="Test",
            descripcion="Test description",
            duracion_minutos=30,
            tipo_actividad=TipoActividad.INDIVIDUAL
        )
        
        momento_inicio = MomentoClase(
            tipo=TipoMomento.INICIO,
            duracion_minutos=30,
            actividades=[actividad]
        )
        
        # Should pass with 10-minute tolerance (strict: non-borrador)
        planificacion = Planificacion(
            titulo="Test Plan",
            area_conocimiento="Matemáticas",
            grado="3°",
            duracion_minutos=35,  # Within tolerance
            objetivo_general="This is a valid general objective",
            objetivos_especificos=["Test objective"],
            docente_id="507f1f77bcf86cd799439011",
            momento_inicio=momento_inicio,
            estado=EstadoPlanificacion.FINALIZADO
        )
        
        assert planificacion.duracion_minutos == 35


class TestReferenteCurricular:
    """Tests for ReferenteCurricular model (wizard paso 1)"""
    
    def test_referente_dba_valid(self):
        referente = ReferenteCurricular(
            tipo_referente=TipoReferenteCurricular.DBA,
            area="Matemáticas",
            grado="5°",
            codigo="T.5.1",
            descripcion="Se comunica y representa ideas matemáticas usando varios lenguajes"
        )
        assert referente.tipo_referente == TipoReferenteCurricular.DBA
        assert referente.codigo == "T.5.1"
        assert referente.area == "Matemáticas"
    
    def test_referente_ebc_sin_codigo(self):
        """El código es opcional"""
        referente = ReferenteCurricular(
            tipo_referente=TipoReferenteCurricular.EBC,
            area="Matemáticas",
            grado="5°",
            descripcion="Pensamiento numérico: propongo y resuelvo problemas"
        )
        assert referente.codigo is None
    
    def test_referente_descripcion_corta_invalida(self):
        with pytest.raises(ValidationError):
            ReferenteCurricular(
                tipo_referente=TipoReferenteCurricular.DBA,
                area="Matemáticas",
                grado="5°",
                descripcion="abc"  # < 5 chars
            )
    
    def test_referente_tipo_invalido(self):
        with pytest.raises(ValidationError):
            ReferenteCurricular(
                tipo_referente="invalido",
                area="Matemáticas",
                grado="5°",
                descripcion="Descripción válida del referente"
            )


class TestPerfilEstudianteInclusivo:
    """Tests for the inclusive fields of PerfilEstudiante (wizard paso 2)"""
    
    def test_perfil_categoria_y_barreras(self):
        perfil = PerfilEstudiante(
            tipo=TipoEstudiante.DISCAPACIDAD_VISUAL,
            categoria=CategoriaPerfil.DISCAPACIDAD,
            barreras=["Acceso a material visual impreso"],
            ajustes_razonables=["Material en alto contraste", "Descripción verbal"],
            tiene_piar=True
        )
        assert perfil.categoria == CategoriaPerfil.DISCAPACIDAD
        assert len(perfil.barreras) == 1
        assert len(perfil.ajustes_razonables) == 2
        assert perfil.tiene_piar is True
    
    def test_perfil_talento_excepcional(self):
        perfil = PerfilEstudiante(
            tipo=TipoEstudiante.SUPERDOTADO,
            categoria=CategoriaPerfil.TALENTO_EXCEPCIONAL,
            barreras=["Falta de retos que estimen su ritmo"],
            ajustes_razonables=["Retos de enriquecimiento"]
        )
        assert perfil.categoria == CategoriaPerfil.TALENTO_EXCEPCIONAL
        assert perfil.tiene_piar is None  # only meaningful for discapacidad
    
    def test_perfil_categoria_default_regular(self):
        """Backward compat: categoria defaults to regular"""
        perfil = PerfilEstudiante(tipo=TipoEstudiante.REGULAR)
        assert perfil.categoria == CategoriaPerfil.REGULAR
        assert perfil.barreras == []
        assert perfil.ajustes_razonables == []
        assert perfil.tiene_piar is None


class TestActividadFaseMEN:
    """Tests for Actividad.fase_men (wizard pasos 3-5)"""
    
    def test_actividad_con_fase_men(self):
        actividad = Actividad(
            nombre="Exploración con material concreto",
            descripcion="Los estudiantes manipulan piezas para explorar partes y todo",
            duracion_minutos=15,
            tipo_actividad=TipoActividad.GRUPAL,
            fase_men=FaseMEN.EXPLORACION
        )
        assert actividad.fase_men == FaseMEN.EXPLORACION
    
    def test_actividad_fase_men_opcional(self):
        """fase_men is optional (backward compat)"""
        actividad = Actividad(
            nombre="Actividad sin fase",
            descripcion="Descripción de la actividad sin fase MEN asignada",
            duracion_minutos=10,
            tipo_actividad=TipoActividad.INDIVIDUAL
        )
        assert actividad.fase_men is None


class TestMomentoClaseInclusivo:
    """Tests for MomentoClase ajustes_especificos / retos_enriquecimiento"""
    
    def test_momento_con_ajustes_y_retos(self):
        actividad = Actividad(
            nombre="Práctica guiada",
            descripcion="Práctica guiada con acompañamiento del docente",
            duracion_minutos=20,
            tipo_actividad=TipoActividad.GRUPAL
        )
        momento = MomentoClase(
            tipo=TipoMomento.DESARROLLO,
            duracion_minutos=20,
            actividades=[actividad],
            ajustes_especificos=["Instrucciones verbales + escritas"],
            retos_enriquecimiento=["Predecir patrones antes de la explicación"]
        )
        assert momento.ajustes_especificos == ["Instrucciones verbales + escritas"]
        assert momento.retos_enriquecimiento == ["Predecir patrones antes de la explicación"]
    
    def test_momento_nuevos_campos_default(self):
        actividad = Actividad(
            nombre="Actividad",
            descripcion="Descripción de la actividad de prueba",
            duracion_minutos=10,
            tipo_actividad=TipoActividad.INDIVIDUAL
        )
        momento = MomentoClase(
            tipo=TipoMomento.INICIO,
            duracion_minutos=10,
            actividades=[actividad]
        )
        assert momento.ajustes_especificos == []
        assert momento.retos_enriquecimiento == []


class TestRecursoFormatoAccesible:
    """Tests for Recurso.formatos_accesibles (wizard paso 6)"""
    
    def test_recurso_con_formatos_accesibles(self):
        recurso = Recurso(
            nombre="Piezas de fracciones",
            tipo=TipoRecurso.MATERIAL_FISICO,
            formatos_accesibles=[FormatoAccesible.TACTIL, FormatoAccesible.ALTO_CONTRASTE]
        )
        assert len(recurso.formatos_accesibles) == 2
        assert FormatoAccesible.TACTIL in recurso.formatos_accesibles
    
    def test_recurso_formatos_default(self):
        recurso = Recurso(nombre="Tablero", tipo=TipoRecurso.MATERIAL_FISICO)
        assert recurso.formatos_accesibles == []
    
    def test_recurso_formato_invalido(self):
        with pytest.raises(ValidationError):
            Recurso(
                nombre="Test",
                tipo=TipoRecurso.MATERIAL_FISICO,
                formatos_accesibles=["formato_inexistente"]
            )


class TestEvaluacionFormasDemostrar:
    """Tests for Evaluacion.formas_demostrar_aprendizaje (wizard paso 6)"""
    
    def test_evaluacion_formas_demostrar(self):
        evaluacion = Evaluacion(
            tipo=TipoEvaluacion.FORMATIVA,
            formas_demostrar_aprendizaje=["Explicación oral", "Modelo con material", "Dibujo"]
        )
        assert len(evaluacion.formas_demostrar_aprendizaje) == 3
    
    def test_evaluacion_formas_default(self):
        evaluacion = Evaluacion(tipo=TipoEvaluacion.FORMATIVA)
        assert evaluacion.formas_demostrar_aprendizaje == []


class TestPlanificacionReferentes:
    """Tests for Planificacion.referentes_curriculares"""
    
    def test_planificacion_con_referentes(self):
        planificacion = Planificacion(
            titulo="Plan con referentes",
            area_conocimiento="Matemáticas",
            grado="5°",
            duracion_minutos=90,
            objetivo_general="Objetivo general lo bastante largo para validar el modelo",
            objetivos_especificos=["Objetivo específico"],
            referentes_curriculares=[
                ReferenteCurricular(
                    tipo_referente=TipoReferenteCurricular.DBA,
                    area="Matemáticas",
                    grado="5°",
                    codigo="T.5.1",
                    descripcion="Se comunica y representa ideas matemáticas"
                )
            ],
            docente_id="507f1f77bcf86cd799439011"
        )
        assert len(planificacion.referentes_curriculares) == 1
        assert planificacion.referentes_curriculares[0].codigo == "T.5.1"
    
    def test_planificacion_referentes_default(self):
        planificacion = Planificacion(
            titulo="Plan sin referentes",
            area_conocimiento="Matemáticas",
            grado="3°",
            duracion_minutos=60,
            objetivo_general="Objetivo general lo bastante largo para validar",
            objetivos_especificos=["Objetivo"],
            docente_id="507f1f77bcf86cd799439011"
        )
        assert planificacion.referentes_curriculares == []