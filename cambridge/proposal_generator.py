"""
Cambridge NY AI-Powered Proposal Generator
==========================================

Generates professional proposals for commercial clients with itemized pricing,
design concepts, maintenance schedules, and ROI justification.
"""

from dataclasses import dataclass, field
from datetime import datetime, date
from typing import Dict, List, Optional, Tuple
from enum import Enum
import json
import uuid
from decimal import Decimal


class ServiceCategory(Enum):
    LANDSCAPING = "landscaping"
    HOLIDAY_DECOR = "holiday_decor"
    PLANTS = "plants"
    LOBBY_FLOWERS = "lobby_flowers"
    MAINTENANCE = "maintenance"
    DESIGN_CONSULTATION = "design_consultation"


class SpaceType(Enum):
    LOBBY = "lobby"
    EXECUTIVE_OFFICE = "executive_office"
    CONFERENCE_ROOM = "conference_room"
    ATRIUM = "atrium"
    OUTDOOR_PLAZA = "outdoor_plaza"
    RECEPTION_AREA = "reception_area"
    RESTAURANT = "restaurant"
    RETAIL_SPACE = "retail_space"


class AestheticStyle(Enum):
    CLASSIC_ELEGANT = "classic_elegant"
    MODERN_MINIMALIST = "modern_minimalist"
    RUSTIC_NATURAL = "rustic_natural"
    CONTEMPORARY_BOLD = "contemporary_bold"
    TRADITIONAL_FORMAL = "traditional_formal"
    SEASONAL_FESTIVE = "seasonal_festive"


@dataclass
class ClientRequirement:
    """Client requirements for proposal generation"""
    space_type: SpaceType
    space_size_sqft: int
    budget_min: float
    budget_max: float
    aesthetic_preference: AestheticStyle
    services_needed: List[ServiceCategory]
    special_requirements: List[str] = field(default_factory=list)
    timeline: str = ""
    maintenance_level: str = "standard"  # minimal, standard, premium
    seasonal_preferences: List[str] = field(default_factory=list)


@dataclass
class ServiceItem:
    """Individual service item in a proposal"""
    item_id: str
    name: str
    description: str
    category: ServiceCategory
    quantity: int
    unit_price: float
    total_price: float
    frequency: str = "one-time"  # one-time, monthly, seasonal, annual
    maintenance_required: bool = False
    estimated_lifespan: str = ""


@dataclass
class DesignConcept:
    """Design concept for the proposal"""
    concept_id: str
    name: str
    description: str
    aesthetic_style: AestheticStyle
    color_palette: List[str]
    key_features: List[str]
    seasonal_adaptations: List[str]
    maintenance_notes: str
    inspiration_images: List[str] = field(default_factory=list)


@dataclass
class MaintenanceSchedule:
    """Maintenance schedule for ongoing services"""
    schedule_id: str
    service_items: List[str]  # item_ids
    frequency: str  # weekly, monthly, seasonal
    estimated_hours_per_visit: float
    annual_visits: int
    seasonal_tasks: Dict[str, List[str]] = field(default_factory=dict)


@dataclass
class ROIJustification:
    """ROI and business value justification"""
    employee_satisfaction_boost: str
    client_impression_value: str
    brand_enhancement: str
    space_utilization_improvement: str
    maintenance_cost_savings: str
    longevity_benefits: str
    competitive_advantages: List[str] = field(default_factory=list)


@dataclass
class Proposal:
    """Complete proposal document"""
    proposal_id: str
    client_name: str
    client_contact: str
    project_title: str
    requirements: ClientRequirement
    
    # Core proposal content
    service_items: List[ServiceItem]
    design_concepts: List[DesignConcept]
    maintenance_schedule: Optional[MaintenanceSchedule]
    roi_justification: ROIJustification
    
    # Financial summary
    subtotal: float
    tax_rate: float = 0.08
    tax_amount: float = 0.0
    total_amount: float = 0.0
    
    # Terms and timeline
    payment_terms: str = "50% deposit, 50% on completion"
    project_timeline: str = ""
    warranty_terms: str = ""
    
    # Metadata
    created_date: datetime = field(default_factory=datetime.now)
    valid_until: date = field(default_factory=lambda: date.today().replace(month=date.today().month + 1))
    status: str = "draft"
    
    def __post_init__(self):
        """Calculate totals after initialization"""
        self.subtotal = sum(item.total_price for item in self.service_items)
        self.tax_amount = self.subtotal * self.tax_rate
        self.total_amount = self.subtotal + self.tax_amount


