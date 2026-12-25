"""
Compliance validation service for lesson plans.
"""

from typing import List, Dict, Set, Optional
import logging
from datetime import datetime

from ..models.lesson_plan import Planificacion
from ..models.validation import (
    ComplianceReport, UDLValidationResult, Decree1421ValidationResult,
    EducationalStandardsValidationResult, ValidationIssue, ComplianceLevel,
    ValidationSeverity
)
from ..models.enums import PrincipioDUA, TipoEstudiante

logger = logging.getLogger(__name__)


class UDLValidator:
    """Validator for Universal Design for Learning principles."""
    
    # Minimum coverage thresholds
    MIN_COVERAGE_COMPLIANT = 80.0
    MIN_COVERAGE_PARTIAL = 60.0
    
    # Required principles for each category
    REPRESENTATION_PRINCIPLES = {
        PrincipioDUA.OPCIONES_PERCEPCION,
        PrincipioDUA.OPCIONES_LENGUAJE,
        PrincipioDUA.OPCIONES_COMPRENSION
    }
    
    ACTION_EXPRESSION_PRINCIPLES = {
        PrincipioDUA.OPCIONES_ACCION_FISICA,
        PrincipioDUA.OPCIONES_EXPRESION,
        PrincipioDUA.OPCIONES_FUNCIONES_EJECUTIVAS
    }
    
    ENGAGEMENT_PRINCIPLES = {
        PrincipioDUA.OPCIONES_INTERES,
        PrincipioDUA.OPCIONES_ESFUERZO,
        PrincipioDUA.OPCIONES_AUTORREGULACION
    }
    
    ALL_PRINCIPLES = REPRESENTATION_PRINCIPLES | ACTION_EXPRESSION_PRINCIPLES | ENGAGEMENT_PRINCIPLES
    
    def validate(self, planificacion: Planificacion) -> UDLValidationResult:
        """Validate UDL principle coverage in a lesson plan."""
        logger.info(f"Starting UDL validation for plan {planificacion.id}")
        
        # Collect all UDL principles used in the lesson plan
        covered_principles = self._collect_covered_principles(planificacion)
        missing_principles = list(self.ALL_PRINCIPLES - covered_principles)
        
        # Calculate coverage percentage
        coverage_percentage = (len(covered_principles) / len(self.ALL_PRINCIPLES)) * 100
        
        # Determine compliance level
        compliance_level = self._determine_compliance_level(coverage_percentage)
        
        # Analyze principle distribution
        principle_distribution = self._analyze_principle_distribution(planificacion)
        
        # Generate validation issues
        issues = self._generate_udl_issues(planificacion, covered_principles, missing_principles)
        
        # Generate recommendations
        recommendations = self._generate_udl_recommendations(missing_principles, principle_distribution)
        
        return UDLValidationResult(
            compliance_level=compliance_level,
            coverage_percentage=coverage_percentage,
            covered_principles=list(covered_principles),
            missing_principles=missing_principles,
            principle_distribution=principle_distribution,
            issues=issues,
            recommendations=recommendations
        )
    
    def _collect_covered_principles(self, planificacion: Planificacion) -> Set[PrincipioDUA]:
        """Collect all UDL principles covered in the lesson plan."""
        covered = set()
        
        # Check adaptaciones_dua
        for adaptacion in planificacion.adaptaciones_dua:
            covered.add(adaptacion.principio)
        
        # Check activities in all moments
        for momento in [planificacion.momento_inicio, planificacion.momento_desarrollo, planificacion.momento_cierre]:
            if momento:
                for actividad in momento.actividades:
                    covered.update(actividad.principios_dua)
        
        return covered
    
    def _determine_compliance_level(self, coverage_percentage: float) -> ComplianceLevel:
        """Determine compliance level based on coverage percentage."""
        if coverage_percentage >= self.MIN_COVERAGE_COMPLIANT:
            return ComplianceLevel.COMPLIANT
        elif coverage_percentage >= self.MIN_COVERAGE_PARTIAL:
            return ComplianceLevel.PARTIALLY_COMPLIANT
        else:
            return ComplianceLevel.NON_COMPLIANT
    
    def _analyze_principle_distribution(self, planificacion: Planificacion) -> Dict[str, int]:
        """Analyze how UDL principles are distributed across activities."""
        distribution = {
            "representation": 0,
            "action_expression": 0,
            "engagement": 0,
            "total_activities": 0
        }
        
        # Count activities and principle usage
        for momento in [planificacion.momento_inicio, planificacion.momento_desarrollo, planificacion.momento_cierre]:
            if momento:
                for actividad in momento.actividades:
                    distribution["total_activities"] += 1
                    
                    for principio in actividad.principios_dua:
                        if principio in self.REPRESENTATION_PRINCIPLES:
                            distribution["representation"] += 1
                        elif principio in self.ACTION_EXPRESSION_PRINCIPLES:
                            distribution["action_expression"] += 1
                        elif principio in self.ENGAGEMENT_PRINCIPLES:
                            distribution["engagement"] += 1
        
        return distribution
    
    def _generate_udl_issues(self, planificacion: Planificacion, covered: Set[PrincipioDUA], missing: List[PrincipioDUA]) -> List[ValidationIssue]:
        """Generate validation issues for UDL compliance."""
        issues = []
        
        # Check for missing principle categories
        missing_representation = self.REPRESENTATION_PRINCIPLES - covered
        missing_action = self.ACTION_EXPRESSION_PRINCIPLES - covered
        missing_engagement = self.ENGAGEMENT_PRINCIPLES - covered
        
        if missing_representation:
            issues.append(ValidationIssue(
                code="UDL_MISSING_REPRESENTATION",
                message=f"Missing representation principles: {', '.join(missing_representation)}",
                severity=ValidationSeverity.ERROR,
                field="adaptaciones_dua",
                suggestion="Add activities or adaptations that provide multiple means of representation"
            ))
        
        if missing_action:
            issues.append(ValidationIssue(
                code="UDL_MISSING_ACTION_EXPRESSION",
                message=f"Missing action/expression principles: {', '.join(missing_action)}",
                severity=ValidationSeverity.ERROR,
                field="adaptaciones_dua",
                suggestion="Add activities that provide multiple means of action and expression"
            ))
        
        if missing_engagement:
            issues.append(ValidationIssue(
                code="UDL_MISSING_ENGAGEMENT",
                message=f"Missing engagement principles: {', '.join(missing_engagement)}",
                severity=ValidationSeverity.ERROR,
                field="adaptaciones_dua",
                suggestion="Add activities that provide multiple means of engagement"
            ))
        
        # Check for activities without UDL principles
        activities_without_udl = []
        for momento in [planificacion.momento_inicio, planificacion.momento_desarrollo, planificacion.momento_cierre]:
            if momento:
                for actividad in momento.actividades:
                    if not actividad.principios_dua:
                        activities_without_udl.append(actividad.nombre)
        
        if activities_without_udl:
            issues.append(ValidationIssue(
                code="UDL_ACTIVITIES_WITHOUT_PRINCIPLES",
                message=f"Activities without UDL principles: {', '.join(activities_without_udl)}",
                severity=ValidationSeverity.WARNING,
                suggestion="Assign UDL principles to all activities"
            ))
        
        return issues
    
    def _generate_udl_recommendations(self, missing_principles: List[PrincipioDUA], distribution: Dict[str, int]) -> List[str]:
        """Generate recommendations for UDL improvement."""
        recommendations = []
        
        if missing_principles:
            recommendations.append(f"Consider adding the following UDL principles: {', '.join(missing_principles)}")
        
        if distribution["total_activities"] > 0:
            if distribution["representation"] / distribution["total_activities"] < 0.5:
                recommendations.append("Increase representation options across activities")
            
            if distribution["action_expression"] / distribution["total_activities"] < 0.5:
                recommendations.append("Provide more options for action and expression")
            
            if distribution["engagement"] / distribution["total_activities"] < 0.5:
                recommendations.append("Enhance student engagement strategies")
        
        return recommendations


