"""
Tests for the compliance validation service.
"""

import pytest
from datetime import datetime
from typing import List

from app.models.lesson_plan import Planificacion, AdaptacionDUA, Evaluacion, CriterioEvaluacion
from app.models.student import PerfilEstudiante
from app.models.class_moment import MomentoClase
from app.models.activity import Actividad, Adaptacion
from app.models.enums import (
    TipoEstudiante, TipoMomento, TipoActividad, PrincipioDUA,
    EstadoPlanificacion, TipoEvaluacion
)
from app.models.validation import ComplianceLevel, ValidationSeverity
from app.services.validation_service import (
    UDLValidator, Decree1421Validator, EducationalStandardsValidator,
    ComplianceValidationService
)


class TestUDLValidator:
    """Test cases for UDL validation."""
    
    @pytest.fixture
    def udl_validator(self):
        return UDLValidator()
    
    @pytest.fixture
    def basic_planificacion(self):
        """Create a basic lesson plan for testing."""
        return Planificacion(
            titulo="Test Lesson Plan",
            area_conocimiento="Matemáticas",
            grado="3°",
            duracion_minutos=90,
            objetivo_general="Students will identify and classify basic geometric shapes",
            objetivos_especificos=["Specific objective 1"],
            docente_id="test_teacher_id",
            estado=EstadoPlanificacion.BORRADOR
        )
    
    def test_validate_empty_plan(self, udl_validator, basic_planificacion):
        """Test validation of a plan with no UDL principles."""
        result = udl_validator.validate(basic_planificacion)
        
        assert result.compliance_level == ComplianceLevel.NON_COMPLIANT
        assert result.coverage_percentage == 0.0
        assert len(result.covered_principles) == 0
        assert len(result.missing_principles) == len(UDLValidator.ALL_PRINCIPLES)
        assert len(result.issues) > 0
    
    def test_validate_partial_udl_coverage(self, udl_validator, basic_planificacion):
        """Test validation of a plan with partial UDL coverage."""
        # Add some UDL adaptations
        basic_planificacion.adaptaciones_dua = [
            AdaptacionDUA(
                principio=PrincipioDUA.OPCIONES_PERCEPCION,
                descripcion="Visual aids for better perception"
            ),
            AdaptacionDUA(
                principio=PrincipioDUA.OPCIONES_LENGUAJE,
                descripcion="Multiple language options"
            ),
            AdaptacionDUA(
                principio=PrincipioDUA.OPCIONES_INTERES,
                descripcion="Engaging activities"
            )
        ]
        
        result = udl_validator.validate(basic_planificacion)
        
        assert result.compliance_level == ComplianceLevel.NON_COMPLIANT  # Only 3/9 principles
        assert result.coverage_percentage == pytest.approx(33.33, rel=1e-2)
        assert len(result.covered_principles) == 3
        assert len(result.missing_principles) == 6
    
    def test_validate_full_udl_coverage(self, udl_validator, basic_planificacion):
        """Test validation of a plan with full UDL coverage."""
        # Add all UDL principles
        all_principles = list(UDLValidator.ALL_PRINCIPLES)
        basic_planificacion.adaptaciones_dua = [
            AdaptacionDUA(
                principio=principio,
                descripcion=f"Adaptation for {principio.value}"
            )
            for principio in all_principles
        ]
        
        result = udl_validator.validate(basic_planificacion)
        
        assert result.compliance_level == ComplianceLevel.COMPLIANT
        assert result.coverage_percentage == 100.0
        assert len(result.covered_principles) == len(all_principles)
        assert len(result.missing_principles) == 0
    
    def test_validate_udl_in_activities(self, udl_validator, basic_planificacion):
        """Test validation of UDL principles in activities."""
        # Create activities with UDL principles
        # MomentoClase valida coherencia de duraciones (±5 min): la
        # actividad debe durar lo mismo que el momento que la contiene.
        actividad = Actividad(
            nombre="Test Activity",
            descripcion="Test activity description",
            duracion_minutos=60,
            tipo_actividad=TipoActividad.GRUPAL,
            principios_dua=[
                PrincipioDUA.OPCIONES_PERCEPCION,
                PrincipioDUA.OPCIONES_ACCION_FISICA
            ]
        )
        
        momento = MomentoClase(
            tipo=TipoMomento.DESARROLLO,
            duracion_minutos=60,
            actividades=[actividad]
        )
        
        basic_planificacion.momento_desarrollo = momento
        
        result = udl_validator.validate(basic_planificacion)
        
        assert PrincipioDUA.OPCIONES_PERCEPCION in result.covered_principles
        assert PrincipioDUA.OPCIONES_ACCION_FISICA in result.covered_principles
        assert result.coverage_percentage > 0
    
    def test_generate_udl_issues(self, udl_validator, basic_planificacion):
        """Test generation of UDL validation issues."""
        result = udl_validator.validate(basic_planificacion)
        
        # Should have issues for missing principle categories
        issue_codes = [issue.code for issue in result.issues]
        assert "UDL_MISSING_REPRESENTATION" in issue_codes
        assert "UDL_MISSING_ACTION_EXPRESSION" in issue_codes
        assert "UDL_MISSING_ENGAGEMENT" in issue_codes
    
    def test_activities_without_udl_principles(self, udl_validator, basic_planificacion):
        """Test detection of activities without UDL principles."""
        # Create activity without UDL principles
        actividad = Actividad(
            nombre="Activity without UDL",
            descripcion="Test activity description",
            duracion_minutos=30,
            tipo_actividad=TipoActividad.INDIVIDUAL,
            principios_dua=[]  # No UDL principles
        )
        
        momento = MomentoClase(
            tipo=TipoMomento.INICIO,
            duracion_minutos=30,
            actividades=[actividad]
        )
        
        basic_planificacion.momento_inicio = momento
        
        result = udl_validator.validate(basic_planificacion)
        
        # Should have warning about activities without UDL principles
        warning_issues = [issue for issue in result.issues if issue.severity == ValidationSeverity.WARNING]
        assert any("Activities without UDL principles" in issue.message for issue in warning_issues)


