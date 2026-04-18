from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List
from fuzzywuzzy import fuzz

from database import get_db
from schemas import OFACSearchRequest, OFACSearchResponse, OFACMatchResult

router = APIRouter()


@router.post("/search", response_model=OFACSearchResponse)
async def search_ofac(request: OFACSearchRequest, db: Session = Depends(get_db)):
    sdn_results = db.execute(text("""
        SELECT entity_id, sdn_type, program, title, first_name, last_name, sdn_name, sdn_aliases
        FROM sdn_list
    """)).fetchall()
    
    matches = []
    
    for row in sdn_results:
        entity_id = row[0]
        sdn_type = row[1]
        program = row[2]
        title = row[3]
        first_name = row[4]
        last_name = row[5]
        sdn_name = row[6]
        sdn_aliases = row[7]
        
        scores = []
        
        if first_name and last_name:
            full_name = f"{first_name} {last_name}".strip().upper()
            search_name = request.name.strip().upper()
            scores.append(fuzz.ratio(search_name, full_name))
            scores.append(fuzz.partial_ratio(search_name, full_name))
        
        if sdn_name:
            search_name = request.name.strip().upper()
            sdn_name_upper = sdn_name.strip().upper()
            scores.append(fuzz.ratio(search_name, sdn_name_upper))
            scores.append(fuzz.partial_ratio(search_name, sdn_name_upper))
            scores.append(fuzz.token_sort_ratio(search_name, sdn_name_upper))
        
        if sdn_aliases:
            search_name = request.name.strip().upper()
            for alias in sdn_aliases.split(','):
                alias = alias.strip().upper()
                scores.append(fuzz.partial_ratio(search_name, alias))
        
        max_score = max(scores) if scores else 0
        
        if max_score >= request.threshold:
            matches.append(OFACMatchResult(
                sdn_name=sdn_name if sdn_name else f"{first_name} {last_name}" if first_name or last_name else "Unknown",
                first_name=first_name,
                last_name=last_name,
                entity_id=entity_id,
                program=program,
                similarity_score=max_score,
                match_type=sdn_type
            ))
    
    matches.sort(key=lambda x: x.similarity_score, reverse=True)
    
    return OFACSearchResponse(
        matches=matches,
        total_matches=len(matches)
    )


@router.get("/sdn-list")
async def get_sdn_list(limit: int = 100, offset: int = 0, db: Session = Depends(get_db)):
    result = db.execute(text("""
        SELECT entity_id, sdn_type, program, title, first_name, last_name, sdn_name
        FROM sdn_list
        ORDER BY sdn_name
        LIMIT :limit OFFSET :offset
    """), {"limit": limit, "offset": offset}).fetchall()
    
    return {
        "total": len(result),
        "data": [
            {
                "entity_id": row[0],
                "sdn_type": row[1],
                "program": row[2],
                "title": row[3],
                "first_name": row[4],
                "last_name": row[5],
                "sdn_name": row[6]
            } for row in result
        ]
    }


@router.get("/sanctioned-countries")
async def get_sanctioned_countries(db: Session = Depends(get_db)):
    result = db.execute(text("""
        SELECT country_code, country_name, program, entity_type, name, start_date, end_date
        FROM sanctioned_countries
        ORDER BY country_name
    """)).fetchall()
    
    return {
        "data": [
            {
                "country_code": row[0],
                "country_name": row[1],
                "program": row[2],
                "entity_type": row[3],
                "name": row[4],
                "start_date": row[5].isoformat() if row[5] else None,
                "end_date": row[6].isoformat() if row[6] else None
            } for row in result
        ]
    }


@router.post("/batch-check")
async def batch_check_ofac(names: List[str], threshold: int = 80, db: Session = Depends(get_db)):
    results = []
    
    for name in names:
        sdn_results = db.execute(text("""
            SELECT entity_id, sdn_type, program, sdn_name, first_name, last_name
            FROM sdn_list
        """)).fetchall()
        
        name_matches = []
        
        for row in sdn_results:
            scores = []
            
            if row[4] and row[5]:
                full_name = f"{row[4]} {row[5]}".strip().upper()
                search_name = name.strip().upper()
                scores.append(fuzz.ratio(search_name, full_name))
            
            if row[3]:
                search_name = name.strip().upper()
                sdn_name = row[3].strip().upper()
                scores.append(fuzz.ratio(search_name, sdn_name))
                scores.append(fuzz.partial_ratio(search_name, sdn_name))
            
            max_score = max(scores) if scores else 0
            
            if max_score >= threshold:
                name_matches.append({
                    "entity_id": row[0],
                    "sdn_name": row[3],
                    "match_score": max_score
                })
        
        name_matches.sort(key=lambda x: x["match_score"], reverse=True)
        
        results.append({
            "search_name": name,
            "matches": name_matches[:3],
            "has_matches": len(name_matches) > 0
        })
    
    return {"results": results}