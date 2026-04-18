from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from uuid import UUID


class ACHFileBase(BaseModel):
    file_name: str
    company_id: Optional[UUID] = None


class ACHFileCreate(ACHFileBase):
    pass


class ACHFileResponse(ACHFileBase):
    id: UUID
    upload_date: datetime
    total_debit: float
    total_credit: float
    record_count: int
    batch_count: int
    status: str
    has_exceptions: bool
    is_iat: bool
    
    class Config:
        from_attributes = True


class ACHFileDetail(ACHFileResponse):
    processed_at: Optional[datetime] = None


class DashboardSummary(BaseModel):
    id: UUID
    file_name: str
    upload_date: datetime
    total_debit: float
    total_credit: float
    status: str
    has_exceptions: bool
    is_iat: bool
    company_name: Optional[str] = None


class ExceptionBase(BaseModel):
    exception_type: str
    exception_message: str
    severity: str = "error"


class ExceptionCreate(ExceptionBase):
    file_id: UUID
    line_number: Optional[int] = None
    raw_record: Optional[str] = None


class ExceptionResponse(ExceptionBase):
    id: UUID
    file_id: UUID
    line_number: Optional[int] = None
    resolved: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class CompanyBase(BaseModel):
    company_name: str
    company_number: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    email: Optional[str] = None


class CompanyCreate(CompanyBase):
    pass


class CompanyResponse(CompanyBase):
    id: UUID
    created_at: datetime
    
    class Config:
        from_attributes = True


class CompanyLimitBase(BaseModel):
    daily_debit_limit: float = 0
    daily_credit_limit: float = 0
    warning_threshold_percentage: int = 80


class CompanyLimitResponse(CompanyLimitBase):
    id: UUID
    company_id: UUID
    
    class Config:
        from_attributes = True


class ExpectedFileBase(BaseModel):
    file_pattern: str
    frequency: str
    last_expected_date: Optional[datetime] = None


class ExpectedFileResponse(ExpectedFileBase):
    id: UUID
    company_id: UUID
    last_received_date: Optional[datetime] = None
    status: str
    
    class Config:
        from_attributes = True


class AuditLogResponse(BaseModel):
    id: UUID
    user_id: Optional[UUID] = None
    ip_address: str
    user_agent: Optional[str] = None
    method: str
    url: str
    response_status_code: int
    execution_time_ms: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class OFACSearchRequest(BaseModel):
    name: str
    threshold: int = 80


class OFACMatchResult(BaseModel):
    sdn_name: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    entity_id: str
    program: str
    similarity_score: float
    match_type: str


class OFACSearchResponse(BaseModel):
    matches: list[OFACMatchResult]
    total_matches: int


class TokenData(BaseModel):
    username: Optional[str] = None


class Token(BaseModel):
    access_token: str
    token_type: str


class UserLogin(BaseModel):
    username: str
    password: str