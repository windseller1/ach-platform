from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List
import uuid

from database import get_db
from schemas import CompanyResponse, CompanyCreate, CompanyLimitResponse, ExpectedFileResponse

router = APIRouter()


@router.post("/", response_model=CompanyResponse)
async def create_company(company: CompanyCreate, db: Session = Depends(get_db)):
    company_id = uuid.uuid4()
    
    db.execute(text("""
        INSERT INTO companies (id, company_name, company_number, address, city, state, zip_code, email)
        VALUES (:id, :company_name, :company_number, :address, :city, :state, :zip_code, :email)
    """), {
        "id": company_id,
        "company_name": company.company_name,
        "company_number": company.company_number,
        "address": company.address,
        "city": company.city,
        "state": company.state,
        "zip_code": company.zip_code,
        "email": company.email
    })
    
    db.execute(text("""
        INSERT INTO company_limits (id, company_id, daily_debit_limit, daily_credit_limit)
        VALUES (:id, :company_id, 0, 0)
    """), {"id": uuid.uuid4(), "company_id": company_id})
    
    db.commit()
    
    result = db.execute(text("SELECT * FROM companies WHERE id = :id"), {"id": company_id}).fetchone()
    
    return CompanyResponse(
        id=result[0],
        company_name=result[1],
        company_number=result[2],
        address=result[3],
        city=result[4],
        state=result[5],
        zip_code=result[6],
        email=result[8],
        created_at=result[9]
    )


@router.get("/", response_model=List[CompanyResponse])
async def get_companies(db: Session = Depends(get_db)):
    result = db.execute(text("SELECT * FROM companies ORDER BY company_name")).fetchall()
    
    return [
        CompanyResponse(
            id=row[0],
            company_name=row[1],
            company_number=row[2],
            address=row[3],
            city=row[4],
            state=row[5],
            zip_code=row[6],
            email=row[8],
            created_at=row[9]
        ) for row in result
    ]


@router.get("/{company_id}", response_model=dict)
async def get_company_details(company_id: str, db: Session = Depends(get_db)):
    company = db.execute(text("SELECT * FROM companies WHERE id = :id"), {"id": company_id}).fetchone()
    
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    
    limits = db.execute(text("SELECT * FROM company_limits WHERE company_id = :id"), {"id": company_id}).fetchone()
    expected_files = db.execute(text("SELECT * FROM expected_files WHERE company_id = :id"), {"id": company_id}).fetchall()
    
    total_debit_today = db.execute(text("""
        SELECT COALESCE(SUM(total_debit), 0) 
        FROM ach_files 
        WHERE company_id = :id AND DATE(upload_date) = CURRENT_DATE
    """), {"id": company_id}).scalar()
    
    total_credit_today = db.execute(text("""
        SELECT COALESCE(SUM(total_credit), 0) 
        FROM ach_files 
        WHERE company_id = :id AND DATE(upload_date) = CURRENT_DATE
    """), {"id": company_id}).scalar()
    
    return {
        "company": {
            "id": company[0],
            "company_name": company[1],
            "company_number": company[2],
            "address": company[3],
            "city": company[4],
            "state": company[5],
            "zip_code": company[6],
            "email": company[8]
        },
        "limits": {
            "daily_debit_limit": float(limits[2]) if limits else 0,
            "daily_credit_limit": float(limits[3]) if limits else 0,
            "warning_threshold_percentage": limits[4] if limits else 80,
            "current_debit_today": float(total_debit_today) if total_debit_today else 0,
            "current_credit_today": float(total_credit_today) if total_credit_today else 0
        },
        "expected_files": [
            {
                "id": ef[0],
                "file_pattern": ef[2],
                "frequency": ef[3],
                "last_expected_date": ef[4],
                "last_received_date": ef[5],
                "status": ef[6]
            } for ef in expected_files
        ]
    }


@router.put("/{company_id}/limits")
async def update_company_limits(
    company_id: str,
    daily_debit_limit: float,
    daily_credit_limit: float,
    warning_threshold_percentage: int = 80,
    db: Session = Depends(get_db)
):
    db.execute(text("""
        UPDATE company_limits 
        SET daily_debit_limit = :daily_debit_limit, 
            daily_credit_limit = :daily_credit_limit,
            warning_threshold_percentage = :warning_threshold_percentage,
            updated_at = NOW()
        WHERE company_id = :company_id
    """), {
        "company_id": company_id,
        "daily_debit_limit": daily_debit_limit,
        "daily_credit_limit": daily_credit_limit,
        "warning_threshold_percentage": warning_threshold_percentage
    })
    
    db.commit()
    
    return {"message": "Limits updated successfully"}


@router.post("/{company_id}/expected-files")
async def add_expected_file(
    company_id: str,
    file_pattern: str,
    frequency: str,
    db: Session = Depends(get_db)
):
    expected_id = uuid.uuid4()
    
    db.execute(text("""
        INSERT INTO expected_files (id, company_id, file_pattern, frequency, last_expected_date, status)
        VALUES (:id, :company_id, :file_pattern, :frequency, CURRENT_DATE, 'pending')
    """), {
        "id": expected_id,
        "company_id": company_id,
        "file_pattern": file_pattern,
        "frequency": frequency
    })
    
    db.commit()
    
    return {"message": "Expected file added successfully", "id": expected_id}