class Decree1421Validator:
    """Validator for Colombian Decree 1421 compliance."""
    
    def validate(self, planificacion: Planificacion) -> Decree1421ValidationResult:
        """Validate Decree 1421 compliance."""
        logger.info(f"Starting Decree 1421 validation for plan {planificacion.id}")
        
        # Check required components
        required_adaptations_present = self._check_required_adaptations(planificacion)
        student_profiles_adequate = self._check_student_profiles(planificacion)
        evaluation_adaptations_present = self._check_evaluation_adaptations(planificacion)
        accessibility_measures = self._check_accessibility_measures(planificacion)
        
        # Determine overall compliance
        compliance_checks = [
            required_adaptations_present,
            student_profiles_adequate,
            evaluation_adaptations_present,
            accessibility_measures
        ]
        
        compliance_level = self._determine_decree_compliance(compliance_checks)
        
        # Generate issues and recommendations
        issues = self._generate_decree_issues(planificacion, {
            "adaptations": required_adaptations_present,
            "profiles": student_profiles_adequate,
            "evaluation": evaluation_adaptations_present,
            "accessibility": accessibility_measures
        })

        # Cruza las barreras declaradas (paso 2 del wizard) contra los ajustes
        # y adaptaciones del plan (pasos 3-6). Genera avisos (WARNING) sin
        # alterar el nivel de cumplimiento calculado arriba.
        barreras_issues = self._check_barreras_addressed(planificacion)
        issues.extend(barreras_issues)

        recommendations = self._generate_decree_recommendations(compliance_checks)

        if barreras_issues:
            recommendations.append(
                "Revise las barreras declaradas en los perfiles y asegúrese de que "
                "cada una cuente con ajustes razonables o adaptaciones asociadas"
            )

        return Decree1421ValidationResult(
            compliance_level=compliance_level,
            required_adaptations_present=required_adaptations_present,
            student_profiles_adequate=student_profiles_adequate,
            evaluation_adaptations_present=evaluation_adaptations_present,
            accessibility_measures=accessibility_measures,
            issues=issues,
            recommendations=recommendations
        )
    
    def _check_required_adaptations(self, planificacion: Planificacion) -> bool:
        """Check if required adaptations are present for students with disabilities."""
        # Check if there are students with special needs
        special_needs_students = [
            p for p in planificacion.perfiles_estudiantes
            if p.tipo in [
                TipoEstudiante.NECESIDADES_ESPECIALES,
                TipoEstudiante.DISCAPACIDAD_VISUAL,
                TipoEstudiante.DISCAPACIDAD_AUDITIVA,
                TipoEstudiante.DISCAPACIDAD_MOTORA,
                TipoEstudiante.DISCAPACIDAD_COGNITIVA
            ]
        ]
        
        if not special_needs_students:
            return True  # No special needs students, so no adaptations required
        
        # Check if adaptations are provided
        return len(planificacion.adaptaciones_dua) > 0
    
    def _check_student_profiles(self, planificacion: Planificacion) -> bool:
        """Check if student profiles are adequately defined."""
        if not planificacion.perfiles_estudiantes:
            return False
        
        # Check if profiles have adequate information
        for perfil in planificacion.perfiles_estudiantes:
            if perfil.tipo in [
                TipoEstudiante.NECESIDADES_ESPECIALES,
                TipoEstudiante.DISCAPACIDAD_VISUAL,
                TipoEstudiante.DISCAPACIDAD_AUDITIVA,
                TipoEstudiante.DISCAPACIDAD_MOTORA,
                TipoEstudiante.DISCAPACIDAD_COGNITIVA
            ]:
                if not perfil.necesidades_especiales or not perfil.adaptaciones_requeridas:
                    return False
        
        return True
    
    def _check_evaluation_adaptations(self, planificacion: Planificacion) -> bool:
        """Check if evaluation adaptations are present."""
        if not planificacion.evaluacion:
            return False
        
        # Check if there are students with special needs
        special_needs_students = [
            p for p in planificacion.perfiles_estudiantes
            if p.tipo in [
                TipoEstudiante.NECESIDADES_ESPECIALES,
                TipoEstudiante.DISCAPACIDAD_VISUAL,
                TipoEstudiante.DISCAPACIDAD_AUDITIVA,
                TipoEstudiante.DISCAPACIDAD_MOTORA,
                TipoEstudiante.DISCAPACIDAD_COGNITIVA
            ]
        ]
        
        if special_needs_students:
            return len(planificacion.evaluacion.adaptaciones_evaluacion) > 0
        
        return True
    
    def _check_accessibility_measures(self, planificacion: Planificacion) -> bool:
        """Check if accessibility measures are implemented."""
        # Check for accessibility in activities
        accessibility_found = False
        
        for momento in [planificacion.momento_inicio, planificacion.momento_desarrollo, planificacion.momento_cierre]:
            if momento:
                for actividad in momento.actividades:
                    if actividad.adaptaciones:
                        accessibility_found = True
                        break
                if accessibility_found:
                    break
        
        return accessibility_found or len(planificacion.adaptaciones_dua) > 0
    
    def _check_barreras_addressed(self, planificacion: Planificacion) -> List[ValidationIssue]:
        """
        Cruza las barreras declaradas en los perfiles de estudiantes (paso 2)
        contra los mecanismos de apoyo del plan (pasos 3-6).

        Las barreras de un perfil se consideran atendidas si el plan incluye
        alguno de estos mecanismos: ajustes específicos en cualquier momento,
        adaptaciones DUA a nivel de planificación, o adaptaciones en cualquier
        actividad. Si hay barreras declaradas pero ningún mecanismo de apoyo en
        todo el plan, se genera un aviso (WARNING) por perfil. Este cruce no
        modifica el nivel de cumplimiento del Decreto 1421.
        """
        momentos = [
            planificacion.momento_inicio,
            planificacion.momento_desarrollo,
            planificacion.momento_cierre
        ]
        momentos_validos = [m for m in momentos if m is not None]

        hay_ajustes_momentos = any(m.ajustes_especificos for m in momentos_validos)
        hay_adaptaciones_actividades = any(
            act.adaptaciones for m in momentos_validos for act in m.actividades
        )
        hay_mecanismo_apoyo = (
            hay_ajustes_momentos
            or len(planificacion.adaptaciones_dua) > 0
            or hay_adaptaciones_actividades
        )

        if hay_mecanismo_apoyo:
            return []

        issues = []
        for perfil in planificacion.perfiles_estudiantes:
            if perfil.barreras:
                issues.append(ValidationIssue(
                    code="DECREE_1421_BARRERAS_UNADDRESSED",
                    message=(
                        f"Barreras declaradas en un perfil de categoría "
                        f"{perfil.categoria.value} sin ajustes ni adaptaciones que las atiendan"
                    ),
                    severity=ValidationSeverity.WARNING,
                    field="perfiles_estudiantes.barreras",
                    suggestion=(
                        "Agregue ajustes razonables al perfil, o ajustes específicos / "
                        "adaptaciones en los momentos y actividades"
                    )
                ))
        return issues
    
    def _determine_decree_compliance(self, checks: List[bool]) -> ComplianceLevel:
        """Determine Decree 1421 compliance level."""
        passed_checks = sum(checks)
        total_checks = len(checks)
        
        if passed_checks == total_checks:
            return ComplianceLevel.COMPLIANT
        elif passed_checks >= total_checks * 0.75:
            return ComplianceLevel.PARTIALLY_COMPLIANT
        else:
            return ComplianceLevel.NON_COMPLIANT
    
    def _generate_decree_issues(self, planificacion: Planificacion, checks: Dict[str, bool]) -> List[ValidationIssue]:
        """Generate Decree 1421 validation issues."""
        issues = []
        
        if not checks["adaptations"]:
            issues.append(ValidationIssue(
                code="DECREE_1421_MISSING_ADAPTATIONS",
                message="Required adaptations for students with disabilities are missing",
                severity=ValidationSeverity.ERROR,
                field="adaptaciones_dua",
                suggestion="Add specific adaptations for students with special needs"
            ))
        
        if not checks["profiles"]:
            issues.append(ValidationIssue(
                code="DECREE_1421_INADEQUATE_PROFILES",
                message="Student profiles lack adequate information about special needs",
                severity=ValidationSeverity.ERROR,
                field="perfiles_estudiantes",
                suggestion="Complete student profiles with detailed special needs information"
            ))
        
        if not checks["evaluation"]:
            issues.append(ValidationIssue(
                code="DECREE_1421_MISSING_EVAL_ADAPTATIONS",
                message="Evaluation adaptations for students with disabilities are missing",
                severity=ValidationSeverity.ERROR,
                field="evaluacion",
                suggestion="Add evaluation adaptations for students with special needs"
            ))
        
        if not checks["accessibility"]:
            issues.append(ValidationIssue(
                code="DECREE_1421_MISSING_ACCESSIBILITY",
                message="Accessibility measures are not adequately implemented",
                severity=ValidationSeverity.WARNING,
                field="adaptaciones_dua",
                suggestion="Implement accessibility measures in activities and resources"
            ))
        
        return issues
    
    def _generate_decree_recommendations(self, checks: List[bool]) -> List[str]:
        """Generate Decree 1421 recommendations."""
        recommendations = []
        
        if not all(checks):
            recommendations.append("Review Decree 1421 requirements for inclusive education")
            recommendations.append("Consult with special education specialists")
            recommendations.append("Ensure all students with disabilities have appropriate accommodations")
        
        return recommendations


