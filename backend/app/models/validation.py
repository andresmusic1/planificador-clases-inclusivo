"""
Validation models for compliance checking.
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import datetime
from enum import Enum
from .enums import PrincipioDUA


class ComplianceLevel(str, Enum):
    """Levels of compliance for validation results."""
    COMPLIANT = "compliant"
    PARTIALLY_COMPLIANT = "partially_compliant"
    NON_COMPLIANT = "non_compliant"


class ValidationSeverity(str, Enum):
    """Severity levels for validation issues."""
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


class ValidationIssue(BaseModel):
    """Represents a single validation issue."""
    code: str = Field(..., description="Unique code for the validation issue")
    message: str = Field(..., description="Human-readable message describing the issue")
    severity: ValidationSeverity = Field(..., description="Severity level of the issue")
    field: Optional[str] = Field(None, description="Field or section where the issue was found")
    suggestion: Optional[str] = Field(None, description="Suggested action to resolve the issue")
    context: Dict[str, Any] = Field(default_factory=dict, description="Additional context information")


class UDLValidationResult(BaseModel):
    """Result of UDL principle coverage validation."""
    compliance_level: ComplianceLevel = Field(..., description="Overall UDL compliance level")
    coverage_percentage: float = Field(..., ge=0, le=100, description="Percentage of UDL principles covered")
    covered_principles: List[PrincipioDUA] = Field(default_factory=list, description="UDL principles that are covered")
    missing_principles: List[PrincipioDUA] = Field(default_factory=list, description="UDL principles that are missing")
    principle_distribution: Dict[str, int] = Field(default_factory=dict, description="Distribution of principles across activities")
    issues: List[ValidationIssue] = Field(default_factory=list, description="Validation issues found")
    recommendations: List[str] = Field(default_factory=list, description="Recommendations for improvement")


class Decree1421ValidationResult(BaseModel):
    """Result of Decree 1421 compliance validation."""
    compliance_level: ComplianceLevel = Field(..., description="Overall Decree 1421 compliance level")
    required_adaptations_present: bool = Field(..., description="Whether required adaptations are present")
    student_profiles_adequate: bool = Field(..., description="Whether student profiles are adequately defined")
    evaluation_adaptations_present: bool = Field(..., description="Whether evaluation adaptations are present")
    accessibility_measures: bool = Field(..., description="Whether accessibility measures are implemented")
    issues: List[ValidationIssue] = Field(default_factory=list, description="Validation issues found")
    recommendations: List[str] = Field(default_factory=list, description="Recommendations for compliance")


class EducationalStandardsValidationResult(BaseModel):
    """Result of Colombian educational standards validation."""
    compliance_level: ComplianceLevel = Field(..., description="Overall educational standards compliance level")
    curriculum_alignment: bool = Field(..., description="Whether content aligns with curriculum standards")
    learning_objectives_adequate: bool = Field(..., description="Whether learning objectives are adequate")
    assessment_methods_appropriate: bool = Field(..., description="Whether assessment methods are appropriate")
    time_allocation_reasonable: bool = Field(..., description="Whether time allocation is reasonable")
    issues: List[ValidationIssue] = Field(default_factory=list, description="Validation issues found")
    recommendations: List[str] = Field(default_factory=list, description="Recommendations for improvement")


class ComplianceReport(BaseModel):
    """Comprehensive compliance report for a lesson plan."""
    planificacion_id: str = Field(..., description="ID of the validated lesson plan")
    validation_timestamp: datetime = Field(default_factory=datetime.utcnow, description="When validation was performed")
    overall_compliance: ComplianceLevel = Field(..., description="Overall compliance level")
    compliance_score: float = Field(..., ge=0, le=100, description="Overall compliance score (0-100)")
    
    # Individual validation results
    udl_validation: UDLValidationResult = Field(..., description="UDL validation results")
    decree_1421_validation: Decree1421ValidationResult = Field(..., description="Decree 1421 validation results")
    educational_standards_validation: EducationalStandardsValidationResult = Field(..., description="Educational standards validation results")
    
    # Summary information
    total_issues: int = Field(..., description="Total number of validation issues")
    critical_issues: int = Field(..., description="Number of critical (error) issues")
    warnings: int = Field(..., description="Number of warning issues")
    
    # Action items
    required_actions: List[str] = Field(default_factory=list, description="Required actions to achieve compliance")
    suggested_improvements: List[str] = Field(default_factory=list, description="Suggested improvements")
    
    # Visual indicators data
    visual_indicators: Dict[str, Any] = Field(default_factory=dict, description="Data for visual compliance indicators")


class ValidationRequest(BaseModel):
    """Request model for validation operations."""
    planificacion_id: str = Field(..., description="ID of the lesson plan to validate")
    validation_types: List[str] = Field(
        default=["udl", "decree_1421", "educational_standards"],
        description="Types of validation to perform"
    )
    strict_mode: bool = Field(default=False, description="Whether to use strict validation rules")
    include_suggestions: bool = Field(default=True, description="Whether to include improvement suggestions")


class ValidationResponse(BaseModel):
    """Response model for validation operations."""
    success: bool = Field(..., description="Whether validation was successful")
    report: Optional[ComplianceReport] = Field(None, description="Compliance report if validation was successful")
    error_message: Optional[str] = Field(None, description="Error message if validation failed")
    processing_time_ms: int = Field(..., description="Time taken to process validation in milliseconds")