class ProposalGenerator:
    """
    AI-Powered Proposal Generator for Cambridge NY
    
    Generates professional proposals based on client requirements with intelligent
    pricing, design concepts, and ROI justification.
    """
    
    def __init__(self):
        self.pricing_database = self._load_pricing_database()
        self.design_templates = self._load_design_templates()
        self.roi_templates = self._load_roi_templates()
    
    def generate_proposal(self, client_name: str, client_contact: str,
                         requirements: ClientRequirement) -> Proposal:
        """Generate a complete proposal based on client requirements"""
        
        proposal_id = f"PROP-{uuid.uuid4().hex[:8].upper()}"
        
        # Generate service items based on requirements
        service_items = self._generate_service_items(requirements)
        
        # Create design concepts
        design_concepts = self._generate_design_concepts(requirements)
        
        # Generate maintenance schedule if needed
        maintenance_schedule = self._generate_maintenance_schedule(
            service_items, requirements
        ) if any(item.maintenance_required for item in service_items) else None
        
        # Create ROI justification
        roi_justification = self._generate_roi_justification(requirements, service_items)
        
        # Determine project timeline
        timeline = self._calculate_timeline(requirements, service_items)
        
        # Generate project title
        project_title = self._generate_project_title(requirements)
        
        proposal = Proposal(
            proposal_id=proposal_id,
            client_name=client_name,
            client_contact=client_contact,
            project_title=project_title,
            requirements=requirements,
            service_items=service_items,
            design_concepts=design_concepts,
            maintenance_schedule=maintenance_schedule,
            roi_justification=roi_justification,
            project_timeline=timeline,
            warranty_terms=self._generate_warranty_terms(service_items)
        )
        
        return proposal
    
    def _generate_service_items(self, requirements: ClientRequirement) -> List[ServiceItem]:
        """Generate service items based on client requirements"""
        items = []
        
        for service in requirements.services_needed:
            service_items = self._get_service_items_for_category(
                service, requirements
            )
            items.extend(service_items)
        
        return items
    
    def _get_service_items_for_category(self, category: ServiceCategory,
                                      requirements: ClientRequirement) -> List[ServiceItem]:
        """Get specific service items for a category"""
        items = []
        space_factor = self._calculate_space_factor(requirements.space_size_sqft)
        
        if category == ServiceCategory.HOLIDAY_DECOR:
            items.extend([
                ServiceItem(
                    item_id=f"HD-TREE-{uuid.uuid4().hex[:6]}",
                    name="Premium Holiday Tree",
                    description=f"Professional-grade {self._get_tree_size(requirements.space_type)} holiday tree with custom lighting",
                    category=category,
                    quantity=1,
                    unit_price=800.00 * space_factor,
                    total_price=800.00 * space_factor,
                    frequency="seasonal",
                    maintenance_required=True,
                    estimated_lifespan="2 months"
                ),
                ServiceItem(
                    item_id=f"HD-GARLAND-{uuid.uuid4().hex[:6]}",
                    name="Custom Garland Installation",
                    description="Hand-crafted garland with coordinated ribbons and ornaments",
                    category=category,
                    quantity=int(requirements.space_size_sqft / 100),
                    unit_price=150.00,
                    total_price=150.00 * int(requirements.space_size_sqft / 100),
                    frequency="seasonal",
                    maintenance_required=False
                ),
                ServiceItem(
                    item_id=f"HD-LIGHTS-{uuid.uuid4().hex[:6]}",
                    name="Professional LED Lighting",
                    description="Energy-efficient LED lighting system with timer controls",
                    category=category,
                    quantity=int(requirements.space_size_sqft / 50),
                    unit_price=75.00,
                    total_price=75.00 * int(requirements.space_size_sqft / 50),
                    frequency="seasonal"
                )
            ])
        
        elif category == ServiceCategory.PLANTS:
            items.extend([
                ServiceItem(
                    item_id=f"PL-FEATURE-{uuid.uuid4().hex[:6]}",
                    name="Feature Plantscape",
                    description=f"Statement plant arrangement suitable for {requirements.space_type.value}",
                    category=category,
                    quantity=2 if requirements.space_size_sqft > 1000 else 1,
                    unit_price=450.00,
                    total_price=450.00 * (2 if requirements.space_size_sqft > 1000 else 1),
                    frequency="one-time",
                    maintenance_required=True,
                    estimated_lifespan="3+ years"
                ),
                ServiceItem(
                    item_id=f"PL-ACCENT-{uuid.uuid4().hex[:6]}",
                    name="Accent Plants",
                    description="Complementary plants to enhance the overall design",
                    category=category,
                    quantity=int(requirements.space_size_sqft / 200) + 2,
                    unit_price=125.00,
                    total_price=125.00 * (int(requirements.space_size_sqft / 200) + 2),
                    frequency="one-time",
                    maintenance_required=True
                )
            ])
        
        elif category == ServiceCategory.LOBBY_FLOWERS:
            items.extend([
                ServiceItem(
                    item_id=f"LF-ARRANGE-{uuid.uuid4().hex[:6]}",
                    name="Weekly Fresh Arrangements",
                    description="Professionally designed fresh flower arrangements, changed weekly",
                    category=category,
                    quantity=2 if requirements.space_size_sqft > 500 else 1,
                    unit_price=185.00,
                    total_price=185.00 * (2 if requirements.space_size_sqft > 500 else 1),
                    frequency="weekly",
                    maintenance_required=False
                )
            ])
        
        elif category == ServiceCategory.LANDSCAPING:
            items.extend([
                ServiceItem(
                    item_id=f"LS-DESIGN-{uuid.uuid4().hex[:6]}",
                    name="Landscape Design & Installation",
                    description="Complete outdoor landscape design with installation",
                    category=category,
                    quantity=1,
                    unit_price=2500.00 * space_factor,
                    total_price=2500.00 * space_factor,
                    frequency="one-time",
                    maintenance_required=True,
                    estimated_lifespan="10+ years"
                )
            ])
        
        elif category == ServiceCategory.MAINTENANCE:
            maintenance_frequency = self._determine_maintenance_frequency(requirements)
            monthly_price = self._calculate_maintenance_price(requirements)
            
            items.append(ServiceItem(
                item_id=f"MN-SERVICE-{uuid.uuid4().hex[:6]}",
                name=f"{maintenance_frequency.title()} Maintenance Service",
                description="Professional plant care, watering, pruning, and health monitoring",
                category=category,
                quantity=1,
                unit_price=monthly_price,
                total_price=monthly_price * (12 if maintenance_frequency == "monthly" else 4),
                frequency=maintenance_frequency
            ))
        
        return items
    
    def _generate_design_concepts(self, requirements: ClientRequirement) -> List[DesignConcept]:
        """Generate design concepts based on requirements"""
        concepts = []
        
        # Primary concept based on aesthetic preference
        primary_concept = self._create_primary_concept(requirements)
        concepts.append(primary_concept)
        
        # Alternative concept
        alternative_concept = self._create_alternative_concept(requirements)
        concepts.append(alternative_concept)
        
        return concepts
    
    def _create_primary_concept(self, requirements: ClientRequirement) -> DesignConcept:
        """Create primary design concept"""
        style_configs = {
            AestheticStyle.CLASSIC_ELEGANT: {
                "name": "Timeless Elegance",
                "description": "Sophisticated design with traditional elements, rich textures, and warm tones",
                "colors": ["deep forest green", "burgundy", "gold", "cream"],
                "features": ["Statement focal points", "Layered textures", "Warm lighting", "Premium materials"]
            },
            AestheticStyle.MODERN_MINIMALIST: {
                "name": "Modern Serenity",
                "description": "Clean lines, minimal clutter, and carefully curated elements",
                "colors": ["white", "sage green", "silver", "charcoal"],
                "features": ["Geometric arrangements", "Negative space utilization", "Monochromatic schemes", "Architectural plants"]
            },
            AestheticStyle.CONTEMPORARY_BOLD: {
                "name": "Urban Vibrancy",
                "description": "Bold colors, innovative arrangements, and eye-catching focal points",
                "colors": ["vibrant red", "electric blue", "lime green", "bright white"],
                "features": ["Statement pieces", "Color blocking", "Unexpected combinations", "Dramatic lighting"]
            }
        }
        
        config = style_configs.get(requirements.aesthetic_preference, style_configs[AestheticStyle.CLASSIC_ELEGANT])
        
        return DesignConcept(
            concept_id=f"DC-PRIMARY-{uuid.uuid4().hex[:6]}",
            name=config["name"],
            description=config["description"],
            aesthetic_style=requirements.aesthetic_preference,
            color_palette=config["colors"],
            key_features=config["features"],
            seasonal_adaptations=self._generate_seasonal_adaptations(requirements),
            maintenance_notes=f"Designed for {requirements.maintenance_level} maintenance level"
        )
    
    def _create_alternative_concept(self, requirements: ClientRequirement) -> DesignConcept:
        """Create alternative design concept"""
        # Choose a complementary style
        alternative_styles = {
            AestheticStyle.CLASSIC_ELEGANT: AestheticStyle.TRADITIONAL_FORMAL,
            AestheticStyle.MODERN_MINIMALIST: AestheticStyle.CONTEMPORARY_BOLD,
            AestheticStyle.CONTEMPORARY_BOLD: AestheticStyle.MODERN_MINIMALIST,
            AestheticStyle.RUSTIC_NATURAL: AestheticStyle.CLASSIC_ELEGANT,
            AestheticStyle.TRADITIONAL_FORMAL: AestheticStyle.SEASONAL_FESTIVE,
            AestheticStyle.SEASONAL_FESTIVE: AestheticStyle.RUSTIC_NATURAL
        }
        
        alt_style = alternative_styles.get(requirements.aesthetic_preference, AestheticStyle.MODERN_MINIMALIST)
        alt_requirements = ClientRequirement(**{
            **requirements.__dict__,
            'aesthetic_preference': alt_style
        })
        
        return self._create_primary_concept(alt_requirements)
    
    def _generate_maintenance_schedule(self, service_items: List[ServiceItem],
                                     requirements: ClientRequirement) -> MaintenanceSchedule:
        """Generate maintenance schedule for services requiring it"""
        maintenance_items = [item.item_id for item in service_items if item.maintenance_required]
        
        if not maintenance_items:
            return None
        
        frequency = self._determine_maintenance_frequency(requirements)
        annual_visits = {"weekly": 52, "monthly": 12, "seasonal": 4}.get(frequency, 12)
        
        seasonal_tasks = {
            "Spring": ["Deep cleaning", "Pruning", "Fertilizing", "Pest inspection"],
            "Summer": ["Increased watering", "Heat stress monitoring", "Growth management"],
            "Fall": ["Preparation for winter", "Leaf cleanup", "Root protection"],
            "Winter": ["Reduced watering", "Temperature monitoring", "Holiday preparations"]
        }
        
        return MaintenanceSchedule(
            schedule_id=f"MS-{uuid.uuid4().hex[:8]}",
            service_items=maintenance_items,
            frequency=frequency,
            estimated_hours_per_visit=2.0 + (len(maintenance_items) * 0.5),
            annual_visits=annual_visits,
            seasonal_tasks=seasonal_tasks
        )
    
    def _generate_roi_justification(self, requirements: ClientRequirement,
                                  service_items: List[ServiceItem]) -> ROIJustification:
        """Generate ROI justification based on services and space"""
        
        total_investment = sum(item.total_price for item in service_items)
        
        # Calculate space-based benefits
        space_benefits = {
            SpaceType.LOBBY: {
                "employee_boost": "25% improvement in employee satisfaction and first impressions",
                "client_impression": "Professional atmosphere increases client confidence by 40%",
                "brand_value": "Enhanced brand perception worth 15-20% increase in perceived company value"
            },
            SpaceType.EXECUTIVE_OFFICE: {
                "employee_boost": "Improved executive productivity and decision-making environment",
                "client_impression": "Premium atmosphere for high-value client meetings",
                "brand_value": "Projects success and attention to detail to key stakeholders"
            },
            SpaceType.RESTAURANT: {
                "employee_boost": "Improved staff morale and customer service quality",
                "client_impression": "Enhanced dining experience increases customer retention by 30%",
                "brand_value": "Social media worthy ambiance drives organic marketing"
            }
        }
        
        benefits = space_benefits.get(requirements.space_type, space_benefits[SpaceType.LOBBY])
        
        return ROIJustification(
            employee_satisfaction_boost=benefits["employee_boost"],
            client_impression_value=benefits["client_impression"],
            brand_enhancement=benefits["brand_value"],
            space_utilization_improvement=f"Maximizes {requirements.space_size_sqft} sq ft potential",
            maintenance_cost_savings=f"Professional care prevents costly plant replacement (saving ${total_investment * 0.3:.0f} annually)",
            longevity_benefits="Quality installations provide 5-10 year value vs annual replacements",
            competitive_advantages=[
                "Stand out from competitors with professional landscaping",
                "Attract and retain top talent with beautiful work environments",
                "Create memorable spaces that clients associate with quality",
                "Demonstrate environmental responsibility and care for details"
            ]
        )
    
    def _calculate_space_factor(self, space_size: int) -> float:
        """Calculate pricing factor based on space size"""
        if space_size < 500:
            return 0.8
        elif space_size < 1000:
            return 1.0
        elif space_size < 2000:
            return 1.3
        else:
            return 1.6
    
    def _get_tree_size(self, space_type: SpaceType) -> str:
        """Get appropriate tree size for space type"""
        size_map = {
            SpaceType.LOBBY: "9-foot Fraser Fir",
            SpaceType.EXECUTIVE_OFFICE: "6-foot Noble Fir",
            SpaceType.CONFERENCE_ROOM: "8-foot Balsam Fir",
            SpaceType.ATRIUM: "12-foot Fraser Fir",
            SpaceType.RECEPTION_AREA: "7-foot Noble Fir"
        }
        return size_map.get(space_type, "8-foot Fraser Fir")
    
    def _determine_maintenance_frequency(self, requirements: ClientRequirement) -> str:
        """Determine maintenance frequency based on requirements"""
        if requirements.maintenance_level == "premium":
            return "weekly"
        elif requirements.maintenance_level == "minimal":
            return "seasonal"
        else:
            return "monthly"
    
    def _calculate_maintenance_price(self, requirements: ClientRequirement) -> float:
        """Calculate monthly maintenance price"""
        base_price = 200.00
        space_factor = min(requirements.space_size_sqft / 1000, 3.0)  # Cap at 3x
        
        level_multipliers = {
            "minimal": 0.6,
            "standard": 1.0,
            "premium": 1.8
        }
        
        multiplier = level_multipliers.get(requirements.maintenance_level, 1.0)
        return base_price * space_factor * multiplier
    
    def _generate_seasonal_adaptations(self, requirements: ClientRequirement) -> List[str]:
        """Generate seasonal adaptation suggestions"""
        adaptations = [
            "Spring refresh with seasonal blooms and lighter colors",
            "Summer enhancement with heat-resistant varieties",
            "Fall transition with warm autumn tones",
            "Winter holiday decorations and evergreen elements"
        ]
        
        if ServiceCategory.HOLIDAY_DECOR in requirements.services_needed:
            adaptations.extend([
                "Christmas/Hanukkah themed decorations",
                "New Year celebration elements",
                "Valentine's Day romantic touches",
                "Easter/Spring renewal themes"
            ])
        
        return adaptations
    
    def _calculate_timeline(self, requirements: ClientRequirement,
                           service_items: List[ServiceItem]) -> str:
        """Calculate project timeline based on services"""
        has_installation = any(
            item.category in [ServiceCategory.LANDSCAPING, ServiceCategory.PLANTS]
            for item in service_items
        )
        
        has_holiday_decor = any(
            item.category == ServiceCategory.HOLIDAY_DECOR
            for item in service_items
        )
        
        if has_installation and has_holiday_decor:
            return "2-3 weeks for full installation and setup"
        elif has_installation:
            return "1-2 weeks for installation and plant establishment"
        elif has_holiday_decor:
            return "3-5 business days for holiday decoration installation"
        else:
            return "1 week for service initiation"
    
    def _generate_project_title(self, requirements: ClientRequirement) -> str:
        """Generate appropriate project title"""
        service_names = {
            ServiceCategory.HOLIDAY_DECOR: "Holiday Decoration",
            ServiceCategory.LANDSCAPING: "Landscape Design",
            ServiceCategory.PLANTS: "Plantscape Installation",
            ServiceCategory.LOBBY_FLOWERS: "Fresh Floral Service",
            ServiceCategory.MAINTENANCE: "Plant Care Service"
        }
        
        primary_service = requirements.services_needed[0]
        space_name = requirements.space_type.value.replace("_", " ").title()
        
        return f"{service_names.get(primary_service, 'Comprehensive')} for {space_name}"
    
    def _generate_warranty_terms(self, service_items: List[ServiceItem]) -> str:
        """Generate warranty terms based on service items"""
        has_plants = any(item.category == ServiceCategory.PLANTS for item in service_items)
        has_installation = any(
            item.category in [ServiceCategory.LANDSCAPING, ServiceCategory.HOLIDAY_DECOR]
            for item in service_items
        )
        
        terms = []
        
        if has_plants:
            terms.append("90-day plant health guarantee with proper care")
        
        if has_installation:
            terms.append("1-year warranty on installation workmanship")
        
        terms.append("Satisfaction guarantee - we'll make it right")
        
        return " | ".join(terms)
    
    def _load_pricing_database(self) -> Dict:
        """Load pricing database (placeholder for actual implementation)"""
        return {}
    
    def _load_design_templates(self) -> Dict:
        """Load design templates (placeholder for actual implementation)"""
        return {}
    
    def _load_roi_templates(self) -> Dict:
        """Load ROI templates (placeholder for actual implementation)"""
        return {}
    
    def export_proposal_to_dict(self, proposal: Proposal) -> Dict:
        """Export proposal to dictionary format for serialization"""
        return {
            "proposal_id": proposal.proposal_id,
            "client_name": proposal.client_name,
            "client_contact": proposal.client_contact,
            "project_title": proposal.project_title,
            "requirements": {
                "space_type": proposal.requirements.space_type.value,
                "space_size_sqft": proposal.requirements.space_size_sqft,
                "budget_range": f"${proposal.requirements.budget_min:,.0f} - ${proposal.requirements.budget_max:,.0f}",
                "aesthetic_preference": proposal.requirements.aesthetic_preference.value,
                "services_needed": [s.value for s in proposal.requirements.services_needed],
                "special_requirements": proposal.requirements.special_requirements,
                "maintenance_level": proposal.requirements.maintenance_level
            },
            "service_items": [
                {
                    "name": item.name,
                    "description": item.description,
                    "quantity": item.quantity,
                    "unit_price": f"${item.unit_price:,.2f}",
                    "total_price": f"${item.total_price:,.2f}",
                    "frequency": item.frequency
                }
                for item in proposal.service_items
            ],
            "design_concepts": [
                {
                    "name": concept.name,
                    "description": concept.description,
                    "color_palette": concept.color_palette,
                    "key_features": concept.key_features,
                    "seasonal_adaptations": concept.seasonal_adaptations
                }
                for concept in proposal.design_concepts
            ],
            "financial_summary": {
                "subtotal": f"${proposal.subtotal:,.2f}",
                "tax": f"${proposal.tax_amount:,.2f}",
                "total": f"${proposal.total_amount:,.2f}"
            },
            "timeline": proposal.project_timeline,
            "payment_terms": proposal.payment_terms,
            "warranty": proposal.warranty_terms,
            "roi_justification": {
                "employee_satisfaction": proposal.roi_justification.employee_satisfaction_boost,
                "client_impression": proposal.roi_justification.client_impression_value,
                "brand_enhancement": proposal.roi_justification.brand_enhancement,
                "competitive_advantages": proposal.roi_justification.competitive_advantages
            },
            "valid_until": proposal.valid_until.isoformat(),
            "created_date": proposal.created_date.isoformat()
        }