class TestDecree1421Validator:
    """Test cases for Decree 1421 validation."""
    
    @pytest.fixture
    def decree_validator(self):
        return Decree1421Validator()
    
    @pytest.fixture
    def basic_planificacion(self):
        """Create a basic lesson plan for testing."""
        return Planificacion(
            titulo="Test Lesson Plan",
            area_conocimiento="Matemáticas",
            grado="3°",
            duracion_minutos=90,
            objetivo_general="Students will identify and classify basic geometric shapes",
            objetivos_especificos=["Specific objective 1"],
            docente_id="test_teacher_id",
            estado=EstadoPlanificacion.BORRADOR
        )
    
    def test_validate_no_special_needs_students(self, decree_validator, basic_planificacion):
        """Test validation when there are no special needs students."""
        # Add regular student profile
        basic_planificacion.perfiles_estudiantes = [
            PerfilEstudiante(
                tipo=TipoEstudiante.REGULAR,
                necesidades_especiales=[],
                adaptaciones_requeridas=[],
                fortalezas=["Good at math"],
                desafios=["Needs more practice"]
            )
        ]
        
        result = decree_validator.validate(basic_planificacion)
        
        # Should be compliant if no special needs students
        assert result.required_adaptations_present == True
    
    def test_validate_special_needs_without_adaptations(self, decree_validator, basic_planificacion):
        """Test validation when special needs students exist but no adaptations."""
        # Add special needs student profile
        basic_planificacion.perfiles_estudiantes = [
            PerfilEstudiante(
                tipo=TipoEstudiante.DISCAPACIDAD_VISUAL,
                necesidades_especiales=["Visual impairment"],
                adaptaciones_requeridas=["Braille materials"],
                fortalezas=["Good auditory skills"],
                desafios=["Visual content access"]
            )
        ]
        
        result = decree_validator.validate(basic_planificacion)
        
        # Should fail because no adaptations provided
        assert result.required_adaptations_present == False
        assert result.compliance_level == ComplianceLevel.NON_COMPLIANT
    
    def test_validate_special_needs_with_adaptations(self, decree_validator, basic_planificacion):
        """Test validation when special needs students have adaptations."""
        # Add special needs student profile
        basic_planificacion.perfiles_estudiantes = [
            PerfilEstudiante(
                tipo=TipoEstudiante.DISCAPACIDAD_VISUAL,
                necesidades_especiales=["Visual impairment"],
                adaptaciones_requeridas=["Braille materials"],
                fortalezas=["Good auditory skills"],
                desafios=["Visual content access"]
            )
        ]
        
        # Add UDL adaptations
        basic_planificacion.adaptaciones_dua = [
            AdaptacionDUA(
                principio=PrincipioDUA.OPCIONES_PERCEPCION,
                descripcion="Braille materials and audio descriptions"
            )
        ]
        
        result = decree_validator.validate(basic_planificacion)
        
        assert result.required_adaptations_present == True
    
    def test_validate_inadequate_student_profiles(self, decree_validator, basic_planificacion):
        """Test validation of inadequate student profiles."""
        # Add incomplete special needs student profile
        basic_planificacion.perfiles_estudiantes = [
            PerfilEstudiante(
                tipo=TipoEstudiante.DISCAPACIDAD_COGNITIVA,
                necesidades_especiales=[],  # Missing information
                adaptaciones_requeridas=[],  # Missing information
                fortalezas=[],
                desafios=[]
            )
        ]
        
        result = decree_validator.validate(basic_planificacion)
        
        assert result.student_profiles_adequate == False
        assert result.compliance_level == ComplianceLevel.NON_COMPLIANT
    
    def test_validate_evaluation_adaptations(self, decree_validator, basic_planificacion):
        """Test validation of evaluation adaptations."""
        # Add special needs student
        basic_planificacion.perfiles_estudiantes = [
            PerfilEstudiante(
                tipo=TipoEstudiante.DISCAPACIDAD_AUDITIVA,
                necesidades_especiales=["Hearing impairment"],
                adaptaciones_requeridas=["Sign language interpreter"],
                fortalezas=["Visual learning"],
                desafios=["Auditory instructions"]
            )
        ]
        
        # Add evaluation without adaptations
        basic_planificacion.evaluacion = Evaluacion(
            tipo=TipoEvaluacion.FORMATIVA,
            criterios=[
                CriterioEvaluacion(
                    descripcion="Understanding of concepts",
                    peso=100.0,
                    indicadores=["Correct answers"]
                )
            ],
            instrumentos=["Written test"],
            adaptaciones_evaluacion=[]  # No adaptations
        )
        
        result = decree_validator.validate(basic_planificacion)
        
        assert result.evaluation_adaptations_present == False
    
    def test_generate_decree_issues(self, decree_validator, basic_planificacion):
        """Test generation of Decree 1421 validation issues."""
        # Create non-compliant scenario
        basic_planificacion.perfiles_estudiantes = [
            PerfilEstudiante(
                tipo=TipoEstudiante.DISCAPACIDAD_MOTORA,
                necesidades_especiales=[],  # Incomplete
                adaptaciones_requeridas=[],  # Incomplete
                fortalezas=[],
                desafios=[]
            )
        ]
        
        result = decree_validator.validate(basic_planificacion)
        
        # Should have multiple issues
        assert len(result.issues) > 0
        issue_codes = [issue.code for issue in result.issues]
        assert "DECREE_1421_MISSING_ADAPTATIONS" in issue_codes
        assert "DECREE_1421_INADEQUATE_PROFILES" in issue_codes


