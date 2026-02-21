"""
Cambridge NY Service Visit Logger
=================================

Service visit logging system for recording work performed, materials used,
issues found, and generating client-facing service reports.
"""

from dataclasses import dataclass, field
from datetime import datetime, date, timedelta
from typing import Dict, List, Optional, Tuple
from enum import Enum
import json
import sqlite3
import uuid
from pathlib import Path


class ServiceType(Enum):
    LANDSCAPING = "landscaping"
    HOLIDAY_DECOR = "holiday_decor"
    PLANTS = "plants"
    LOBBY_FLOWERS = "lobby_flowers"
    MAINTENANCE = "maintenance"
    EMERGENCY_REPAIR = "emergency_repair"
    CONSULTATION = "consultation"


class IssuesSeverity(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class VisitStatus(Enum):
    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    RESCHEDULED = "rescheduled"


@dataclass
class Material:
    """Material used in service visit"""
    material_id: str
    name: str
    quantity: float
    unit: str  # "pieces", "pounds", "gallons", etc.
    cost_per_unit: float
    total_cost: float
    supplier: str = ""
    notes: str = ""


@dataclass
class Issue:
    """Issue found during service visit"""
    issue_id: str
    description: str
    severity: IssuesSeverity
    location: str
    recommended_action: str
    estimated_cost: float = 0.0
    urgent: bool = False
    photo_references: List[str] = field(default_factory=list)
    resolved: bool = False
    resolution_notes: str = ""


@dataclass
class ServiceTask:
    """Individual task performed during visit"""
    task_id: str
    description: str
    service_type: ServiceType
    time_spent: float  # hours
    completed: bool = True
    notes: str = ""


@dataclass
class Photo:
    """Photo documentation"""
    photo_id: str
    filename: str
    filepath: str
    description: str
    photo_type: str  # "before", "after", "issue", "work_in_progress", "completed"
    timestamp: datetime = field(default_factory=datetime.now)
    location: str = ""


@dataclass
class ServiceVisit:
    """Complete service visit record"""
    visit_id: str
    client_id: str
    client_name: str
    contract_id: str
    visit_date: date
    scheduled_time: str
    actual_start_time: Optional[datetime] = None
    actual_end_time: Optional[datetime] = None
    
    # Team and service details
    technicians: List[str] = field(default_factory=list)
    service_types: List[ServiceType] = field(default_factory=list)
    
    # Work performed
    tasks_performed: List[ServiceTask] = field(default_factory=list)
    materials_used: List[Material] = field(default_factory=list)
    issues_found: List[Issue] = field(default_factory=list)
    
    # Documentation
    photos: List[Photo] = field(default_factory=list)
    before_photos: List[str] = field(default_factory=list)
    after_photos: List[str] = field(default_factory=list)
    
    # Client interaction
    client_present: bool = False
    client_contact_person: str = ""
    client_satisfaction_score: Optional[int] = None  # 1-10 scale
    client_feedback: str = ""
    
    # Administrative
    total_time_spent: float = 0.0  # calculated from tasks
    total_material_cost: float = 0.0  # calculated from materials
    weather_conditions: str = ""
    access_notes: str = ""
    
    # Follow-up
    follow_up_required: bool = False
    follow_up_date: Optional[date] = None
    follow_up_notes: str = ""
    
    # Status and metadata
    status: VisitStatus = VisitStatus.SCHEDULED
    visit_notes: str = ""
    internal_notes: str = ""
    
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    
    def __post_init__(self):
        """Calculate totals after initialization"""
        self.total_time_spent = sum(task.time_spent for task in self.tasks_performed)
        self.total_material_cost = sum(material.total_cost for material in self.materials_used)


@dataclass
class ServiceReport:
    """Client-facing service report"""
    report_id: str
    visit: ServiceVisit
    report_date: datetime = field(default_factory=datetime.now)
    
    # Report sections
    executive_summary: str = ""
    work_completed: List[str] = field(default_factory=list)
    materials_summary: List[str] = field(default_factory=list)
    issues_summary: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    next_visit_notes: str = ""
    
    # Professional presentation
    include_photos: bool = True
    include_material_costs: bool = False  # Usually internal only
    formatted_for_client: bool = True


class ServiceLogger:
    """
    Cambridge NY Service Visit Logger
    
    Comprehensive service visit tracking with photo documentation,
    issue logging, and client report generation.
    """
    
    def __init__(self, db_path: str = "cambridge_service_logs.db"):
        self.db_path = Path(db_path)
        self.init_database()
    
    def init_database(self):
        """Initialize SQLite database for service logging"""
        with sqlite3.connect(self.db_path) as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS service_visits (
                    visit_id TEXT PRIMARY KEY,
                    client_id TEXT NOT NULL,
                    client_name TEXT NOT NULL,
                    contract_id TEXT,
                    visit_date DATE NOT NULL,
                    scheduled_time TEXT,
                    actual_start_time TIMESTAMP,
                    actual_end_time TIMESTAMP,
                    technicians TEXT,
                    service_types TEXT,
                    client_present BOOLEAN DEFAULT FALSE,
                    client_contact_person TEXT,
                    client_satisfaction_score INTEGER,
                    client_feedback TEXT,
                    total_time_spent REAL DEFAULT 0.0,
                    total_material_cost REAL DEFAULT 0.0,
                    weather_conditions TEXT,
                    access_notes TEXT,
                    follow_up_required BOOLEAN DEFAULT FALSE,
                    follow_up_date DATE,
                    follow_up_notes TEXT,
                    status TEXT DEFAULT 'scheduled',
                    visit_notes TEXT,
                    internal_notes TEXT,
                    created_at TIMESTAMP,
                    updated_at TIMESTAMP
                );
                
                CREATE TABLE IF NOT EXISTS service_tasks (
                    task_id TEXT PRIMARY KEY,
                    visit_id TEXT NOT NULL,
                    description TEXT NOT NULL,
                    service_type TEXT NOT NULL,
                    time_spent REAL NOT NULL,
                    completed BOOLEAN DEFAULT TRUE,
                    notes TEXT,
                    FOREIGN KEY (visit_id) REFERENCES service_visits(visit_id)
                );
                
                CREATE TABLE IF NOT EXISTS materials_used (
                    material_id TEXT PRIMARY KEY,
                    visit_id TEXT NOT NULL,
                    name TEXT NOT NULL,
                    quantity REAL NOT NULL,
                    unit TEXT NOT NULL,
                    cost_per_unit REAL NOT NULL,
                    total_cost REAL NOT NULL,
                    supplier TEXT,
                    notes TEXT,
                    FOREIGN KEY (visit_id) REFERENCES service_visits(visit_id)
                );
                
                CREATE TABLE IF NOT EXISTS issues_found (
                    issue_id TEXT PRIMARY KEY,
                    visit_id TEXT NOT NULL,
                    description TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    location TEXT,
                    recommended_action TEXT,
                    estimated_cost REAL DEFAULT 0.0,
                    urgent BOOLEAN DEFAULT FALSE,
                    photo_references TEXT,
                    resolved BOOLEAN DEFAULT FALSE,
                    resolution_notes TEXT,
                    FOREIGN KEY (visit_id) REFERENCES service_visits(visit_id)
                );
                
                CREATE TABLE IF NOT EXISTS visit_photos (
                    photo_id TEXT PRIMARY KEY,
                    visit_id TEXT NOT NULL,
                    filename TEXT NOT NULL,
                    filepath TEXT NOT NULL,
                    description TEXT,
                    photo_type TEXT NOT NULL,
                    timestamp TIMESTAMP,
                    location TEXT,
                    FOREIGN KEY (visit_id) REFERENCES service_visits(visit_id)
                );
                
                CREATE INDEX IF NOT EXISTS idx_visit_date ON service_visits(visit_date);
                CREATE INDEX IF NOT EXISTS idx_client_visits ON service_visits(client_id);
                CREATE INDEX IF NOT EXISTS idx_technician_visits ON service_visits(technicians);
                CREATE INDEX IF NOT EXISTS idx_follow_up ON service_visits(follow_up_required, follow_up_date);
            """)
    
    def create_service_visit(self, visit: ServiceVisit) -> str:
        """Create a new service visit record"""
        with sqlite3.connect(self.db_path) as conn:
            # Insert main visit record
            conn.execute("""
                INSERT INTO service_visits (
                    visit_id, client_id, client_name, contract_id, visit_date,
                    scheduled_time, actual_start_time, actual_end_time,
                    technicians, service_types, client_present, client_contact_person,
                    client_satisfaction_score, client_feedback, total_time_spent,
                    total_material_cost, weather_conditions, access_notes,
                    follow_up_required, follow_up_date, follow_up_notes,
                    status, visit_notes, internal_notes, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                visit.visit_id, visit.client_id, visit.client_name, visit.contract_id,
                visit.visit_date, visit.scheduled_time, visit.actual_start_time,
                visit.actual_end_time, json.dumps(visit.technicians),
                json.dumps([st.value for st in visit.service_types]),
                visit.client_present, visit.client_contact_person,
                visit.client_satisfaction_score, visit.client_feedback,
                visit.total_time_spent, visit.total_material_cost,
                visit.weather_conditions, visit.access_notes,
                visit.follow_up_required, visit.follow_up_date, visit.follow_up_notes,
                visit.status.value, visit.visit_notes, visit.internal_notes,
                visit.created_at, visit.updated_at
            ))
            
            # Insert tasks
            for task in visit.tasks_performed:
                conn.execute("""
                    INSERT INTO service_tasks (
                        task_id, visit_id, description, service_type,
                        time_spent, completed, notes
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    task.task_id, visit.visit_id, task.description,
                    task.service_type.value, task.time_spent, task.completed, task.notes
                ))
            
            # Insert materials
            for material in visit.materials_used:
                conn.execute("""
                    INSERT INTO materials_used (
                        material_id, visit_id, name, quantity, unit,
                        cost_per_unit, total_cost, supplier, notes
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    material.material_id, visit.visit_id, material.name,
                    material.quantity, material.unit, material.cost_per_unit,
                    material.total_cost, material.supplier, material.notes
                ))
            
            # Insert issues
            for issue in visit.issues_found:
                conn.execute("""
                    INSERT INTO issues_found (
                        issue_id, visit_id, description, severity, location,
                        recommended_action, estimated_cost, urgent,
                        photo_references, resolved, resolution_notes
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    issue.issue_id, visit.visit_id, issue.description,
                    issue.severity.value, issue.location, issue.recommended_action,
                    issue.estimated_cost, issue.urgent,
                    json.dumps(issue.photo_references), issue.resolved, issue.resolution_notes
                ))
            
            # Insert photos
            for photo in visit.photos:
                conn.execute("""
                    INSERT INTO visit_photos (
                        photo_id, visit_id, filename, filepath, description,
                        photo_type, timestamp, location
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    photo.photo_id, visit.visit_id, photo.filename, photo.filepath,
                    photo.description, photo.photo_type, photo.timestamp, photo.location
                ))
        
        return visit.visit_id
    
    def get_service_visit(self, visit_id: str) -> Optional[ServiceVisit]:
        """Retrieve complete service visit by ID"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            
            # Get main visit record
            visit_row = conn.execute(
                "SELECT * FROM service_visits WHERE visit_id = ?", (visit_id,)
            ).fetchone()
            
            if not visit_row:
                return None
            
            # Get related records
            tasks = self._get_visit_tasks(conn, visit_id)
            materials = self._get_visit_materials(conn, visit_id)
            issues = self._get_visit_issues(conn, visit_id)
            photos = self._get_visit_photos(conn, visit_id)
            
            visit = ServiceVisit(
                visit_id=visit_row['visit_id'],
                client_id=visit_row['client_id'],
                client_name=visit_row['client_name'],
                contract_id=visit_row['contract_id'],
                visit_date=date.fromisoformat(visit_row['visit_date']),
                scheduled_time=visit_row['scheduled_time'],
                actual_start_time=datetime.fromisoformat(visit_row['actual_start_time']) if visit_row['actual_start_time'] else None,
                actual_end_time=datetime.fromisoformat(visit_row['actual_end_time']) if visit_row['actual_end_time'] else None,
                technicians=json.loads(visit_row['technicians']) if visit_row['technicians'] else [],
                service_types=[ServiceType(st) for st in json.loads(visit_row['service_types'])] if visit_row['service_types'] else [],
                tasks_performed=tasks,
                materials_used=materials,
                issues_found=issues,
                photos=photos,
                client_present=bool(visit_row['client_present']),
                client_contact_person=visit_row['client_contact_person'] or '',
                client_satisfaction_score=visit_row['client_satisfaction_score'],
                client_feedback=visit_row['client_feedback'] or '',
                total_time_spent=visit_row['total_time_spent'],
                total_material_cost=visit_row['total_material_cost'],
                weather_conditions=visit_row['weather_conditions'] or '',
                access_notes=visit_row['access_notes'] or '',
                follow_up_required=bool(visit_row['follow_up_required']),
                follow_up_date=date.fromisoformat(visit_row['follow_up_date']) if visit_row['follow_up_date'] else None,
                follow_up_notes=visit_row['follow_up_notes'] or '',
                status=VisitStatus(visit_row['status']),
                visit_notes=visit_row['visit_notes'] or '',
                internal_notes=visit_row['internal_notes'] or '',
                created_at=datetime.fromisoformat(visit_row['created_at']) if visit_row['created_at'] else datetime.now(),
                updated_at=datetime.fromisoformat(visit_row['updated_at']) if visit_row['updated_at'] else datetime.now()
            )
            
            return visit
    
    def update_service_visit(self, visit: ServiceVisit) -> bool:
        """Update existing service visit"""
        visit.updated_at = datetime.now()
        
        with sqlite3.connect(self.db_path) as conn:
            # Update main record
            result = conn.execute("""
                UPDATE service_visits SET
                    client_name = ?, contract_id = ?, visit_date = ?,
                    scheduled_time = ?, actual_start_time = ?, actual_end_time = ?,
                    technicians = ?, service_types = ?, client_present = ?,
                    client_contact_person = ?, client_satisfaction_score = ?,
                    client_feedback = ?, total_time_spent = ?, total_material_cost = ?,
                    weather_conditions = ?, access_notes = ?, follow_up_required = ?,
                    follow_up_date = ?, follow_up_notes = ?, status = ?,
                    visit_notes = ?, internal_notes = ?, updated_at = ?
                WHERE visit_id = ?
            """, (
                visit.client_name, visit.contract_id, visit.visit_date,
                visit.scheduled_time, visit.actual_start_time, visit.actual_end_time,
                json.dumps(visit.technicians), json.dumps([st.value for st in visit.service_types]),
                visit.client_present, visit.client_contact_person, visit.client_satisfaction_score,
                visit.client_feedback, visit.total_time_spent, visit.total_material_cost,
                visit.weather_conditions, visit.access_notes, visit.follow_up_required,
                visit.follow_up_date, visit.follow_up_notes, visit.status.value,
                visit.visit_notes, visit.internal_notes, visit.updated_at, visit.visit_id
            ))
            
            # Delete and recreate related records (simpler than complex updates)
            conn.execute("DELETE FROM service_tasks WHERE visit_id = ?", (visit.visit_id,))
            conn.execute("DELETE FROM materials_used WHERE visit_id = ?", (visit.visit_id,))
            conn.execute("DELETE FROM issues_found WHERE visit_id = ?", (visit.visit_id,))
            conn.execute("DELETE FROM visit_photos WHERE visit_id = ?", (visit.visit_id,))
            
            # Re-insert related records
            visit_copy = ServiceVisit(**visit.__dict__)
            visit_copy.visit_id = visit.visit_id  # Ensure ID stays same
            self._insert_related_records(conn, visit_copy)
            
            return result.rowcount > 0
    
    def get_client_visits(self, client_id: str, start_date: Optional[date] = None,
                         end_date: Optional[date] = None) -> List[ServiceVisit]:
        """Get all service visits for a client within date range"""
        conditions = ["client_id = ?"]
        params = [client_id]
        
        if start_date:
            conditions.append("visit_date >= ?")
            params.append(start_date)
        
        if end_date:
            conditions.append("visit_date <= ?")
            params.append(end_date)
        
        where_clause = " AND ".join(conditions)
        
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(f"""
                SELECT visit_id FROM service_visits 
                WHERE {where_clause}
                ORDER BY visit_date DESC
            """, params).fetchall()
        
        visits = []
        for row in rows:
            visit = self.get_service_visit(row['visit_id'])
            if visit:
                visits.append(visit)
        
        return visits
    
    def get_technician_visits(self, technician_name: str, visit_date: date) -> List[ServiceVisit]:
        """Get all visits for a technician on a specific date"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute("""
                SELECT visit_id FROM service_visits 
                WHERE technicians LIKE ? AND visit_date = ?
                ORDER BY scheduled_time
            """, (f'%{technician_name}%', visit_date)).fetchall()
        
        visits = []
        for row in rows:
            visit = self.get_service_visit(row['visit_id'])
            if visit:
                visits.append(visit)
        
        return visits
    
    def get_follow_up_required(self, days_ahead: int = 7) -> List[ServiceVisit]:
        """Get visits that require follow-up within specified days"""
        cutoff_date = date.today() + timedelta(days=days_ahead)
        
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute("""
                SELECT visit_id FROM service_visits 
                WHERE follow_up_required = TRUE 
                AND follow_up_date <= ?
                ORDER BY follow_up_date
            """, (cutoff_date,)).fetchall()
        
        visits = []
        for row in rows:
            visit = self.get_service_visit(row['visit_id'])
            if visit:
                visits.append(visit)
        
        return visits
    
    def get_unresolved_issues(self, client_id: Optional[str] = None) -> List[Issue]:
        """Get all unresolved issues, optionally filtered by client"""
        conditions = ["resolved = FALSE"]
        params = []
        
        if client_id:
            conditions.append("sv.client_id = ?")
            params.append(client_id)
        
        where_clause = " AND ".join(conditions)
        
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(f"""
                SELECT i.* FROM issues_found i
                JOIN service_visits sv ON i.visit_id = sv.visit_id
                WHERE {where_clause}
                ORDER BY i.severity DESC, sv.visit_date DESC
            """, params).fetchall()
        
        issues = []
        for row in rows:
            issue = Issue(
                issue_id=row['issue_id'],
                description=row['description'],
                severity=IssuesSeverity(row['severity']),
                location=row['location'] or '',
                recommended_action=row['recommended_action'] or '',
                estimated_cost=row['estimated_cost'] or 0.0,
                urgent=bool(row['urgent']),
                photo_references=json.loads(row['photo_references']) if row['photo_references'] else [],
                resolved=bool(row['resolved']),
                resolution_notes=row['resolution_notes'] or ''
            )
            issues.append(issue)
        
        return issues
    
    def generate_service_report(self, visit_id: str) -> ServiceReport:
        """Generate client-facing service report"""
        visit = self.get_service_visit(visit_id)
        if not visit:
            raise ValueError(f"Visit {visit_id} not found")
        
        report = ServiceReport(
            report_id=f"RPT-{uuid.uuid4().hex[:8].upper()}",
            visit=visit
        )
        
        # Generate executive summary
        report.executive_summary = self._generate_executive_summary(visit)
        
        # Compile work completed
        report.work_completed = [
            f"{task.description} ({task.time_spent:.1f} hours)"
            for task in visit.tasks_performed
        ]
        
        # Summarize materials (without costs for client report)
        report.materials_summary = [
            f"{material.name}: {material.quantity} {material.unit}"
            for material in visit.materials_used
        ]
        
        # Summarize issues (client-appropriate language)
        report.issues_summary = [
            f"{issue.location}: {issue.description} - {issue.recommended_action}"
            for issue in visit.issues_found
        ]
        
        # Generate recommendations
        report.recommendations = self._generate_recommendations(visit)
        
        # Next visit information
        if visit.follow_up_required and visit.follow_up_date:
            report.next_visit_notes = f"Follow-up visit scheduled for {visit.follow_up_date.strftime('%B %d, %Y')}: {visit.follow_up_notes}"
        
        return report
    
    def _get_visit_tasks(self, conn, visit_id: str) -> List[ServiceTask]:
        """Get tasks for a visit from database connection"""
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT * FROM service_tasks WHERE visit_id = ?", (visit_id,)
        ).fetchall()
        
        tasks = []
        for row in rows:
            task = ServiceTask(
                task_id=row['task_id'],
                description=row['description'],
                service_type=ServiceType(row['service_type']),
                time_spent=row['time_spent'],
                completed=bool(row['completed']),
                notes=row['notes'] or ''
            )
            tasks.append(task)
        
        return tasks
    
    def _get_visit_materials(self, conn, visit_id: str) -> List[Material]:
        """Get materials for a visit from database connection"""
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT * FROM materials_used WHERE visit_id = ?", (visit_id,)
        ).fetchall()
        
        materials = []
        for row in rows:
            material = Material(
                material_id=row['material_id'],
                name=row['name'],
                quantity=row['quantity'],
                unit=row['unit'],
                cost_per_unit=row['cost_per_unit'],
                total_cost=row['total_cost'],
                supplier=row['supplier'] or '',
                notes=row['notes'] or ''
            )
            materials.append(material)
        
        return materials
    
    def _get_visit_issues(self, conn, visit_id: str) -> List[Issue]:
        """Get issues for a visit from database connection"""
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT * FROM issues_found WHERE visit_id = ?", (visit_id,)
        ).fetchall()
        
        issues = []
        for row in rows:
            issue = Issue(
                issue_id=row['issue_id'],
                description=row['description'],
                severity=IssuesSeverity(row['severity']),
                location=row['location'] or '',
                recommended_action=row['recommended_action'] or '',
                estimated_cost=row['estimated_cost'] or 0.0,
                urgent=bool(row['urgent']),
                photo_references=json.loads(row['photo_references']) if row['photo_references'] else [],
                resolved=bool(row['resolved']),
                resolution_notes=row['resolution_notes'] or ''
            )
            issues.append(issue)
        
        return issues
    
    def _get_visit_photos(self, conn, visit_id: str) -> List[Photo]:
        """Get photos for a visit from database connection"""
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT * FROM visit_photos WHERE visit_id = ?", (visit_id,)
        ).fetchall()
        
        photos = []
        for row in rows:
            photo = Photo(
                photo_id=row['photo_id'],
                filename=row['filename'],
                filepath=row['filepath'],
                description=row['description'] or '',
                photo_type=row['photo_type'],
                timestamp=datetime.fromisoformat(row['timestamp']) if row['timestamp'] else datetime.now(),
                location=row['location'] or ''
            )
            photos.append(photo)
        
        return photos
    
    def _generate_executive_summary(self, visit: ServiceVisit) -> str:
        """Generate executive summary for service report"""
        visit_date_str = visit.visit_date.strftime("%B %d, %Y")
        technician_list = ", ".join(visit.technicians)
        service_types = ", ".join(st.value.replace("_", " ").title() for st in visit.service_types)
        
        summary = f"Service visit completed on {visit_date_str} by {technician_list}. "
        summary += f"Services performed: {service_types}. "
        summary += f"Total time on site: {visit.total_time_spent:.1f} hours. "
        
        if visit.issues_found:
            summary += f"Identified {len(visit.issues_found)} item(s) requiring attention. "
        
        if visit.client_satisfaction_score:
            summary += f"Client satisfaction score: {visit.client_satisfaction_score}/10. "
        
        return summary
    
    def _generate_recommendations(self, visit: ServiceVisit) -> List[str]:
        """Generate recommendations based on visit findings"""
        recommendations = []
        
        # Based on issues found
        critical_issues = [i for i in visit.issues_found if i.severity == IssuesSeverity.CRITICAL]
        if critical_issues:
            recommendations.append("Schedule immediate follow-up for critical issues identified")
        
        high_issues = [i for i in visit.issues_found if i.severity == IssuesSeverity.HIGH]
        if high_issues:
            recommendations.append("Address high-priority maintenance items within 2 weeks")
        
        # Based on service types
        plant_services = [st for st in visit.service_types if st in [ServiceType.PLANTS, ServiceType.MAINTENANCE]]
        if plant_services and not visit.follow_up_required:
            recommendations.append("Continue regular maintenance schedule for optimal plant health")
        
        if ServiceType.HOLIDAY_DECOR in visit.service_types:
            recommendations.append("Schedule takedown service for end of season")
        
        # General recommendations
        if visit.total_time_spent > 6:
            recommendations.append("Consider scheduling more frequent, shorter visits for better maintenance")
        
        if visit.client_satisfaction_score and visit.client_satisfaction_score < 8:
            recommendations.append("Review service delivery to address client concerns")
        
        return recommendations if recommendations else ["Continue current maintenance schedule"]


# Example usage
if __name__ == "__main__":
    # Initialize service logger
    logger = ServiceLogger()
    
    # Create sample service visit
    visit = ServiceVisit(
        visit_id=f"SV-{uuid.uuid4().hex[:8].upper()}",
        client_id="CL001",
        client_name="Manhattan Plaza LLC",
        contract_id="CT001",
        visit_date=date.today(),
        scheduled_time="10:00 AM",
        actual_start_time=datetime.now().replace(hour=10, minute=5),
        actual_end_time=datetime.now().replace(hour=13, minute=30),
        technicians=["Dave Rodriguez", "Maria Santos"],
        service_types=[ServiceType.HOLIDAY_DECOR, ServiceType.MAINTENANCE]
    )
    
    # Add tasks performed
    visit.tasks_performed = [
        ServiceTask(
            task_id=f"TASK-{uuid.uuid4().hex[:6]}",
            description="Installed 9-foot Fraser Fir holiday tree with LED lighting",
            service_type=ServiceType.HOLIDAY_DECOR,
            time_spent=2.5,
            notes="Client requested warm white LEDs only"
        ),
        ServiceTask(
            task_id=f"TASK-{uuid.uuid4().hex[:6]}",
            description="Watered and inspected all lobby plants",
            service_type=ServiceType.MAINTENANCE,
            time_spent=1.0,
            notes="All plants in good condition"
        )
    ]
    
    # Add materials used
    visit.materials_used = [
        Material(
            material_id=f"MAT-{uuid.uuid4().hex[:6]}",
            name="9ft Fraser Fir Christmas Tree",
            quantity=1,
            unit="piece",
            cost_per_unit=120.00,
            total_cost=120.00,
            supplier="Vermont Tree Farm"
        ),
        Material(
            material_id=f"MAT-{uuid.uuid4().hex[:6]}",
            name="LED String Lights",
            quantity=500,
            unit="lights",
            cost_per_unit=0.25,
            total_cost=125.00,
            supplier="Commercial Lighting Supply"
        )
    ]
    
    # Add issues found (none in this case)
    visit.client_present = True
    visit.client_contact_person = "Sarah Johnson"
    visit.client_satisfaction_score = 9
    visit.client_feedback = "Beautiful tree selection and professional installation"
    visit.status = VisitStatus.COMPLETED
    
    # Log the visit
    visit_id = logger.create_service_visit(visit)
    print(f"Logged service visit: {visit_id}")
    
    # Generate service report
    report = logger.generate_service_report(visit_id)
    print(f"Generated report: {report.report_id}")
    print(f"Executive Summary: {report.executive_summary}")
    print(f"Work Completed: {report.work_completed}")
    print(f"Recommendations: {report.recommendations}")
    
    # Check for follow-ups needed
    follow_ups = logger.get_follow_up_required()
    print(f"Follow-ups needed: {len(follow_ups)}")
    
    # Check unresolved issues
    issues = logger.get_unresolved_issues()
    print(f"Unresolved issues: {len(issues)}")