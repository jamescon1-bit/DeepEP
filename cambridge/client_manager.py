"""
Cambridge NY Client Management System
===================================

Full CRM for commercial clients including company management, service contracts,
renewal tracking, service history, and satisfaction scoring.
"""

from dataclasses import dataclass, field
from datetime import datetime, date
from typing import Dict, List, Optional, Set
from enum import Enum
import json
import sqlite3
from pathlib import Path


class ServiceType(Enum):
    LANDSCAPING = "landscaping"
    HOLIDAY_DECOR = "holiday_decor"
    PLANTS = "plants"
    LOBBY_FLOWERS = "lobby_flowers"
    MAINTENANCE = "maintenance"
    DESIGN_CONSULTATION = "design_consultation"


class ContractStatus(Enum):
    ACTIVE = "active"
    EXPIRED = "expired"
    PENDING_RENEWAL = "pending_renewal"
    CANCELLED = "cancelled"


@dataclass
class ServiceContract:
    """Individual service contract within a client relationship"""
    contract_id: str
    service_type: ServiceType
    start_date: date
    end_date: date
    value: float
    frequency: str  # "monthly", "seasonal", "one-time", etc.
    status: ContractStatus
    auto_renewal: bool = True
    notes: str = ""
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)


@dataclass
class ServiceVisit:
    """Individual service visit record"""
    visit_id: str
    client_id: str
    contract_id: str
    visit_date: date
    services_performed: List[str]
    materials_used: List[str]
    time_spent: float  # hours
    issues_found: List[str]
    photo_references: List[str]
    technician: str
    satisfaction_score: Optional[int] = None  # 1-10
    notes: str = ""
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class Client:
    """Commercial client record"""
    client_id: str
    company_name: str
    contact_person: str
    email: str
    phone: str
    address: str
    city: str = "New York"
    state: str = "NY"
    zip_code: str = ""
    
    # Relationship tracking
    acquisition_date: date = field(default_factory=date.today)
    account_manager: str = ""
    
    # Service contracts
    contracts: List[ServiceContract] = field(default_factory=list)
    
    # History and scoring
    service_history: List[ServiceVisit] = field(default_factory=list)
    satisfaction_scores: List[int] = field(default_factory=list)
    average_satisfaction: float = 0.0
    
    # Business metrics
    lifetime_value: float = 0.0
    annual_revenue: float = 0.0
    
    # Notes and tags
    notes: str = ""
    tags: Set[str] = field(default_factory=set)
    
    # Timestamps
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)


