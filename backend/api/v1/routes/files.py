from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List
import uuid
import io

from database import get_db
from schemas import ACHFileResponse, DashboardSummary, ACHFileDetail
from models import ACHFile, ACHRecordType1, ACHRecordType5, ACHRecordType6, ACHRecordType8, ACHRecordType9

router = APIRouter()


@router.post("/upload", response_model=ACHFileResponse)
async def upload_ach_file(
    file: UploadFile = File(...),
    company_id: str = Form(None),
    db: Session = Depends(get_db)
):
    contents = await file.read()
    content_str = contents.decode('utf-8')
    
    lines = content_str.split('\n')
    lines = [line for line in lines if line.strip()]
    
    file_uuid = uuid.uuid4()
    
    total_debit = 0
    total_credit = 0
    batch_count = 0
    has_exceptions = False
    is_iat = False
    
    company_uuid = uuid.UUID(company_id) if company_id else None
    
    db.execute(text("""
        INSERT INTO ach_files (id, file_name, company_id, total_debit, total_credit, record_count, batch_count, status, has_exceptions, is_iat, upload_date)
        VALUES (:id, :file_name, :company_id, 0, 0, :record_count, 0, 'processing', false, false, NOW())
    """), {"id": file_uuid, "file_name": file.filename, "company_id": company_uuid, "record_count": len(lines)})
    
    for idx, line in enumerate(lines):
        if len(line) != 94:
            has_exceptions = True
            db.execute(text("""
                INSERT INTO ach_exceptions (id, file_id, exception_type, exception_message, line_number, raw_record, severity)
                VALUES (:id, :file_id, 'INVALID_LINE_LENGTH', :message, :line_number, :raw_record, 'error')
            """), {
                "id": uuid.uuid4(),
                "file_id": file_uuid,
                "message": f"Line length {len(line)}, expected 94",
                "line_number": idx + 1,
                "raw_record": line[:94].ljust(94) if len(line) >= 94 else line.ljust(94)
            })
            continue
        
        record_type = line[0] if len(line) > 0 else ''
        
        if record_type == '1':
            db.execute(text("""
                INSERT INTO ach_records_type_1 (id, file_id, line_number, raw_data, record_type_code, priority_code, 
                    immediate_destination, immediate_origin, file_creation_date, file_creation_time, 
                    file_id_modifier, record_size, blocking_factor, format_code, immediate_destination_name, 
                    immediate_origin_name, reference_code)
                VALUES (:id, :file_id, :line_number, :raw_data, :record_type_code, :priority_code, 
                    :immediate_destination, :immediate_origin, :file_creation_date, :file_creation_time,
                    :file_id_modifier, :record_size, :blocking_factor, :format_code, :immediate_destination_name,
                    :immediate_origin_name, :reference_code)
            """), {
                "id": uuid.uuid4(), "file_id": file_uuid, "line_number": idx + 1, "raw_data": line.ljust(94),
                "record_type_code": line[0:1], "priority_code": line[1:3], "immediate_destination": line[3:13],
                "immediate_origin": line[13:23], "file_creation_date": line[23:29], "file_creation_time": line[29:33],
                "file_id_modifier": line[33:34], "record_size": line[34:37], "blocking_factor": line[37:39],
                "format_code": line[39:40], "immediate_destination_name": line[40:63], 
                "immediate_origin_name": line[63:86], "reference_code": line[86:94]
            })
            
            db.execute(text("""
                INSERT INTO ach_file_headers (id, file_id, priority_code, immediate_destination, immediate_origin,
                    file_creation_date, file_creation_time, file_id_modifier, record_size, blocking_factor,
                    format_code, immediate_destination_name, immediate_origin_name, reference_code)
                VALUES (:id, :file_id, :priority_code, :immediate_destination, :immediate_origin,
                    :file_creation_date, :file_creation_time, :file_id_modifier, :record_size, :blocking_factor,
                    :format_code, :immediate_destination_name, :immediate_origin_name, :reference_code)
            """), {
                "id": uuid.uuid4(), "file_id": file_uuid,
                "priority_code": int(line[1:3]) if line[1:3].isdigit() else 0,
                "immediate_destination": line[3:13].strip(), "immediate_origin": line[13:23].strip(),
                "file_creation_date": line[23:29], "file_creation_time": line[29:33],
                "file_id_modifier": line[33:34], "record_size": int(line[34:37]) if line[34:37].isdigit() else 94,
                "blocking_factor": int(line[37:39]) if line[37:39].isdigit() else 10,
                "format_code": line[39:40], "immediate_destination_name": line[40:63].strip(),
                "immediate_origin_name": line[63:86].strip(), "reference_code": line[86:94]
            })
            
        elif record_type == '5':
            sec = line[50:53]
            if sec == 'IAT':
                is_iat = True
            
            db.execute(text("""
                INSERT INTO ach_records_type_5 (id, file_id, line_number, raw_data, record_type_code, 
                    service_class_code, company_name, company_discretionary_data, company_identification,
                    standard_entry_class_code, company_entry_description, company_descriptive_date,
                    effective_entry_date, settlement_date, originator_status_code, originating_dfi_id,
                    batch_number, is_iat)
                VALUES (:id, :file_id, :line_number, :raw_data, :record_type_code, :service_class_code,
                    :company_name, :company_discretionary_data, :company_identification, :standard_entry_class_code,
                    :company_entry_description, :company_descriptive_date, :effective_entry_date, :settlement_date,
                    :originator_status_code, :originating_dfi_id, :batch_number, :is_iat)
            """), {
                "id": uuid.uuid4(), "file_id": file_uuid, "line_number": idx + 1, "raw_data": line.ljust(94),
                "record_type_code": line[0:1], "service_class_code": line[1:4], "company_name": line[4:20],
                "company_discretionary_data": line[20:40], "company_identification": line[40:50],
                "standard_entry_class_code": sec, "company_entry_description": line[53:63],
                "company_descriptive_date": line[63:69], "effective_entry_date": line[69:75],
                "settlement_date": line[75:78], "originator_status_code": line[78:79],
                "originating_dfi_id": line[79:87], "batch_number": line[87:94], "is_iat": is_iat
            })
            
            batch_count += 1
            
            db.execute(text("""
                INSERT INTO ach_batch_headers (id, file_id, service_class_code, company_name, 
                    company_discretionary_data, company_identification, standard_entry_class_code,
                    company_entry_description, company_descriptive_date, effective_entry_date,
                    settlement_date, originator_status_code, originating_dfi_id, batch_number, is_iat)
                VALUES (:id, :file_id, :service_class_code, :company_name, :company_discretionary_data,
                    :company_identification, :standard_entry_class_code, :company_entry_description,
                    :company_descriptive_date, :effective_entry_date, :settlement_date,
                    :originator_status_code, :originating_dfi_id, :batch_number, :is_iat)
            """), {
                "id": uuid.uuid4(), "file_id": file_uuid,
                "service_class_code": int(line[1:4]) if line[1:4].isdigit() else 0,
                "company_name": line[4:20].strip(), "company_discretionary_data": line[20:40].strip(),
                "company_identification": line[40:50].strip(), "standard_entry_class_code": sec,
                "company_entry_description": line[53:63].strip(), "company_descriptive_date": line[63:69],
                "effective_entry_date": line[69:75], "settlement_date": line[75:78],
                "originator_status_code": line[78:79], "originating_dfi_id": line[79:87].strip(),
                "batch_number": int(line[87:94]) if line[87:94].isdigit() else 0, "is_iat": is_iat
            })
            
        elif record_type == '6':
            db.execute(text("""
                INSERT INTO ach_records_type_6 (id, file_id, line_number, raw_data, record_type_code,
                    transaction_code, receiving_dfi_id, check_digit, dfi_account_number, amount,
                    individual_identification_number, individual_name, discretionary_data,
                    addenda_record_indicator, trace_number)
                VALUES (:id, :file_id, :line_number, :raw_data, :record_type_code, :transaction_code,
                    :receiving_dfi_id, :check_digit, :dfi_account_number, :amount,
                    :individual_identification_number, :individual_name, :discretionary_data,
                    :addenda_record_indicator, :trace_number)
            """), {
                "id": uuid.uuid4(), "file_id": file_uuid, "line_number": idx + 1, "raw_data": line.ljust(94),
                "record_type_code": line[0:1], "transaction_code": line[1:3], 
                "receiving_dfi_id": line[3:11], "check_digit": line[11:12],
                "dfi_account_number": line[12:29], "amount": line[29:39],
                "individual_identification_number": line[39:54], "individual_name": line[54:76],
                "discretionary_data": line[76:78], "addenda_record_indicator": line[78:79],
                "trace_number": line[79:94]
            })
            
            amount = 0
            try:
                amount = int(line[29:39]) / 100 if line[29:39].isdigit() else 0
            except:
                amount = 0
                
            tx_code = line[1:3]
            if tx_code in ['20', '21', '22', '23', '24', '30', '31', '32', '33', '34']:
                total_debit += amount
            elif tx_code in ['40', '41', '42', '43', '44', '50', '51', '52', '53', '54']:
                total_credit += amount
                
        elif record_type == '8':
            db.execute(text("""
                INSERT INTO ach_records_type_8 (id, file_id, line_number, raw_data, record_type_code,
                    service_class_code, entry_addenda_count, entry_hash, total_debit, total_credit,
                    company_identification, message_authentication_code, reserved, originating_dfi_id, batch_number)
                VALUES (:id, :file_id, :line_number, :raw_data, :record_type_code, :service_class_code,
                    :entry_addenda_count, :entry_hash, :total_debit, :total_credit, :company_identification,
                    :message_authentication_code, :reserved, :originating_dfi_id, :batch_number)
            """), {
                "id": uuid.uuid4(), "file_id": file_uuid, "line_number": idx + 1, "raw_data": line.ljust(94),
                "record_type_code": line[0:1], "service_class_code": line[1:4],
                "entry_addenda_count": line[4:10], "entry_hash": line[10:20],
                "total_debit": line[20:30], "total_credit": line[30:40],
                "company_identification": line[40:50], "message_authentication_code": line[50:66],
                "reserved": line[66:72], "originating_dfi_id": line[72:80], "batch_number": line[80:87]
            })
            
            db.execute(text("""
                INSERT INTO ach_batch_control_records (id, file_id, service_class_code, entry_addenda_count,
                    entry_hash, total_debit, total_credit, company_identification, message_authentication_code,
                    originating_dfi_id, batch_number)
                VALUES (:id, :file_id, :service_class_code, :entry_addenda_count, :entry_hash,
                    :total_debit, :total_credit, :company_identification, :message_authentication_code,
                    :originating_dfi_id, :batch_number)
            """), {
                "id": uuid.uuid4(), "file_id": file_uuid,
                "service_class_code": int(line[1:4]) if line[1:4].isdigit() else 0,
                "entry_addenda_count": int(line[4:10]) if line[4:10].isdigit() else 0,
                "entry_hash": line[10:20],
                "total_debit": int(line[20:30]) / 100 if line[20:30].isdigit() else 0,
                "total_credit": int(line[30:40]) / 100 if line[30:40].isdigit() else 0,
                "company_identification": line[40:50].strip(), "message_authentication_code": line[50:66],
                "originating_dfi_id": line[72:80].strip(), 
                "batch_number": int(line[80:87]) if line[80:87].isdigit() else 0
            })
            
        elif record_type == '9':
            db.execute(text("""
                INSERT INTO ach_records_type_9 (id, file_id, line_number, raw_data, record_type_code,
                    batch_count, entry_addenda_count, entry_hash, total_debit, total_credit, reserved)
                VALUES (:id, :file_id, :line_number, :raw_data, :record_type_code, :batch_count,
                    :entry_addenda_count, :entry_hash, :total_debit, :total_credit, :reserved)
            """), {
                "id": uuid.uuid4(), "file_id": file_uuid, "line_number": idx + 1, "raw_data": line.ljust(94),
                "record_type_code": line[0:1], "batch_count": line[1:7], "entry_addenda_count": line[7:15],
                "entry_hash": line[15:25], "total_debit": line[25:37], "total_credit": line[37:49], "reserved": line[49:88]
            })
            
            db.execute(text("""
                INSERT INTO ach_file_control_records (id, file_id, batch_count, entry_addenda_count,
                    entry_hash, total_debit, total_credit)
                VALUES (:id, :file_id, :batch_count, :entry_addenda_count, :entry_hash, :total_debit, :total_credit)
            """), {
                "id": uuid.uuid4(), "file_id": file_uuid,
                "batch_count": int(line[1:7]) if line[1:7].isdigit() else 0,
                "entry_addenda_count": int(line[7:15]) if line[7:15].isdigit() else 0,
                "entry_hash": line[15:25],
                "total_debit": int(line[25:37]) / 100 if line[25:37].isdigit() else 0,
                "total_credit": int(line[37:49]) / 100 if line[37:49].isdigit() else 0
            })
            
    db.execute(text("""
        UPDATE ach_files SET total_debit = :total_debit, total_credit = :total_credit, 
            batch_count = :batch_count, has_exceptions = :has_exceptions, 
            is_iat = :is_iat, status = 'completed', processed_at = NOW()
        WHERE id = :id
    """), {
        "id": file_uuid, "total_debit": total_debit, "total_credit": total_credit,
        "batch_count": batch_count, "has_exceptions": has_exceptions, "is_iat": is_iat
    })
    
    db.commit()
    
    result = db.execute(text("SELECT * FROM ach_files WHERE id = :id"), {"id": file_uuid}).fetchone()
    
    return ACHFileResponse(
        id=result[0],
        file_name=result[1],
        company_id=result[2],
        upload_date=result[3],
        total_debit=float(result[4]) if result[4] else 0,
        total_credit=float(result[5]) if result[5] else 0,
        record_count=result[6],
        batch_count=result[7],
        status=result[8],
        has_exceptions=result[9],
        is_iat=result[10]
    )


