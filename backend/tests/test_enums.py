import pytest
from app.models.enums import (
    TipoEstudiante, TipoMomento, TipoActividad, PrincipioDUA,
    EstadoPlanificacion, TipoRecurso, TipoEvaluacion,
    CategoriaPerfil, TipoReferenteCurricular, FaseMEN, FormatoAccesible
)


class TestEnums:
    """Tests for all enum classes"""
    
    def test_tipo_estudiante_values(self):
        """Test TipoEstudiante enum values"""
        assert TipoEstudiante.REGULAR == "regular"
        assert TipoEstudiante.NECESIDADES_ESPECIALES == "necesidades_especiales"
        assert TipoEstudiante.SUPERDOTADO == "superdotado"
        assert TipoEstudiante.DIFICULTADES_APRENDIZAJE == "dificultades_aprendizaje"
        assert TipoEstudiante.DISCAPACIDAD_VISUAL == "discapacidad_visual"
        assert TipoEstudiante.DISCAPACIDAD_AUDITIVA == "discapacidad_auditiva"
        assert TipoEstudiante.DISCAPACIDAD_MOTORA == "discapacidad_motora"
        assert TipoEstudiante.DISCAPACIDAD_COGNITIVA == "discapacidad_cognitiva"
        
        # Test that all values are strings
        for tipo in TipoEstudiante:
            assert isinstance(tipo.value, str)
    
    def test_tipo_momento_values(self):
        """Test TipoMomento enum values"""
        assert TipoMomento.INICIO == "inicio"
        assert TipoMomento.DESARROLLO == "desarrollo"
        assert TipoMomento.CIERRE == "cierre"
        
        # Test that we have exactly 3 moments
        assert len(list(TipoMomento)) == 3
    
    def test_tipo_actividad_values(self):
        """Test TipoActividad enum values"""
        assert TipoActividad.INDIVIDUAL == "individual"
        assert TipoActividad.GRUPAL == "grupal"
        assert TipoActividad.PLENARIA == "plenaria"
        assert TipoActividad.PRACTICA == "practica"
        assert TipoActividad.TEORICA == "teorica"
        assert TipoActividad.EVALUATIVA == "evaluativa"
        assert TipoActividad.LUDICA == "ludica"
        
        # Test that all values are strings
        for tipo in TipoActividad:
            assert isinstance(tipo.value, str)
    
    def test_principio_dua_values(self):
        """Test PrincipioDUA enum values and structure"""
        # Principio 1: Representación
        assert PrincipioDUA.OPCIONES_PERCEPCION == "opciones_percepcion"
        assert PrincipioDUA.OPCIONES_LENGUAJE == "opciones_lenguaje"
        assert PrincipioDUA.OPCIONES_COMPRENSION == "opciones_comprension"
        
        # Principio 2: Acción y Expresión
        assert PrincipioDUA.OPCIONES_ACCION_FISICA == "opciones_accion_fisica"
        assert PrincipioDUA.OPCIONES_EXPRESION == "opciones_expresion"
        assert PrincipioDUA.OPCIONES_FUNCIONES_EJECUTIVAS == "opciones_funciones_ejecutivas"
        
        # Principio 3: Implicación
        assert PrincipioDUA.OPCIONES_INTERES == "opciones_interes"
        assert PrincipioDUA.OPCIONES_ESFUERZO == "opciones_esfuerzo"
        assert PrincipioDUA.OPCIONES_AUTORREGULACION == "opciones_autorregulacion"
        
        # Test that we have exactly 9 DUA principles (3 per principle)
        assert len(list(PrincipioDUA)) == 9
        
        # Test that all values are strings
        for principio in PrincipioDUA:
            assert isinstance(principio.value, str)
    
    def test_estado_planificacion_values(self):
        """Test EstadoPlanificacion enum values"""
        assert EstadoPlanificacion.BORRADOR == "borrador"
        assert EstadoPlanificacion.EN_REVISION == "en_revision"
        assert EstadoPlanificacion.APROBADA == "aprobada"
        assert EstadoPlanificacion.ARCHIVADA == "archivada"
        assert EstadoPlanificacion.FINALIZADO == "finalizado"
        
        # Test workflow order makes sense
        estados = list(EstadoPlanificacion)
        assert len(estados) == 5
    
    def test_categoria_perfil_values(self):
        """Test CategoriaPerfil enum values (wizard paso 2)"""
        assert CategoriaPerfil.REGULAR == "regular"
        assert CategoriaPerfil.DISCAPACIDAD == "discapacidad"
        assert CategoriaPerfil.APRENDIZAJE_NEURODIVERGENCIA == "aprendizaje_neurodivergencia"
        assert CategoriaPerfil.TALENTO_EXCEPCIONAL == "talento_excepcional"
        assert len(list(CategoriaPerfil)) == 4
    
    def test_tipo_referente_curricular_values(self):
        """Test TipoReferenteCurricular enum values (wizard paso 1)"""
        assert TipoReferenteCurricular.EBC == "ebc"
        assert TipoReferenteCurricular.DBA == "dba"
        assert len(list(TipoReferenteCurricular)) == 2
    
    def test_fase_men_values(self):
        """Test FaseMEN enum values (secuencia didáctica MEN, pasos 3-5)"""
        assert FaseMEN.EXPLORACION == "exploracion"
        assert FaseMEN.ESTRUCTURACION == "estructuracion"
        assert FaseMEN.PRACTICA == "practica"
        assert FaseMEN.TRANSFERENCIA == "transferencia"
        assert FaseMEN.VALORACION == "valoracion"
        assert len(list(FaseMEN)) == 5
    
    def test_formato_accesible_values(self):
        """Test FormatoAccesible enum values (wizard paso 6)"""
        assert FormatoAccesible.VISUAL == "visual"
        assert FormatoAccesible.ALTO_CONTRASTE == "alto_contraste"
        assert FormatoAccesible.TACTIL == "tactil"
        assert FormatoAccesible.AUDITIVO == "auditivo"
        assert FormatoAccesible.SUBTITULADO == "subtitulado"
        assert FormatoAccesible.LECTURA_FACIL == "lectura_facil"
        assert FormatoAccesible.LENGUA_SENAS == "lengua_senas"
        assert FormatoAccesible.AMPLIADO == "ampliado"
        assert len(list(FormatoAccesible)) == 8
    
    def test_tipo_recurso_values(self):
        """Test TipoRecurso enum values"""
        assert TipoRecurso.MATERIAL_FISICO == "material_fisico"
        assert TipoRecurso.RECURSO_DIGITAL == "recurso_digital"
        assert TipoRecurso.HERRAMIENTA_TECNOLOGICA == "herramienta_tecnologica"
        assert TipoRecurso.ESPACIO_FISICO == "espacio_fisico"
        assert TipoRecurso.RECURSO_HUMANO == "recurso_humano"
        
        # Test that all values are strings
        for tipo in TipoRecurso:
            assert isinstance(tipo.value, str)
    
    def test_tipo_evaluacion_values(self):
        """Test TipoEvaluacion enum values"""
        assert TipoEvaluacion.DIAGNOSTICA == "diagnostica"
        assert TipoEvaluacion.FORMATIVA == "formativa"
        assert TipoEvaluacion.SUMATIVA == "sumativa"
        assert TipoEvaluacion.AUTOEVALUACION == "autoevaluacion"
        assert TipoEvaluacion.COEVALUACION == "coevaluacion"
        assert TipoEvaluacion.HETEROEVALUACION == "heteroevaluacion"
        
        # Test that we have both timing-based and actor-based evaluations
        timing_based = [TipoEvaluacion.DIAGNOSTICA, TipoEvaluacion.FORMATIVA, TipoEvaluacion.SUMATIVA]
        actor_based = [TipoEvaluacion.AUTOEVALUACION, TipoEvaluacion.COEVALUACION, TipoEvaluacion.HETEROEVALUACION]
        
        assert len(timing_based) == 3
        assert len(actor_based) == 3
        
        # Test that all values are strings
        for tipo in TipoEvaluacion:
            assert isinstance(tipo.value, str)
    
    def test_enum_string_inheritance(self):
        """Test that all enums inherit from str"""
        # This ensures they can be used directly as strings in JSON serialization
        assert isinstance(TipoEstudiante.REGULAR, str)
        assert isinstance(TipoMomento.INICIO, str)
        assert isinstance(TipoActividad.INDIVIDUAL, str)
        assert isinstance(PrincipioDUA.OPCIONES_PERCEPCION, str)
        assert isinstance(EstadoPlanificacion.BORRADOR, str)
        assert isinstance(TipoRecurso.MATERIAL_FISICO, str)
        assert isinstance(TipoEvaluacion.FORMATIVA, str)
    
    def test_enum_uniqueness(self):
        """Test that all enum values are unique within each enum"""
        # TipoEstudiante
        tipo_estudiante_values = [e.value for e in TipoEstudiante]
        assert len(tipo_estudiante_values) == len(set(tipo_estudiante_values))
        
        # TipoMomento
        tipo_momento_values = [e.value for e in TipoMomento]
        assert len(tipo_momento_values) == len(set(tipo_momento_values))
        
        # TipoActividad
        tipo_actividad_values = [e.value for e in TipoActividad]
        assert len(tipo_actividad_values) == len(set(tipo_actividad_values))
        
        # PrincipioDUA
        principio_dua_values = [e.value for e in PrincipioDUA]
        assert len(principio_dua_values) == len(set(principio_dua_values))
        
        # EstadoPlanificacion
        estado_values = [e.value for e in EstadoPlanificacion]
        assert len(estado_values) == len(set(estado_values))
        
        # TipoRecurso
        tipo_recurso_values = [e.value for e in TipoRecurso]
        assert len(tipo_recurso_values) == len(set(tipo_recurso_values))
        
        # TipoEvaluacion
        tipo_evaluacion_values = [e.value for e in TipoEvaluacion]
        assert len(tipo_evaluacion_values) == len(set(tipo_evaluacion_values))