class ClientManager:
    """
    Cambridge NY Client Management System
    
    Manages commercial clients, service contracts, visit logging, and satisfaction tracking.
    """
    
    def __init__(self, db_path: str = "cambridge_crm.db"):
        self.db_path = Path(db_path)
        self.init_database()
    
    def init_database(self):
        """Initialize SQLite database with required tables"""
        with sqlite3.connect(self.db_path) as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS clients (
                    client_id TEXT PRIMARY KEY,
                    company_name TEXT NOT NULL,
                    contact_person TEXT NOT NULL,
                    email TEXT NOT NULL,
                    phone TEXT,
                    address TEXT NOT NULL,
                    city TEXT DEFAULT 'New York',
                    state TEXT DEFAULT 'NY',
                    zip_code TEXT,
                    acquisition_date DATE,
                    account_manager TEXT,
                    lifetime_value REAL DEFAULT 0.0,
                    annual_revenue REAL DEFAULT 0.0,
                    average_satisfaction REAL DEFAULT 0.0,
                    notes TEXT,
                    tags TEXT,
                    created_at TIMESTAMP,
                    updated_at TIMESTAMP
                );
                
                CREATE TABLE IF NOT EXISTS contracts (
                    contract_id TEXT PRIMARY KEY,
                    client_id TEXT NOT NULL,
                    service_type TEXT NOT NULL,
                    start_date DATE NOT NULL,
                    end_date DATE NOT NULL,
                    value REAL NOT NULL,
                    frequency TEXT,
                    status TEXT DEFAULT 'active',
                    auto_renewal BOOLEAN DEFAULT 1,
                    notes TEXT,
                    created_at TIMESTAMP,
                    updated_at TIMESTAMP,
                    FOREIGN KEY (client_id) REFERENCES clients(client_id)
                );
                
                CREATE TABLE IF NOT EXISTS service_visits (
                    visit_id TEXT PRIMARY KEY,
                    client_id TEXT NOT NULL,
                    contract_id TEXT,
                    visit_date DATE NOT NULL,
                    services_performed TEXT,
                    materials_used TEXT,
                    time_spent REAL,
                    issues_found TEXT,
                    photo_references TEXT,
                    technician TEXT,
                    satisfaction_score INTEGER,
                    notes TEXT,
                    created_at TIMESTAMP,
                    FOREIGN KEY (client_id) REFERENCES clients(client_id),
                    FOREIGN KEY (contract_id) REFERENCES contracts(contract_id)
                );
                
                CREATE INDEX IF NOT EXISTS idx_client_company ON clients(company_name);
                CREATE INDEX IF NOT EXISTS idx_contract_dates ON contracts(start_date, end_date);
                CREATE INDEX IF NOT EXISTS idx_visit_date ON service_visits(visit_date);
            """)
    
    def create_client(self, client: Client) -> str:
        """Create a new client record"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT INTO clients (
                    client_id, company_name, contact_person, email, phone,
                    address, city, state, zip_code, acquisition_date,
                    account_manager, lifetime_value, annual_revenue,
                    average_satisfaction, notes, tags, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                client.client_id, client.company_name, client.contact_person,
                client.email, client.phone, client.address, client.city,
                client.state, client.zip_code, client.acquisition_date,
                client.account_manager, client.lifetime_value,
                client.annual_revenue, client.average_satisfaction,
                client.notes, json.dumps(list(client.tags)),
                client.created_at, client.updated_at
            ))
        return client.client_id
    
    def get_client(self, client_id: str) -> Optional[Client]:
        """Retrieve client by ID"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute(
                "SELECT * FROM clients WHERE client_id = ?", (client_id,)
            ).fetchone()
            
            if not row:
                return None
            
            client = Client(
                client_id=row['client_id'],
                company_name=row['company_name'],
                contact_person=row['contact_person'],
                email=row['email'],
                phone=row['phone'],
                address=row['address'],
                city=row['city'],
                state=row['state'],
                zip_code=row['zip_code'],
                acquisition_date=date.fromisoformat(row['acquisition_date']) if row['acquisition_date'] else date.today(),
                account_manager=row['account_manager'],
                lifetime_value=row['lifetime_value'],
                annual_revenue=row['annual_revenue'],
                average_satisfaction=row['average_satisfaction'],
                notes=row['notes'] or '',
                tags=set(json.loads(row['tags'])) if row['tags'] else set(),
                created_at=datetime.fromisoformat(row['created_at']) if row['created_at'] else datetime.now(),
                updated_at=datetime.fromisoformat(row['updated_at']) if row['updated_at'] else datetime.now()
            )
            
            # Load contracts and service history
            client.contracts = self.get_client_contracts(client_id)
            client.service_history = self.get_client_visits(client_id)
            
            return client
    
    def update_client(self, client: Client) -> bool:
        """Update existing client record"""
        client.updated_at = datetime.now()
        
        with sqlite3.connect(self.db_path) as conn:
            result = conn.execute("""
                UPDATE clients SET
                    company_name = ?, contact_person = ?, email = ?, phone = ?,
                    address = ?, city = ?, state = ?, zip_code = ?,
                    acquisition_date = ?, account_manager = ?, lifetime_value = ?,
                    annual_revenue = ?, average_satisfaction = ?, notes = ?,
                    tags = ?, updated_at = ?
                WHERE client_id = ?
            """, (
                client.company_name, client.contact_person, client.email,
                client.phone, client.address, client.city, client.state,
                client.zip_code, client.acquisition_date, client.account_manager,
                client.lifetime_value, client.annual_revenue,
                client.average_satisfaction, client.notes,
                json.dumps(list(client.tags)), client.updated_at, client.client_id
            ))
            
            return result.rowcount > 0
    
    def delete_client(self, client_id: str) -> bool:
        """Delete client and all associated records"""
        with sqlite3.connect(self.db_path) as conn:
            # Delete in order due to foreign keys
            conn.execute("DELETE FROM service_visits WHERE client_id = ?", (client_id,))
            conn.execute("DELETE FROM contracts WHERE client_id = ?", (client_id,))
            result = conn.execute("DELETE FROM clients WHERE client_id = ?", (client_id,))
            
            return result.rowcount > 0
    
    def search_clients(self, query: str = "", tags: List[str] = None, 
                      service_types: List[ServiceType] = None) -> List[Client]:
        """Search clients by company name, contact, or tags"""
        conditions = []
        params = []
        
        if query:
            conditions.append("(company_name LIKE ? OR contact_person LIKE ? OR email LIKE ?)")
            params.extend([f"%{query}%", f"%{query}%", f"%{query}%"])
        
        if tags:
            for tag in tags:
                conditions.append("tags LIKE ?")
                params.append(f"%{tag}%")
        
        where_clause = " AND ".join(conditions) if conditions else "1=1"
        
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(f"""
                SELECT client_id FROM clients 
                WHERE {where_clause}
                ORDER BY company_name
            """, params).fetchall()
        
        clients = []
        for row in rows:
            client = self.get_client(row['client_id'])
            if client and service_types:
                # Filter by service types
                client_services = {contract.service_type for contract in client.contracts}
                if any(st in client_services for st in service_types):
                    clients.append(client)
            elif client:
                clients.append(client)
        
        return clients
    
    def add_contract(self, client_id: str, contract: ServiceContract) -> str:
        """Add service contract to client"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT INTO contracts (
                    contract_id, client_id, service_type, start_date, end_date,
                    value, frequency, status, auto_renewal, notes,
                    created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                contract.contract_id, client_id, contract.service_type.value,
                contract.start_date, contract.end_date, contract.value,
                contract.frequency, contract.status.value, contract.auto_renewal,
                contract.notes, contract.created_at, contract.updated_at
            ))
        
        # Update client metrics
        self._update_client_metrics(client_id)
        return contract.contract_id
    
    def get_client_contracts(self, client_id: str) -> List[ServiceContract]:
        """Get all contracts for a client"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute("""
                SELECT * FROM contracts WHERE client_id = ?
                ORDER BY start_date DESC
            """, (client_id,)).fetchall()
        
        contracts = []
        for row in rows:
            contract = ServiceContract(
                contract_id=row['contract_id'],
                service_type=ServiceType(row['service_type']),
                start_date=date.fromisoformat(row['start_date']),
                end_date=date.fromisoformat(row['end_date']),
                value=row['value'],
                frequency=row['frequency'],
                status=ContractStatus(row['status']),
                auto_renewal=bool(row['auto_renewal']),
                notes=row['notes'] or '',
                created_at=datetime.fromisoformat(row['created_at']) if row['created_at'] else datetime.now(),
                updated_at=datetime.fromisoformat(row['updated_at']) if row['updated_at'] else datetime.now()
            )
            contracts.append(contract)
        
        return contracts
    
    def log_service_visit(self, visit: ServiceVisit) -> str:
        """Log a service visit"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT INTO service_visits (
                    visit_id, client_id, contract_id, visit_date,
                    services_performed, materials_used, time_spent,
                    issues_found, photo_references, technician,
                    satisfaction_score, notes, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                visit.visit_id, visit.client_id, visit.contract_id,
                visit.visit_date, json.dumps(visit.services_performed),
                json.dumps(visit.materials_used), visit.time_spent,
                json.dumps(visit.issues_found), json.dumps(visit.photo_references),
                visit.technician, visit.satisfaction_score, visit.notes,
                visit.created_at
            ))
        
        # Update client satisfaction scores
        if visit.satisfaction_score:
            self._update_satisfaction_score(visit.client_id, visit.satisfaction_score)
        
        return visit.visit_id
    
    def get_client_visits(self, client_id: str, limit: int = None) -> List[ServiceVisit]:
        """Get service visit history for a client"""
        query = """
            SELECT * FROM service_visits WHERE client_id = ?
            ORDER BY visit_date DESC
        """
        params = [client_id]
        
        if limit:
            query += " LIMIT ?"
            params.append(limit)
        
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(query, params).fetchall()
        
        visits = []
        for row in rows:
            visit = ServiceVisit(
                visit_id=row['visit_id'],
                client_id=row['client_id'],
                contract_id=row['contract_id'],
                visit_date=date.fromisoformat(row['visit_date']),
                services_performed=json.loads(row['services_performed']) if row['services_performed'] else [],
                materials_used=json.loads(row['materials_used']) if row['materials_used'] else [],
                time_spent=row['time_spent'] or 0.0,
                issues_found=json.loads(row['issues_found']) if row['issues_found'] else [],
                photo_references=json.loads(row['photo_references']) if row['photo_references'] else [],
                technician=row['technician'] or '',
                satisfaction_score=row['satisfaction_score'],
                notes=row['notes'] or '',
                created_at=datetime.fromisoformat(row['created_at']) if row['created_at'] else datetime.now()
            )
            visits.append(visit)
        
        return visits
    
    def get_expiring_contracts(self, days_ahead: int = 30) -> List[tuple]:
        """Get contracts expiring within specified days"""
        cutoff_date = date.today() + datetime.timedelta(days=days_ahead)
        
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute("""
                SELECT c.*, cl.company_name, cl.contact_person, cl.email
                FROM contracts c
                JOIN clients cl ON c.client_id = cl.client_id
                WHERE c.end_date <= ? AND c.status = 'active'
                ORDER BY c.end_date
            """, (cutoff_date,)).fetchall()
        
        return [(dict(row), row['company_name']) for row in rows]
    
    def _update_client_metrics(self, client_id: str):
        """Update client lifetime value and annual revenue"""
        with sqlite3.connect(self.db_path) as conn:
            # Calculate lifetime value from all contracts
            result = conn.execute("""
                SELECT SUM(value) as lifetime_value FROM contracts
                WHERE client_id = ?
            """, (client_id,)).fetchone()
            
            lifetime_value = result[0] if result[0] else 0.0
            
            # Calculate annual revenue from active contracts
            result = conn.execute("""
                SELECT SUM(value) as annual_revenue FROM contracts
                WHERE client_id = ? AND status = 'active'
                AND end_date >= date('now')
            """, (client_id,)).fetchone()
            
            annual_revenue = result[0] if result[0] else 0.0
            
            # Update client record
            conn.execute("""
                UPDATE clients SET 
                    lifetime_value = ?, annual_revenue = ?, updated_at = ?
                WHERE client_id = ?
            """, (lifetime_value, annual_revenue, datetime.now(), client_id))
    
    def _update_satisfaction_score(self, client_id: str, new_score: int):
        """Update client average satisfaction score"""
        with sqlite3.connect(self.db_path) as conn:
            # Get all satisfaction scores
            scores = conn.execute("""
                SELECT satisfaction_score FROM service_visits
                WHERE client_id = ? AND satisfaction_score IS NOT NULL
            """, (client_id,)).fetchall()
            
            if scores:
                avg_score = sum(score[0] for score in scores) / len(scores)
                conn.execute("""
                    UPDATE clients SET average_satisfaction = ?, updated_at = ?
                    WHERE client_id = ?
                """, (avg_score, datetime.now(), client_id))