@router.get("/", response_model=List[DashboardSummary])
async def get_dashboard_files(limit: int = 50, db: Session = Depends(get_db)):
    result = db.execute(text("""
        SELECT f.id, f.file_name, f.upload_date, f.total_debit, f.total_credit, 
               f.status, f.has_exceptions, f.is_iat, c.company_name
        FROM ach_files f
        LEFT JOIN companies c ON f.company_id = c.id
        ORDER BY f.upload_date DESC
        LIMIT :limit
    """), {"limit": limit}).fetchall()
    
    return [
        DashboardSummary(
            id=row[0],
            file_name=row[1],
            upload_date=row[2],
            total_debit=float(row[3]) if row[3] else 0,
            total_credit=float(row[4]) if row[4] else 0,
            status=row[5],
            has_exceptions=row[6],
            is_iat=row[7],
            company_name=row[8]
        ) for row in result
    ]


@router.get("/{file_id}", response_model=ACHFileDetail)
async def get_file_details(file_id: str, db: Session = Depends(get_db)):
    result = db.execute(text("SELECT * FROM ach_files WHERE id = :id"), {"id": file_id}).fetchone()
    
    if not result:
        raise HTTPException(status_code=404, detail="File not found")
    
    return ACHFileDetail(
        id=result[0],
        file_name=result[1],
        company_id=result[2],
        upload_date=result[3],
        total_debit=float(result[4]) if result[4] else 0,
        total_credit=float(result[5]) if result[5] else 0,
        record_count=result[6],
        batch_count=result[7],
        status=result[8],
        has_exceptions=result[9],
        is_iat=result[10],
        processed_at=result[11]
    )


