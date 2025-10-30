from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional
import psycopg2
from psycopg2.extras import RealDictCursor
import os

# TODO: Add proper logging configuration
app = FastAPI(
    title="Company Staff Directory",
    description="Internal staff management API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class StaffMember(BaseModel):
    """Staff member data model with validation"""
    staff_id: Optional[int] = Field(None, description="Unique staff identifier")
    full_name: str = Field(..., min_length=2, max_length=150, description="Full name of staff member")
    years_old: int = Field(..., ge=16, le=100, description="Age in years")
    home_address: Optional[str] = Field(None, max_length=500, description="Home address")
    job_title: str = Field(..., min_length=2, max_length=120, description="Current job position")
    
    class Config:
        json_schema_extra = {
            "example": {
                "full_name": "John Smith",
                "years_old": 28,
                "home_address": "123 Main St, City",
                "job_title": "Software Developer"
            }
        }

class StaffRepository:
    def __init__(self):
        # Database connection settings - should be moved to env vars in production
        self.db_config = {
            'host': os.getenv('DB_HOST', 'postgres'),
            'database': os.getenv('DB_NAME', 'company_db'),
            'user': os.getenv('DB_USER', 'postgres'),
            'password': os.getenv('DB_PASSWORD'),  # Now using Kubernetes secrets
            'port': int(os.getenv('DB_PORT', 5432))
        }
        self._initialize_database()
    
    def get_connection(self):
        return psycopg2.connect(**self.db_config)
    
    def _initialize_database(self):
        """Initialize database schema if it doesn't exist"""
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    # Create staff table with proper constraints
                    cur.execute("""
                        CREATE TABLE IF NOT EXISTS staff_members (
                            staff_id SERIAL PRIMARY KEY,
                            full_name VARCHAR(150) NOT NULL UNIQUE,
                            years_old INTEGER CHECK (years_old >= 16 AND years_old <= 100),
                            home_address TEXT,
                            job_title VARCHAR(120) NOT NULL,
                            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                        )
                    """)
                    conn.commit()
        except Exception as e:
            # In production, use proper logging instead of print
            print(f"Database initialization failed: {e}")
            if not os.getenv('DB_PASSWORD'):
                print("WARNING: DB_PASSWORD not set - check Kubernetes secrets")
            raise
    
    def save_staff(self, staff: StaffMember) -> StaffMember:
        try:
            with self.get_connection() as conn:
                with conn.cursor(cursor_factory=RealDictCursor) as cur:
                    cur.execute("""
                        INSERT INTO staff_members (full_name, years_old, home_address, job_title)
                        VALUES (%s, %s, %s, %s) RETURNING staff_id
                    """, (staff.full_name, staff.years_old, staff.home_address, staff.job_title))
                    result = cur.fetchone()
                    staff.staff_id = result['staff_id']
                    conn.commit()
            return staff
        except psycopg2.IntegrityError as e:
            if 'unique constraint' in str(e).lower():
                raise HTTPException(status_code=400, detail=f"Staff member with name '{staff.full_name}' already exists")
            raise HTTPException(status_code=500, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    def get_all_staff(self) -> List[StaffMember]:
        try:
            with self.get_connection() as conn:
                with conn.cursor(cursor_factory=RealDictCursor) as cur:
                    cur.execute("SELECT * FROM staff_members")
                    rows = cur.fetchall()
                    return [StaffMember(**row) for row in rows]
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    def get_staff_by_id(self, staff_id: int) -> Optional[StaffMember]:
        try:
            with self.get_connection() as conn:
                with conn.cursor(cursor_factory=RealDictCursor) as cur:
                    cur.execute("SELECT * FROM staff_members WHERE staff_id = %s", (staff_id,))
                    row = cur.fetchone()
                    return StaffMember(**row) if row else None
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    def update_staff(self, staff_id: int, staff: StaffMember) -> StaffMember:
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        UPDATE staff_members SET full_name = %s, years_old = %s, home_address = %s, job_title = %s
                        WHERE staff_id = %s
                    """, (staff.full_name, staff.years_old, staff.home_address, staff.job_title, staff_id))
                    conn.commit()
                    staff.staff_id = staff_id
            return staff
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    def delete_staff(self, staff_id: int) -> bool:
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("DELETE FROM staff_members WHERE staff_id = %s", (staff_id,))
                    deleted_count = cur.rowcount
                    conn.commit()
                    return deleted_count > 0
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

staff_repo = StaffRepository()

@app.get("/", tags=["health"])
def health_check():
    """Basic health check endpoint"""
    return {
        "service": "Company Staff Directory API", 
        "status": "operational",
        "version": "1.0.0"
    }

@app.get("/staff", response_model=List[StaffMember], tags=["staff"])
def list_all_staff():
    """Retrieve all staff members from the database"""
    return staff_repo.get_all_staff()

@app.get("/staff/{staff_id}", response_model=StaffMember, tags=["staff"])
def get_staff_member(staff_id: int):
    """Get a specific staff member by ID"""
    staff = staff_repo.get_staff_by_id(staff_id)
    if not staff:
        raise HTTPException(status_code=404, detail="Staff member not found")
    return staff

@app.post("/staff", response_model=StaffMember, status_code=201, tags=["staff"])
def create_staff_member(staff: StaffMember):
    """Add a new staff member"""
    return staff_repo.save_staff(staff)

@app.put("/staff/{staff_id}", response_model=StaffMember, tags=["staff"])
def update_staff_member(staff_id: int, staff: StaffMember):
    """Update an existing staff member"""
    existing = staff_repo.get_staff_by_id(staff_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Staff member not found")
    return staff_repo.update_staff(staff_id, staff)

@app.delete("/staff/{staff_id}", tags=["staff"])
def delete_staff_member(staff_id: int):
    """Delete a staff member"""
    existing = staff_repo.get_staff_by_id(staff_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Staff member not found")
    
    deleted = staff_repo.delete_staff(staff_id)
    if deleted:
        return {"message": "Staff member deleted successfully"}
    else:
        raise HTTPException(status_code=500, detail="Failed to delete staff member")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)