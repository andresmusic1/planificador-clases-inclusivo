"""
Utility functions for generating visual compliance indicators.
"""

from typing import Dict, Any, List
from ..models.validation import ComplianceReport, ComplianceLevel


class ComplianceIndicatorGenerator:
    """Generator for visual compliance indicators."""
    
    # Color schemes for different compliance levels
    COMPLIANCE_COLORS = {
        ComplianceLevel.COMPLIANT: {
            "primary": "#10B981",  # Green
            "secondary": "#D1FAE5",  # Light green
            "text": "#065F46"  # Dark green
        },
        ComplianceLevel.PARTIALLY_COMPLIANT: {
            "primary": "#F59E0B",  # Amber
            "secondary": "#FEF3C7",  # Light amber
            "text": "#92400E"  # Dark amber
        },
        ComplianceLevel.NON_COMPLIANT: {
            "primary": "#EF4444",  # Red
            "secondary": "#FEE2E2",  # Light red
            "text": "#991B1B"  # Dark red
        }
    }
    
    # Icons for different validation types
    VALIDATION_ICONS = {
        "udl": "accessibility",
        "decree_1421": "gavel",
        "educational_standards": "academic-cap"
    }
    
    @classmethod
    def generate_dashboard_indicators(cls, report: ComplianceReport) -> Dict[str, Any]:
        """Generate indicators for the main dashboard."""
        return {
            "overall_score": {
                "value": report.compliance_score,
                "level": report.overall_compliance.value,
                "color": cls.COMPLIANCE_COLORS[report.overall_compliance]["primary"],
                "background": cls.COMPLIANCE_COLORS[report.overall_compliance]["secondary"],
                "text_color": cls.COMPLIANCE_COLORS[report.overall_compliance]["text"],
                "label": "Overall Compliance",
                "description": cls._get_compliance_description(report.overall_compliance)
            },
            "issue_summary": {
                "total": report.total_issues,
                "critical": report.critical_issues,
                "warnings": report.warnings,
                "color": "#EF4444" if report.critical_issues > 0 else "#F59E0B" if report.warnings > 0 else "#10B981"
            },
            "validation_breakdown": cls._generate_validation_breakdown(report)
        }
    
    @classmethod
    def generate_progress_bars(cls, report: ComplianceReport) -> List[Dict[str, Any]]:
        """Generate progress bar data for each validation type."""
        progress_bars = []
        
        # UDL Progress Bar
        udl_level = report.udl_validation.compliance_level
        progress_bars.append({
            "type": "udl",
            "label": "UDL Principles",
            "percentage": report.udl_validation.coverage_percentage,
            "color": cls.COMPLIANCE_COLORS[udl_level]["primary"],
            "background": cls.COMPLIANCE_COLORS[udl_level]["secondary"],
            "icon": cls.VALIDATION_ICONS["udl"],
            "status": udl_level.value,
            "details": f"{len(report.udl_validation.covered_principles)}/9 principles covered"
        })
        
        # Decree 1421 Progress Bar
        decree_level = report.decree_1421_validation.compliance_level
        decree_checks = report.visual_indicators["decree_1421"]["checks_passed"]
        decree_total = report.visual_indicators["decree_1421"]["total_checks"]
        decree_percentage = (decree_checks / decree_total) * 100
        
        progress_bars.append({
            "type": "decree_1421",
            "label": "Decree 1421",
            "percentage": decree_percentage,
            "color": cls.COMPLIANCE_COLORS[decree_level]["primary"],
            "background": cls.COMPLIANCE_COLORS[decree_level]["secondary"],
            "icon": cls.VALIDATION_ICONS["decree_1421"],
            "status": decree_level.value,
            "details": f"{decree_checks}/{decree_total} requirements met"
        })
        
        # Educational Standards Progress Bar
        standards_level = report.educational_standards_validation.compliance_level
        standards_checks = report.visual_indicators["educational_standards"]["checks_passed"]
        standards_total = report.visual_indicators["educational_standards"]["total_checks"]
        standards_percentage = (standards_checks / standards_total) * 100
        
        progress_bars.append({
            "type": "educational_standards",
            "label": "Educational Standards",
            "percentage": standards_percentage,
            "color": cls.COMPLIANCE_COLORS[standards_level]["primary"],
            "background": cls.COMPLIANCE_COLORS[standards_level]["secondary"],
            "icon": cls.VALIDATION_ICONS["educational_standards"],
            "status": standards_level.value,
            "details": f"{standards_checks}/{standards_total} standards met"
        })
        
        return progress_bars
    
    @classmethod
    def generate_issue_cards(cls, report: ComplianceReport) -> List[Dict[str, Any]]:
        """Generate issue cards for detailed view."""
        issue_cards = []
        
        # Collect all issues
        all_issues = (
            report.udl_validation.issues +
            report.decree_1421_validation.issues +
            report.educational_standards_validation.issues
        )
        
        for issue in all_issues:
            severity_color = {
                "error": "#EF4444",
                "warning": "#F59E0B",
                "info": "#3B82F6"
            }.get(issue.severity.value, "#6B7280")
            
            issue_cards.append({
                "code": issue.code,
                "message": issue.message,
                "severity": issue.severity.value,
                "field": issue.field,
                "suggestion": issue.suggestion,
                "color": severity_color,
                "icon": cls._get_severity_icon(issue.severity.value),
                "context": issue.context
            })
        
        return issue_cards
    
    @classmethod
    def generate_action_items(cls, report: ComplianceReport) -> Dict[str, List[Dict[str, Any]]]:
        """Generate action items with priorities."""
        return {
            "required": [
                {
                    "action": action,
                    "priority": "high",
                    "color": "#EF4444",
                    "icon": "exclamation-triangle"
                }
                for action in report.required_actions
            ],
            "suggested": [
                {
                    "action": improvement,
                    "priority": "medium",
                    "color": "#F59E0B",
                    "icon": "light-bulb"
                }
                for improvement in report.suggested_improvements
            ]
        }
    
    @classmethod
    def generate_compliance_badge(cls, compliance_level: ComplianceLevel) -> Dict[str, Any]:
        """Generate a compliance badge."""
        colors = cls.COMPLIANCE_COLORS[compliance_level]
        
        return {
            "level": compliance_level.value,
            "label": cls._get_compliance_label(compliance_level),
            "color": colors["primary"],
            "background": colors["secondary"],
            "text_color": colors["text"],
            "icon": cls._get_compliance_icon(compliance_level)
        }
    
    @classmethod
    def generate_chart_data(cls, report: ComplianceReport) -> Dict[str, Any]:
        """Generate data for compliance charts."""
        return {
            "pie_chart": {
                "compliant": len([
                    v for v in [
                        report.udl_validation.compliance_level,
                        report.decree_1421_validation.compliance_level,
                        report.educational_standards_validation.compliance_level
                    ] if v == ComplianceLevel.COMPLIANT
                ]),
                "partially_compliant": len([
                    v for v in [
                        report.udl_validation.compliance_level,
                        report.decree_1421_validation.compliance_level,
                        report.educational_standards_validation.compliance_level
                    ] if v == ComplianceLevel.PARTIALLY_COMPLIANT
                ]),
                "non_compliant": len([
                    v for v in [
                        report.udl_validation.compliance_level,
                        report.decree_1421_validation.compliance_level,
                        report.educational_standards_validation.compliance_level
                    ] if v == ComplianceLevel.NON_COMPLIANT
                ])
            },
            "radar_chart": {
                "udl": report.udl_validation.coverage_percentage,
                "decree_1421": (report.visual_indicators["decree_1421"]["checks_passed"] / 
                               report.visual_indicators["decree_1421"]["total_checks"]) * 100,
                "educational_standards": (report.visual_indicators["educational_standards"]["checks_passed"] / 
                                        report.visual_indicators["educational_standards"]["total_checks"]) * 100
            }
        }
    
    @classmethod
    def _generate_validation_breakdown(cls, report: ComplianceReport) -> List[Dict[str, Any]]:
        """Generate breakdown of validation results."""
        return [
            {
                "type": "udl",
                "label": "UDL Principles",
                "status": report.udl_validation.compliance_level.value,
                "score": report.udl_validation.coverage_percentage,
                "issues": len(report.udl_validation.issues),
                "color": cls.COMPLIANCE_COLORS[report.udl_validation.compliance_level]["primary"]
            },
            {
                "type": "decree_1421",
                "label": "Decree 1421",
                "status": report.decree_1421_validation.compliance_level.value,
                "score": (report.visual_indicators["decree_1421"]["checks_passed"] / 
                         report.visual_indicators["decree_1421"]["total_checks"]) * 100,
                "issues": len(report.decree_1421_validation.issues),
                "color": cls.COMPLIANCE_COLORS[report.decree_1421_validation.compliance_level]["primary"]
            },
            {
                "type": "educational_standards",
                "label": "Educational Standards",
                "status": report.educational_standards_validation.compliance_level.value,
                "score": (report.visual_indicators["educational_standards"]["checks_passed"] / 
                         report.visual_indicators["educational_standards"]["total_checks"]) * 100,
                "issues": len(report.educational_standards_validation.issues),
                "color": cls.COMPLIANCE_COLORS[report.educational_standards_validation.compliance_level]["primary"]
            }
        ]
    
    @classmethod
    def _get_compliance_description(cls, level: ComplianceLevel) -> str:
        """Get description for compliance level."""
        descriptions = {
            ComplianceLevel.COMPLIANT: "Meets all requirements",
            ComplianceLevel.PARTIALLY_COMPLIANT: "Meets most requirements",
            ComplianceLevel.NON_COMPLIANT: "Requires significant improvements"
        }
        return descriptions.get(level, "Unknown status")
    
    @classmethod
    def _get_compliance_label(cls, level: ComplianceLevel) -> str:
        """Get label for compliance level."""
        labels = {
            ComplianceLevel.COMPLIANT: "Compliant",
            ComplianceLevel.PARTIALLY_COMPLIANT: "Partially Compliant",
            ComplianceLevel.NON_COMPLIANT: "Non-Compliant"
        }
        return labels.get(level, "Unknown")
    
    @classmethod
    def _get_compliance_icon(cls, level: ComplianceLevel) -> str:
        """Get icon for compliance level."""
        icons = {
            ComplianceLevel.COMPLIANT: "check-circle",
            ComplianceLevel.PARTIALLY_COMPLIANT: "exclamation-circle",
            ComplianceLevel.NON_COMPLIANT: "x-circle"
        }
        return icons.get(level, "question-mark-circle")
    
    @classmethod
    def _get_severity_icon(cls, severity: str) -> str:
        """Get icon for issue severity."""
        icons = {
            "error": "x-circle",
            "warning": "exclamation-triangle",
            "info": "information-circle"
        }
        return icons.get(severity, "question-mark-circle")