class EducationalStandardsValidator:
    """Validator for Colombian educational standards."""
    
    # Subject area standards (simplified for demo)
    SUBJECT_STANDARDS = {
        "Matemáticas": ["Pensamiento numérico", "Pensamiento espacial", "Pensamiento métrico"],
        "Ciencias": ["Entorno vivo", "Entorno físico", "Ciencia y tecnología"],
        "Lenguaje": ["Producción textual", "Comprensión textual", "Literatura"],
        "Sociales": ["Relaciones espaciales", "Relaciones temporales", "Relaciones éticas"]
    }
    
    def validate(self, planificacion: Planificacion) -> EducationalStandardsValidationResult:
        """Validate educational standards compliance."""
        logger.info(f"Starting educational standards validation for plan {planificacion.id}")
        
        curriculum_alignment = self._check_curriculum_alignment(planificacion)
        learning_objectives_adequate = self._check_learning_objectives(planificacion)
        assessment_methods_appropriate = self._check_assessment_methods(planificacion)
        time_allocation_reasonable = self._check_time_allocation(planificacion)
        
        compliance_checks = [
            curriculum_alignment,
            learning_objectives_adequate,
            assessment_methods_appropriate,
            time_allocation_reasonable
        ]
        
        compliance_level = self._determine_standards_compliance(compliance_checks)
        
        issues = self._generate_standards_issues(planificacion, {
            "curriculum": curriculum_alignment,
            "objectives": learning_objectives_adequate,
            "assessment": assessment_methods_appropriate,
            "time": time_allocation_reasonable
        })
        
        recommendations = self._generate_standards_recommendations(compliance_checks)
        
        return EducationalStandardsValidationResult(
            compliance_level=compliance_level,
            curriculum_alignment=curriculum_alignment,
            learning_objectives_adequate=learning_objectives_adequate,
            assessment_methods_appropriate=assessment_methods_appropriate,
            time_allocation_reasonable=time_allocation_reasonable,
            issues=issues,
            recommendations=recommendations
        )
    
    def _check_curriculum_alignment(self, planificacion: Planificacion) -> bool:
        """Check if content aligns with curriculum standards."""
        # Simplified check - in real implementation, this would be more sophisticated
        return planificacion.area_conocimiento in self.SUBJECT_STANDARDS
    
    def _check_learning_objectives(self, planificacion: Planificacion) -> bool:
        """Check if learning objectives are adequate."""
        if not planificacion.objetivo_general or len(planificacion.objetivo_general) < 20:
            return False
        
        if not planificacion.objetivos_especificos or len(planificacion.objetivos_especificos) < 1:
            return False
        
        return True
    
    def _check_assessment_methods(self, planificacion: Planificacion) -> bool:
        """Check if assessment methods are appropriate."""
        if not planificacion.evaluacion:
            return False
        
        return len(planificacion.evaluacion.criterios) > 0 and len(planificacion.evaluacion.instrumentos) > 0
    
    def _check_time_allocation(self, planificacion: Planificacion) -> bool:
        """Check if time allocation is reasonable."""
        # Check if duration is within reasonable bounds
        if planificacion.duracion_minutos < 30 or planificacion.duracion_minutos > 300:
            return False
        
        # Check if moments have reasonable distribution
        momentos = [planificacion.momento_inicio, planificacion.momento_desarrollo, planificacion.momento_cierre]
        momentos_validos = [m for m in momentos if m is not None]
        
        if not momentos_validos:
            return False
        
        # Development moment should be the longest
        if planificacion.momento_desarrollo:
            desarrollo_duration = planificacion.momento_desarrollo.duracion_minutos
            total_duration = sum(m.duracion_minutos for m in momentos_validos)
            
            # Development should be at least 50% of total time
            return desarrollo_duration >= total_duration * 0.5
        
        return True
    
    def _determine_standards_compliance(self, checks: List[bool]) -> ComplianceLevel:
        """Determine educational standards compliance level."""
        passed_checks = sum(checks)
        total_checks = len(checks)
        
        if passed_checks == total_checks:
            return ComplianceLevel.COMPLIANT
        elif passed_checks >= total_checks * 0.75:
            return ComplianceLevel.PARTIALLY_COMPLIANT
        else:
            return ComplianceLevel.NON_COMPLIANT
    
    def _generate_standards_issues(self, planificacion: Planificacion, checks: Dict[str, bool]) -> List[ValidationIssue]:
        """Generate educational standards validation issues."""
        issues = []
        
        if not checks["curriculum"]:
            issues.append(ValidationIssue(
                code="STANDARDS_CURRICULUM_MISALIGNMENT",
                message="Content does not align with curriculum standards",
                severity=ValidationSeverity.ERROR,
                field="area_conocimiento",
                suggestion="Ensure content aligns with official curriculum standards"
            ))
        
        if not checks["objectives"]:
            issues.append(ValidationIssue(
                code="STANDARDS_INADEQUATE_OBJECTIVES",
                message="Learning objectives are inadequate or missing",
                severity=ValidationSeverity.ERROR,
                field="objetivos_especificos",
                suggestion="Define clear, measurable learning objectives"
            ))
        
        if not checks["assessment"]:
            issues.append(ValidationIssue(
                code="STANDARDS_INAPPROPRIATE_ASSESSMENT",
                message="Assessment methods are inappropriate or missing",
                severity=ValidationSeverity.ERROR,
                field="evaluacion",
                suggestion="Define appropriate assessment criteria and instruments"
            ))
        
        if not checks["time"]:
            issues.append(ValidationIssue(
                code="STANDARDS_UNREASONABLE_TIME",
                message="Time allocation is unreasonable",
                severity=ValidationSeverity.WARNING,
                field="duracion_minutos",
                suggestion="Adjust time allocation to be more realistic"
            ))
        
        return issues
    
    def _generate_standards_recommendations(self, checks: List[bool]) -> List[str]:
        """Generate educational standards recommendations."""
        recommendations = []
        
        if not all(checks):
            recommendations.append("Review Colombian educational standards for your subject area")
            recommendations.append("Align learning objectives with curriculum requirements")
            recommendations.append("Use appropriate assessment methods for the grade level")
        
        return recommendations