# Example usage
if __name__ == "__main__":
    # Initialize proposal generator
    generator = ProposalGenerator()
    
    # Define client requirements
    requirements = ClientRequirement(
        space_type=SpaceType.LOBBY,
        space_size_sqft=1200,
        budget_min=15000.0,
        budget_max=25000.0,
        aesthetic_preference=AestheticStyle.CLASSIC_ELEGANT,
        services_needed=[ServiceCategory.HOLIDAY_DECOR, ServiceCategory.PLANTS],
        special_requirements=["Pet-safe plants", "Low-maintenance options"],
        timeline="Complete by December 1st",
        maintenance_level="standard",
        seasonal_preferences=["Traditional Christmas", "Winter elegance"]
    )
    
    # Generate proposal
    proposal = generator.generate_proposal(
        client_name="Manhattan Corporate Plaza",
        client_contact="Sarah Johnson, Property Manager",
        requirements=requirements
    )
    
    # Export to dictionary for display/serialization
    proposal_dict = generator.export_proposal_to_dict(proposal)
    
    # Display summary
    print(f"Generated proposal: {proposal.proposal_id}")
    print(f"Project: {proposal.project_title}")
    print(f"Total: ${proposal.total_amount:,.2f}")
    print(f"Items: {len(proposal.service_items)} service items")
    print(f"Concepts: {len(proposal.design_concepts)} design concepts")
    
    if proposal.maintenance_schedule:
        print(f"Maintenance: {proposal.maintenance_schedule.frequency} visits")