from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List, Optional

from database import get_db

router = APIRouter()


@router.get("/transactions")
async def search_transactions(
    individual_name: Optional[str] = None,
    dfi_account_number: Optional[str] = None,
    amount_min: Optional[float] = None,
    amount_max: Optional[float] = None,
    file_id: Optional[str] = None,
    company_id: Optional[str] = None,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    query = """
        SELECT e.id, e.file_id, e.transaction_code, e.receiving_dfi_id, 
               e.dfi_account_number, e.amount, e.individual_name, 
               e.individual_identification_number, e.trace_number, e.created_at,
               f.file_name, c.company_name
        FROM ach_entry_ppd_details e
        JOIN ach_files f ON e.file_id = f.id
        LEFT JOIN companies c ON f.company_id = c.id
        WHERE 1=1
    """
    params = {"limit": limit}
    
    if individual_name:
        query += " AND e.individual_name ILIKE :individual_name"
        params["individual_name"] = f"%{individual_name}%"
    
    if dfi_account_number:
        query += " AND e.dfi_account_number LIKE :dfi_account_number"
        params["dfi_account_number"] = f"%{dfi_account_number}%"
    
    if amount_min is not None:
        query += " AND e.amount >= :amount_min"
        params["amount_min"] = amount_min
    
    if amount_max is not None:
        query += " AND e.amount <= :amount_max"
        params["amount_max"] = amount_max
    
    if file_id:
        query += " AND e.file_id = :file_id"
        params["file_id"] = file_id
    
    if company_id:
        query += " AND f.company_id = :company_id"
        params["company_id"] = company_id
    
    query += " ORDER BY e.created_at DESC LIMIT :limit"
    
    result = db.execute(text(query), params).fetchall()
    
    return {
        "total": len(result),
        "transactions": [
            {
                "id": str(row[0]),
                "file_id": str(row[1]),
                "transaction_code": row[2],
                "receiving_dfi_id": row[3],
                "dfi_account_number": row[4],
                "amount": float(row[5]) if row[5] else 0,
                "individual_name": row[6],
                "individual_identification_number": row[7],
                "trace_number": row[8],
                "created_at": row[9].isoformat() if row[9] else None,
                "file_name": row[10],
                "company_name": row[11]
            } for row in result
        ]
    }


@router.get("/files")
async def search_files(
    file_name: Optional[str] = None,
    status: Optional[str] = None,
    company_id: Optional[str] = None,
    has_exceptions: bool = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    query = """
        SELECT f.id, f.file_name, f.upload_date, f.total_debit, f.total_credit,
               f.status, f.has_exceptions, f.is_iat, f.record_count, f.batch_count,
               c.company_name
        FROM ach_files f
        LEFT JOIN companies c ON f.company_id = c.id
        WHERE 1=1
    """
    params = {"limit": limit}
    
    if file_name:
        query += " AND f.file_name ILIKE :file_name"
        params["file_name"] = f"%{file_name}%"
    
    if status:
        query += " AND f.status = :status"
        params["status"] = status
    
    if company_id:
        query += " AND f.company_id = :company_id"
        params["company_id"] = company_id
    
    if has_exceptions is not None:
        query += " AND f.has_exceptions = :has_exceptions"
        params["has_exceptions"] = has_exceptions
    
    if start_date:
        query += " AND f.upload_date >= :start_date"
        params["start_date"] = start_date
    
    if end_date:
        query += " AND f.upload_date <= :end_date"
        params["end_date"] = end_date
    
    query += " ORDER BY f.upload_date DESC LIMIT :limit"
    
    result = db.execute(text(query), params).fetchall()
    
    return {
        "total": len(result),
        "files": [
            {
                "id": str(row[0]),
                "file_name": row[1],
                "upload_date": row[2].isoformat() if row[2] else None,
                "total_debit": float(row[3]) if row[3] else 0,
                "total_credit": float(row[4]) if row[4] else 0,
                "status": row[5],
                "has_exceptions": row[6],
                "is_iat": row[7],
                "record_count": row[8],
                "batch_count": row[9],
                "company_name": row[10]
            } for row in result
        ]
    }