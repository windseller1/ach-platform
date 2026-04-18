from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List
import uuid
from datetime import datetime

from database import get_db
from schemas import ExceptionResponse

router = APIRouter()


@router.get("/", response_model=List[ExceptionResponse])
async def get_exceptions(
    resolved: bool = None,
    severity: str = None,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    query = "SELECT * FROM ach_exceptions WHERE 1=1"
    params = {"limit": limit}
    
    if resolved is not None:
        query += " AND resolved = :resolved"
        params["resolved"] = resolved
    
    if severity:
        query += " AND severity = :severity"
        params["severity"] = severity
    
    query += " ORDER BY created_at DESC LIMIT :limit"
    
    result = db.execute(text(query), params).fetchall()
    
    return [
        ExceptionResponse(
            id=row[0],
            file_id=row[1],
            exception_type=row[2],
            exception_message=row[3],
            line_number=row[4],
            raw_record=row[5],
            severity=row[6],
            resolved=row[7],
            created_at=row[9]
        ) for row in result
    ]


@router.get("/{exception_id}")
async def get_exception_detail(exception_id: str, db: Session = Depends(get_db)):
    result = db.execute(text("SELECT * FROM ach_exceptions WHERE id = :id"), {"id": exception_id}).fetchone()
    
    if not result:
        raise HTTPException(status_code=404, detail="Exception not found")
    
    file_info = db.execute(text("SELECT file_name FROM ach_files WHERE id = :id"), {"id": result[1]}).fetchone()
    
    return {
        "id": result[0],
        "file_id": result[1],
        "file_name": file_info[0] if file_info else "Unknown",
        "exception_type": result[2],
        "exception_message": result[3],
        "line_number": result[4],
        "raw_record": result[5],
        "severity": result[6],
        "resolved": result[7],
        "resolved_at": result[8],
        "created_at": result[9]
    }


@router.put("/{exception_id}/resolve")
async def resolve_exception(exception_id: str, db: Session = Depends(get_db)):
    db.execute(text("""
        UPDATE ach_exceptions 
        SET resolved = true, resolved_at = NOW() 
        WHERE id = :id
    """), {"id": exception_id})
    
    db.commit()
    
    return {"message": "Exception resolved successfully"}


@router.put("/{exception_id}/unresolve")
async def unresolve_exception(exception_id: str, db: Session = Depends(get_db)):
    db.execute(text("""
        UPDATE ach_exceptions 
        SET resolved = false, resolved_at = NULL 
        WHERE id = :id
    """), {"id": exception_id})
    
    db.commit()
    
    return {"message": "Exception unresolved successfully"}


@router.get("/file/{file_id}")
async def get_file_exceptions(file_id: str, db: Session = Depends(get_db)):
    result = db.execute(text("""
        SELECT * FROM ach_exceptions 
        WHERE file_id = :file_id 
        ORDER BY line_number
    """), {"file_id": file_id}).fetchall()
    
    return [
        {
            "id": row[0],
            "exception_type": row[2],
            "exception_message": row[3],
            "line_number": row[4],
            "raw_record": row[5],
            "severity": row[6],
            "resolved": row[7],
            "created_at": row[9]
        } for row in result
    ]