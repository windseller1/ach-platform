from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List, Optional
from datetime import datetime, timedelta

from database import get_db
from schemas import AuditLogResponse

router = APIRouter()


@router.get("/", response_model=List[AuditLogResponse])
async def get_audit_logs(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    ip_address: Optional[str] = None,
    method: Optional[str] = None,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    query = "SELECT * FROM audit_log WHERE 1=1"
    params = {"limit": limit}
    
    if start_date:
        query += " AND created_at >= :start_date"
        params["start_date"] = start_date
    
    if end_date:
        query += " AND created_at <= :end_date"
        params["end_date"] = end_date
    
    if ip_address:
        query += " AND ip_address LIKE :ip_address"
        params["ip_address"] = f"%{ip_address}%"
    
    if method:
        query += " AND method = :method"
        params["method"] = method
    
    query += " ORDER BY created_at DESC LIMIT :limit"
    
    result = db.execute(text(query), params).fetchall()
    
    return [
        AuditLogResponse(
            id=row[0],
            user_id=row[1],
            ip_address=row[2],
            user_agent=row[3],
            method=row[4],
            url=row[5],
            response_status_code=row[7],
            execution_time_ms=row[8],
            created_at=row[9]
        ) for row in result
    ]


@router.get("/stats")
async def get_audit_stats(
    days: int = 7,
    db: Session = Depends(get_db)
):
    total_requests = db.execute(text("""
        SELECT COUNT(*) FROM audit_log 
        WHERE created_at >= NOW() - INTERVAL '1 day' * :days
    """), {"days": days}).scalar()
    
    avg_response_time = db.execute(text("""
        SELECT AVG(execution_time_ms) FROM audit_log 
        WHERE created_at >= NOW() - INTERVAL '1 day' * :days
    """), {"days": days}).scalar()
    
    status_codes = db.execute(text("""
        SELECT response_status_code, COUNT(*) as count 
        FROM audit_log 
        WHERE created_at >= NOW() - INTERVAL '1 day' * :days
        GROUP BY response_status_code
        ORDER BY count DESC
    """), {"days": days}).fetchall()
    
    top_ips = db.execute(text("""
        SELECT ip_address, COUNT(*) as count 
        FROM audit_log 
        WHERE created_at >= NOW() - INTERVAL '1 day' * :days
        GROUP BY ip_address
        ORDER BY count DESC
        LIMIT 10
    """), {"days": days}).fetchall()
    
    return {
        "total_requests": total_requests,
        "avg_response_time_ms": round(float(avg_response_time), 2) if avg_response_time else 0,
        "status_codes": [{"code": s[0], "count": s[1]} for s in status_codes],
        "top_ips": [{"ip": i[0], "count": i[1]} for i in top_ips]
    }


@router.get("/export")
async def export_audit_logs(
    start_date: str,
    end_date: str,
    db: Session = Depends(get_db)
):
    result = db.execute(text("""
        SELECT * FROM audit_log 
        WHERE created_at >= :start_date AND created_at <= :end_date
        ORDER BY created_at DESC
    """), {"start_date": start_date, "end_date": end_date}).fetchall()
    
    return {
        "data": [
            {
                "id": str(row[0]),
                "user_id": str(row[1]) if row[1] else None,
                "ip_address": row[2],
                "user_agent": row[3],
                "method": row[4],
                "url": row[5],
                "response_status_code": row[7],
                "execution_time_ms": row[8],
                "created_at": row[9].isoformat()
            } for row in result
        ]
    }