class ComplianceValidationService:
    """Main service for compliance validation."""
    
    def __init__(self):
        self.udl_validator = UDLValidator()
        self.decree_validator = Decree1421Validator()
        self.standards_validator = EducationalStandardsValidator()
    
    def validate_compliance(self, planificacion: Planificacion) -> ComplianceReport:
        """Perform comprehensive compliance validation."""
        logger.info(f"Starting comprehensive validation for plan {planificacion.id}")
        
        start_time = datetime.utcnow()
        
        # Perform individual validations
        udl_result = self.udl_validator.validate(planificacion)
        decree_result = self.decree_validator.validate(planificacion)
        standards_result = self.standards_validator.validate(planificacion)
        
        # Calculate overall compliance
        overall_compliance, compliance_score = self._calculate_overall_compliance(
            udl_result, decree_result, standards_result
        )
        
        # Count issues
        all_issues = udl_result.issues + decree_result.issues + standards_result.issues
        total_issues = len(all_issues)
        critical_issues = len([i for i in all_issues if i.severity == ValidationSeverity.ERROR])
        warnings = len([i for i in all_issues if i.severity == ValidationSeverity.WARNING])
        
        # Generate action items
        required_actions = self._generate_required_actions(udl_result, decree_result, standards_result)
        suggested_improvements = self._generate_suggested_improvements(udl_result, decree_result, standards_result)
        
        # Generate visual indicators
        visual_indicators = self._generate_visual_indicators(udl_result, decree_result, standards_result)
        
        end_time = datetime.utcnow()
        processing_time = (end_time - start_time).total_seconds() * 1000
        
        logger.info(f"Validation completed in {processing_time:.2f}ms with {total_issues} issues")
        
        return ComplianceReport(
            planificacion_id=str(planificacion.id),
            validation_timestamp=end_time,
            overall_compliance=overall_compliance,
            compliance_score=compliance_score,
            udl_validation=udl_result,
            decree_1421_validation=decree_result,
            educational_standards_validation=standards_result,
            total_issues=total_issues,
            critical_issues=critical_issues,
            warnings=warnings,
            required_actions=required_actions,
            suggested_improvements=suggested_improvements,
            visual_indicators=visual_indicators
        )
    
    def _calculate_overall_compliance(
        self,
        udl_result: UDLValidationResult,
        decree_result: Decree1421ValidationResult,
        standards_result: EducationalStandardsValidationResult
    ) -> tuple[ComplianceLevel, float]:
        """Calculate overall compliance level and score."""
        # Weight the different validation types
        weights = {"udl": 0.4, "decree": 0.3, "standards": 0.3}
        
        # Convert compliance levels to scores
        compliance_scores = {
            ComplianceLevel.COMPLIANT: 100,
            ComplianceLevel.PARTIALLY_COMPLIANT: 60,
            ComplianceLevel.NON_COMPLIANT: 20
        }
        
        udl_score = udl_result.coverage_percentage
        decree_score = compliance_scores[decree_result.compliance_level]
        standards_score = compliance_scores[standards_result.compliance_level]
        
        # Calculate weighted average
        overall_score = (
            udl_score * weights["udl"] +
            decree_score * weights["decree"] +
            standards_score * weights["standards"]
        )
        
        # Determine overall compliance level
        if overall_score >= 80:
            overall_compliance = ComplianceLevel.COMPLIANT
        elif overall_score >= 60:
            overall_compliance = ComplianceLevel.PARTIALLY_COMPLIANT
        else:
            overall_compliance = ComplianceLevel.NON_COMPLIANT
        
        return overall_compliance, overall_score
    
    def _generate_required_actions(
        self,
        udl_result: UDLValidationResult,
        decree_result: Decree1421ValidationResult,
        standards_result: EducationalStandardsValidationResult
    ) -> List[str]:
        """Generate required actions based on critical issues."""
        actions = []
        
        # Add actions for critical UDL issues
        critical_udl_issues = [i for i in udl_result.issues if i.severity == ValidationSeverity.ERROR]
        for issue in critical_udl_issues:
            if issue.suggestion:
                actions.append(issue.suggestion)
        
        # Add actions for critical Decree 1421 issues
        critical_decree_issues = [i for i in decree_result.issues if i.severity == ValidationSeverity.ERROR]
        for issue in critical_decree_issues:
            if issue.suggestion:
                actions.append(issue.suggestion)
        
        # Add actions for critical standards issues
        critical_standards_issues = [i for i in standards_result.issues if i.severity == ValidationSeverity.ERROR]
        for issue in critical_standards_issues:
            if issue.suggestion:
                actions.append(issue.suggestion)
        
        return list(set(actions))  # Remove duplicates
    
    def _generate_suggested_improvements(
        self,
        udl_result: UDLValidationResult,
        decree_result: Decree1421ValidationResult,
        standards_result: EducationalStandardsValidationResult
    ) -> List[str]:
        """Generate suggested improvements."""
        improvements = []
        
        improvements.extend(udl_result.recommendations)
        improvements.extend(decree_result.recommendations)
        improvements.extend(standards_result.recommendations)
        
        return list(set(improvements))  # Remove duplicates
    
    def _generate_visual_indicators(
        self,
        udl_result: UDLValidationResult,
        decree_result: Decree1421ValidationResult,
        standards_result: EducationalStandardsValidationResult
    ) -> Dict[str, any]:
        """Generate data for visual compliance indicators."""
        return {
            "udl_coverage": {
                "percentage": udl_result.coverage_percentage,
                "status": udl_result.compliance_level.value,
                "covered_principles": len(udl_result.covered_principles),
                "total_principles": len(UDLValidator.ALL_PRINCIPLES)
            },
            "decree_1421": {
                "status": decree_result.compliance_level.value,
                "checks_passed": sum([
                    decree_result.required_adaptations_present,
                    decree_result.student_profiles_adequate,
                    decree_result.evaluation_adaptations_present,
                    decree_result.accessibility_measures
                ]),
                "total_checks": 4
            },
            "educational_standards": {
                "status": standards_result.compliance_level.value,
                "checks_passed": sum([
                    standards_result.curriculum_alignment,
                    standards_result.learning_objectives_adequate,
                    standards_result.assessment_methods_appropriate,
                    standards_result.time_allocation_reasonable
                ]),
                "total_checks": 4
            }
        }