class TestEducationalStandardsValidator:
    """Test cases for educational standards validation."""
    
    @pytest.fixture
    def standards_validator(self):
        return EducationalStandardsValidator()
    
    @pytest.fixture
    def basic_planificacion(self):
        """Create a basic lesson plan for testing."""
        return Planificacion(
            titulo="Test Lesson Plan",
            area_conocimiento="Matemáticas",
            grado="3°",
            duracion_minutos=90,
            objetivo_general="Students will understand basic geometric shapes",
            objetivos_especificos=["Identify triangles", "Classify squares"],
            docente_id="test_teacher_id",
            estado=EstadoPlanificacion.BORRADOR
        )
    
    def test_validate_curriculum_alignment(self, standards_validator, basic_planificacion):
        """Test curriculum alignment validation."""
        result = standards_validator.validate(basic_planificacion)
        
        # Mathematics should be in subject standards
        assert result.curriculum_alignment == True
    
    def test_validate_invalid_subject_area(self, standards_validator, basic_planificacion):
        """Test validation with invalid subject area."""
        basic_planificacion.area_conocimiento = "Invalid Subject"
        
        result = standards_validator.validate(basic_planificacion)
        
        assert result.curriculum_alignment == False
    
    def test_validate_inadequate_objectives(self, standards_validator, basic_planificacion):
        """Test validation of inadequate learning objectives."""
        basic_planificacion.objetivo_general = "Short"  # Too short
        basic_planificacion.objetivos_especificos = []  # Empty
        
        result = standards_validator.validate(basic_planificacion)
        
        assert result.learning_objectives_adequate == False
    
    def test_validate_assessment_methods(self, standards_validator, basic_planificacion):
        """Test validation of assessment methods."""
        # No evaluation
        basic_planificacion.evaluacion = None
        
        result = standards_validator.validate(basic_planificacion)
        
        assert result.assessment_methods_appropriate == False
        
        # Add proper evaluation
        basic_planificacion.evaluacion = Evaluacion(
            tipo=TipoEvaluacion.FORMATIVA,
            criterios=[
                CriterioEvaluacion(
                    descripcion="Understanding of shapes",
                    peso=100.0,
                    indicadores=["Correct identification"]
                )
            ],
            instrumentos=["Observation", "Quiz"]
        )
        
        result = standards_validator.validate(basic_planificacion)
        
        assert result.assessment_methods_appropriate == True
    
    def test_validate_time_allocation(self, standards_validator, basic_planificacion):
        """Test validation of time allocation."""
        # Test unreasonable duration
        basic_planificacion.duracion_minutos = 500  # Too long
        
        result = standards_validator.validate(basic_planificacion)
        
        assert result.time_allocation_reasonable == False
        
        # Test reasonable duration with proper moments
        basic_planificacion.duracion_minutos = 90
        # MomentoClase exige ≥1 actividad y coherencia de duraciones (±5 min)
        basic_planificacion.momento_desarrollo = MomentoClase(
            tipo=TipoMomento.DESARROLLO,
            duracion_minutos=60,  # 66% of total time
            actividades=[
                Actividad(
                    nombre="Main development activity",
                    descripcion="Core learning activity for the lesson",
                    duracion_minutos=60,
                    tipo_actividad=TipoActividad.GRUPAL
                )
            ]
        )
        basic_planificacion.momento_inicio = MomentoClase(
            tipo=TipoMomento.INICIO,
            duracion_minutos=15,
            actividades=[
                Actividad(
                    nombre="Opening activity",
                    descripcion="Warm-up and objectives presentation",
                    duracion_minutos=15,
                    tipo_actividad=TipoActividad.PLENARIA
                )
            ]
        )
        basic_planificacion.momento_cierre = MomentoClase(
            tipo=TipoMomento.CIERRE,
            duracion_minutos=15,
            actividades=[
                Actividad(
                    nombre="Closing activity",
                    descripcion="Summary and reflection about the lesson",
                    duracion_minutos=15,
                    tipo_actividad=TipoActividad.PLENARIA
                )
            ]
        )
        
        result = standards_validator.validate(basic_planificacion)
        
        assert result.time_allocation_reasonable == True