# Example usage
if __name__ == "__main__":
    # Initialize CRM
    crm = ClientManager()
    
    # Create sample client
    client = Client(
        client_id="CL001",
        company_name="Manhattan Plaza LLC",
        contact_person="Sarah Johnson",
        email="sarah.johnson@manhattanplaza.com",
        phone="212-555-0123",
        address="123 Broadway, Suite 1500",
        zip_code="10001",
        account_manager="Mike Chen",
        tags={"corporate", "high-value", "holiday-lover"}
    )
    
    # Add client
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
    
    # Log service visit
    visit = ServiceVisit(
        visit_id="V001",
        client_id="CL001",
        contract_id="CT001",
        visit_date=date.today(),
        services_performed=["Holiday tree installation", "Lobby garland setup"],
        materials_used=["9ft Fraser Fir", "LED lights", "Custom ornaments"],
        time_spent=4.0,
        technician="Dave Rodriguez",
        satisfaction_score=9,
        notes="Client very happy with tree selection and placement"
    )
    
    crm.log_service_visit(visit)
    
    # Search clients
    results = crm.search_clients("Manhattan")
    print(f"Found {len(results)} clients matching 'Manhattan'")
    
    # Check expiring contracts
    expiring = crm.get_expiring_contracts(60)
    print(f"Found {len(expiring)} contracts expiring in next 60 days")