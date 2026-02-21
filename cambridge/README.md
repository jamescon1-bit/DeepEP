# Cambridge NY - Client Communication & CRM (DeepEP)

Professional client management system for Cambridge NY's commercial floral, plant, and landscaping design services in NYC.

## Overview

The DeepEP Cambridge module provides comprehensive client relationship management tailored specifically for commercial floral and landscaping services. It handles everything from client onboarding through service delivery and satisfaction tracking.

## Components

### 1. Client Manager (`client_manager.py`)

Full-featured CRM system for commercial clients with:

- **Client Records**: Company information, contacts, addresses, acquisition tracking
- **Service Contracts**: Multi-service contract management with renewal tracking
- **Service History**: Complete visit history with satisfaction scoring
- **Search & Filtering**: Advanced client search by name, tags, service types
- **Metrics Tracking**: Lifetime value, annual revenue, satisfaction averages

**Key Features:**
- SQLite-based storage for reliability and portability
- Support for multiple service types (landscaping, holiday decor, plants, lobby flowers)
- Contract status tracking and expiration alerts
- Client satisfaction scoring and feedback collection
- Tag-based organization and categorization

**Example Usage:**
```python
from cambridge.client_manager import ClientManager, Client, ServiceContract, ServiceType

# Initialize CRM
crm = ClientManager()

# Create new client
client = Client(
    client_id="CL001",
    company_name="Manhattan Plaza LLC",
    contact_person="Sarah Johnson",
    email="sarah.johnson@manhattanplaza.com",
    phone="212-555-0123",
    address="123 Broadway, Suite 1500",
    account_manager="Mike Chen",
    tags={"corporate", "high-value", "holiday-lover"}
)

# Add to CRM
crm.create_client(client)

# Add service contract
contract = ServiceContract(
    contract_id="CT001",
    service_type=ServiceType.HOLIDAY_DECOR,
    start_date=date(2024, 11, 1),
    end_date=date(2025, 1, 15),
    value=25000.00,
    frequency="seasonal"
)

crm.add_contract("CL001", contract)

# Search clients
results = crm.search_clients("Manhattan")
print(f"Found {len(results)} clients")
```

### 2. Proposal Generator (`proposal_generator.py`)

AI-powered proposal generation system that creates professional proposals with:

- **Intelligent Pricing**: Space-size and service-type based pricing algorithms
- **Design Concepts**: Multiple aesthetic options with seasonal adaptations
- **ROI Justification**: Business value and return on investment analysis
- **Maintenance Scheduling**: Ongoing care plans and visit frequency
- **Professional Formatting**: Client-ready proposal documents

**Key Features:**
- Requirements-based service item generation
- Multiple design concepts per proposal (primary + alternative)
- Automatic timeline and warranty term generation
- ROI calculations based on space type and services
- Customizable pricing database and design templates

**Example Usage:**
```python
from cambridge.proposal_generator import ProposalGenerator, ClientRequirement, SpaceType, AestheticStyle, ServiceCategory

# Initialize generator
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
    maintenance_level="standard"
)

# Generate proposal
proposal = generator.generate_proposal(
    client_name="Manhattan Corporate Plaza",
    client_contact="Sarah Johnson, Property Manager",
    requirements=requirements
)

print(f"Generated: {proposal.project_title}")
print(f"Total: ${proposal.total_amount:,.2f}")
print(f"Timeline: {proposal.project_timeline}")
```

### 3. Service Logger (`service_logger.py`)

Comprehensive service visit logging with:

- **Visit Documentation**: Complete service visit records with time tracking
- **Material Tracking**: Materials used, costs, and supplier information
- **Issue Management**: Problem identification, severity rating, resolution tracking
- **Photo Documentation**: Before/after photos and issue documentation
- **Client Reports**: Professional service reports for client communication

**Key Features:**
- Detailed task and time tracking
- Issue severity classification and resolution workflow
- Photo organization and documentation
- Client satisfaction scoring
- Follow-up scheduling and reminder system
- Professional report generation

**Example Usage:**
```python
from cambridge.service_logger import ServiceLogger, ServiceVisit, ServiceTask, Material, ServiceType

# Initialize logger
logger = ServiceLogger()

# Create service visit
visit = ServiceVisit(
    visit_id="SV-12345678",
    client_id="CL001",
    client_name="Manhattan Plaza LLC",
    visit_date=date.today(),
    technicians=["Dave Rodriguez", "Maria Santos"],
    service_types=[ServiceType.HOLIDAY_DECOR, ServiceType.MAINTENANCE]
)

# Add work performed
visit.tasks_performed = [
    ServiceTask(
        task_id="TASK-001",
        description="Installed 9-foot Fraser Fir holiday tree",
        service_type=ServiceType.HOLIDAY_DECOR,
        time_spent=2.5
    )
]

# Log the visit
logger.create_service_visit(visit)

# Generate client report
report = logger.generate_service_report(visit.visit_id)
print(f"Report: {report.executive_summary}")
```

## Data Models

### Service Types Supported
- **Landscaping**: Outdoor design and installation
- **Holiday Decor**: Seasonal decoration services
- **Plants**: Indoor plantscape installation and care
- **Lobby Flowers**: Regular fresh flower arrangements
- **Maintenance**: Ongoing plant care and upkeep
- **Design Consultation**: Professional design services

### Client Information
- Company details and contact information
- Service contract management
- Financial tracking (lifetime value, annual revenue)
- Satisfaction scoring and feedback
- Service history and visit records

### Service Contracts
- Multi-service type support
- Flexible billing frequencies
- Auto-renewal capabilities
- Status tracking and expiration alerts
- Value and metrics calculation

## Database Schema

The system uses SQLite databases with the following key tables:

### Client Manager
- `clients`: Core client information and metrics
- `contracts`: Service contracts and terms
- `service_visits`: Visit records and satisfaction scores

### Service Logger
- `service_visits`: Detailed visit documentation
- `service_tasks`: Individual tasks performed
- `materials_used`: Material consumption tracking
- `issues_found`: Problem identification and resolution
- `visit_photos`: Photo documentation

## Integration

These modules are designed to work together:
- Client Manager provides the foundation client and contract data
- Proposal Generator creates new business opportunities
- Service Logger tracks delivery and satisfaction

The system integrates with Cambridge NY's existing business processes and can be extended with additional features as needed.

## Requirements

- Python 3.8+
- SQLite3 (included with Python)
- Standard library modules: json, uuid, datetime, pathlib

## Installation

```bash
# Clone the repository
git clone [repository-url]

# Navigate to cambridge module
cd cambridge-ai/DeepEP/cambridge/

# Import modules directly (no additional dependencies)
python -c "from client_manager import ClientManager; print('Ready to use!')"
```

## Support

For questions or support regarding the Cambridge NY CRM system, contact the development team or refer to the individual module documentation within each Python file.