class TestComplianceValidationService:
    """Test cases for the main compliance validation service."""
    
    @pytest.fixture
    def validation_service(self):
        return ComplianceValidationService()
    
    @pytest.fixture
    def complete_planificacion(self):
        """Create a complete lesson plan for testing."""
        planificacion = Planificacion(
            titulo="Complete Lesson Plan",
            area_conocimiento="Matemáticas",
            grado="3°",
            duracion_minutos=90,
            objetivo_general="Students will understand and apply geometric concepts",
            objetivos_especificos=["Identify basic shapes", "Calculate areas"],
            docente_id="test_teacher_id",
            estado=EstadoPlanificacion.BORRADOR
        )
        
        # Add student profiles
        planificacion.perfiles_estudiantes = [
            PerfilEstudiante(
                tipo=TipoEstudiante.REGULAR,
                necesidades_especiales=[],
                adaptaciones_requeridas=[],
                fortalezas=["Good at visual learning"],
                desafios=["Needs practice with calculations"]
            ),
            PerfilEstudiante(
                tipo=TipoEstudiante.DISCAPACIDAD_VISUAL,
                necesidades_especiales=["Visual impairment"],
                adaptaciones_requeridas=["Tactile materials"],
                fortalezas=["Excellent auditory skills"],
                desafios=["Visual content access"]
            )
        ]
        
        # Add UDL adaptations
        planificacion.adaptaciones_dua = [
            AdaptacionDUA(
                principio=PrincipioDUA.OPCIONES_PERCEPCION,
                descripcion="Tactile geometric shapes"
            ),
            AdaptacionDUA(
                principio=PrincipioDUA.OPCIONES_LENGUAJE,
                descripcion="Audio descriptions"
            ),
            AdaptacionDUA(
                principio=PrincipioDUA.OPCIONES_INTERES,
                descripcion="Interactive games"
            )
        ]
        
        # Add evaluation
        planificacion.evaluacion = Evaluacion(
            tipo=TipoEvaluacion.FORMATIVA,
            criterios=[
                CriterioEvaluacion(
                    descripcion="Shape identification",
                    peso=50.0,
                    indicadores=["Correct naming"]
                ),
                CriterioEvaluacion(
                    descripcion="Area calculation",
                    peso=50.0,
                    indicadores=["Correct formulas"]
                )
            ],
            instrumentos=["Practical test", "Oral assessment"],
            adaptaciones_evaluacion=["Tactile materials for visually impaired"]
        )
        
        # Add class moments
        planificacion.momento_inicio = MomentoClase(
            tipo=TipoMomento.INICIO,
            duracion_minutos=15,
            actividades=[
                Actividad(
                    nombre="Shape exploration",
                    descripcion="Explore different shapes",
                    duracion_minutos=15,
                    tipo_actividad=TipoActividad.GRUPAL,
                    principios_dua=[PrincipioDUA.OPCIONES_PERCEPCION]
                )
            ]
        )
        
        planificacion.momento_desarrollo = MomentoClase(
            tipo=TipoMomento.DESARROLLO,
            duracion_minutos=60,
            actividades=[
                Actividad(
                    nombre="Area calculation",
                    descripcion="Calculate areas of shapes",
                    duracion_minutos=60,
                    tipo_actividad=TipoActividad.INDIVIDUAL,
                    principios_dua=[PrincipioDUA.OPCIONES_ACCION_FISICA]
                )
            ]
        )
        
        planificacion.momento_cierre = MomentoClase(
            tipo=TipoMomento.CIERRE,
            duracion_minutos=15,
            actividades=[
                Actividad(
                    nombre="Summary discussion",
                    descripcion="Discuss what was learned",
                    duracion_minutos=15,
                    tipo_actividad=TipoActividad.PLENARIA,
                    principios_dua=[PrincipioDUA.OPCIONES_EXPRESION]
                )
            ]
        )
        
        return planificacion
    
    def test_validate_compliance_complete(self, validation_service, complete_planificacion):
        """Test comprehensive compliance validation."""
        report = validation_service.validate_compliance(complete_planificacion)
        
        assert report is not None
        assert report.planificacion_id == str(complete_planificacion.id)
        assert report.overall_compliance in [ComplianceLevel.COMPLIANT, ComplianceLevel.PARTIALLY_COMPLIANT]
        assert 0 <= report.compliance_score <= 100
        
        # Check individual validation results
        assert report.udl_validation is not None
        assert report.decree_1421_validation is not None
        assert report.educational_standards_validation is not None
        
        # Check summary information
        assert report.total_issues >= 0
        assert report.critical_issues >= 0
        assert report.warnings >= 0
        
        # Check visual indicators
        assert "udl_coverage" in report.visual_indicators
        assert "decree_1421" in report.visual_indicators
        assert "educational_standards" in report.visual_indicators
    
    def test_calculate_overall_compliance(self, validation_service, complete_planificacion):
        """Test overall compliance calculation."""
        report = validation_service.validate_compliance(complete_planificacion)
        
        # Compliance score should be weighted average
        assert isinstance(report.compliance_score, float)
        assert 0 <= report.compliance_score <= 100
        
        # Overall compliance should match score ranges
        if report.compliance_score >= 80:
            assert report.overall_compliance == ComplianceLevel.COMPLIANT
        elif report.compliance_score >= 60:
            assert report.overall_compliance == ComplianceLevel.PARTIALLY_COMPLIANT
        else:
            assert report.overall_compliance == ComplianceLevel.NON_COMPLIANT
    
    def test_generate_action_items(self, validation_service, complete_planificacion):
        """Test generation of action items."""
        report = validation_service.validate_compliance(complete_planificacion)
        
        # Should have action items if there are critical issues
        if report.critical_issues > 0:
            assert len(report.required_actions) > 0
        
        # Should have suggestions
        assert isinstance(report.suggested_improvements, list)
    
    def test_visual_indicators_structure(self, validation_service, complete_planificacion):
        """Test structure of visual indicators."""
        report = validation_service.validate_compliance(complete_planificacion)
        
        indicators = report.visual_indicators
        
        # Check UDL indicators
        assert "udl_coverage" in indicators
        udl_indicators = indicators["udl_coverage"]
        assert "percentage" in udl_indicators
        assert "status" in udl_indicators
        assert "covered_principles" in udl_indicators
        assert "total_principles" in udl_indicators
        
        # Check Decree 1421 indicators
        assert "decree_1421" in indicators
        decree_indicators = indicators["decree_1421"]
        assert "status" in decree_indicators
        assert "checks_passed" in decree_indicators
        assert "total_checks" in decree_indicators
        
        # Check educational standards indicators
        assert "educational_standards" in indicators
        standards_indicators = indicators["educational_standards"]
        assert "status" in standards_indicators
        assert "checks_passed" in standards_indicators
        assert "total_checks" in standards_indicators