@router.get("/{file_id}/records")
async def get_file_records(file_id: str, db: Session = Depends(get_db)):
    type1 = db.execute(text("SELECT * FROM ach_records_type_1 WHERE file_id = :id"), {"id": file_id}).fetchall()
    type5 = db.execute(text("SELECT * FROM ach_records_type_5 WHERE file_id = :id"), {"id": file_id}).fetchall()
    type6 = db.execute(text("SELECT * FROM ach_records_type_6 WHERE file_id = :id"), {"id": file_id}).fetchall()
    type8 = db.execute(text("SELECT * FROM ach_records_type_8 WHERE file_id = :id"), {"id": file_id}).fetchall()
    type9 = db.execute(text("SELECT * FROM ach_records_type_9 WHERE file_id = :id"), {"id": file_id}).fetchall()
    
    return {
        "type_1": [{"line_number": r[2], "raw_data": r[3]} for r in type1],
        "type_5": [{"line_number": r[2], "raw_data": r[3], "is_iat": r[18]} for r in type5],
        "type_6": [{"line_number": r[2], "raw_data": r[3], "individual_name": r[10]} for r in type6],
        "type_8": [{"line_number": r[2], "raw_data": r[3]} for r in type8],
        "type_9": [{"line_number": r[2], "raw_data": r[3]} for r in type9]
    }