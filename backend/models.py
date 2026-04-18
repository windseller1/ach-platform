from sqlalchemy import Column, String, DateTime, Boolean, Integer, Text, Numeric, ForeignKey, CHAR
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from database import Base
import uuid
from datetime import datetime


class ACHFile(Base):
    __tablename__ = "ach_files"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    file_name = Column(String(255), nullable=False)
    file_path = Column(Text)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=True)
    upload_date = Column(DateTime, default=datetime.utcnow)
    total_debit = Column(Numeric(15, 2), default=0)
    total_credit = Column(Numeric(15, 2), default=0)
    record_count = Column(Integer, default=0)
    batch_count = Column(Integer, default=0)
    status = Column(String(50), default="pending")
    has_exceptions = Column(Boolean, default=False)
    is_iat = Column(Boolean, default=False)
    processed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Company(Base):
    __tablename__ = "companies"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_name = Column(String(255), nullable=False)
    company_number = Column(String(50))
    address = Column(Text)
    city = Column(String(100))
    state = Column(String(50))
    zip_code = Column(String(20))
    phone = Column(String(20))
    email = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)
    
    limits = relationship("CompanyLimit", back_populates="company")
    expected_files = relationship("ExpectedFile", back_populates="company")


class CompanyLimit(Base):
    __tablename__ = "company_limits"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False)
    daily_debit_limit = Column(Numeric(15, 2), default=0)
    daily_credit_limit = Column(Numeric(15, 2), default=0)
    warning_threshold_percentage = Column(Integer, default=80)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)
    
    company = relationship("Company", back_populates="limits")


class ExpectedFile(Base):
    __tablename__ = "expected_files"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id = Column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False)
    file_pattern = Column(String(255), nullable=False)
    frequency = Column(String(50), nullable=False)
    last_expected_date = Column(DateTime, nullable=True)
    last_received_date = Column(DateTime, nullable=True)
    status = Column(String(20), default="pending")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)
    
    company = relationship("Company", back_populates="expected_files")


class ACHRecordType1(Base):
    __tablename__ = "ach_records_type_1"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    file_id = Column(UUID(as_uuid=True), ForeignKey("ach_files.id"), nullable=False)
    line_number = Column(Integer)
    raw_data = Column(CHAR(94), nullable=False)
    record_type_code = Column(CHAR(1))
    priority_code = Column(CHAR(2))
    immediate_destination = Column(String(10))
    immediate_origin = Column(String(10))
    file_creation_date = Column(CHAR(6))
    file_creation_time = Column(CHAR(4))
    file_id_modifier = Column(CHAR(1))
    record_size = Column(CHAR(3))
    blocking_factor = Column(CHAR(2))
    format_code = Column(CHAR(1))
    immediate_destination_name = Column(String(23))
    immediate_origin_name = Column(String(23))
    reference_code = Column(String(8))
    created_at = Column(DateTime, default=datetime.utcnow)


class ACHRecordType5(Base):
    __tablename__ = "ach_records_type_5"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    file_id = Column(UUID(as_uuid=True), ForeignKey("ach_files.id"), nullable=False)
    line_number = Column(Integer)
    raw_data = Column(CHAR(94), nullable=False)
    record_type_code = Column(CHAR(1))
    service_class_code = Column(CHAR(3))
    company_name = Column(String(16))
    company_discretionary_data = Column(String(20))
    company_identification = Column(CHAR(10))
    standard_entry_class_code = Column(CHAR(3))
    company_entry_description = Column(String(10))
    company_descriptive_date = Column(CHAR(6))
    effective_entry_date = Column(CHAR(6))
    settlement_date = Column(CHAR(3))
    originator_status_code = Column(CHAR(1))
    originating_dfi_id = Column(CHAR(8))
    batch_number = Column(CHAR(7))
    is_iat = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class ACHRecordType6(Base):
    __tablename__ = "ach_records_type_6"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    file_id = Column(UUID(as_uuid=True), ForeignKey("ach_files.id"), nullable=False)
    line_number = Column(Integer)
    raw_data = Column(CHAR(94), nullable=False)
    record_type_code = Column(CHAR(1))
    transaction_code = Column(CHAR(2))
    receiving_dfi_id = Column(CHAR(8))
    check_digit = Column(CHAR(1))
    dfi_account_number = Column(String(17))
    amount = Column(CHAR(10))
    individual_identification_number = Column(String(15))
    individual_name = Column(String(22))
    discretionary_data = Column(CHAR(2))
    addenda_record_indicator = Column(CHAR(1))
    trace_number = Column(CHAR(15))
    created_at = Column(DateTime, default=datetime.utcnow)


class ACHRecordType8(Base):
    __tablename__ = "ach_records_type_8"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    file_id = Column(UUID(as_uuid=True), ForeignKey("ach_files.id"), nullable=False)
    line_number = Column(Integer)
    raw_data = Column(CHAR(94), nullable=False)
    record_type_code = Column(CHAR(1))
    service_class_code = Column(CHAR(3))
    entry_addenda_count = Column(CHAR(6))
    entry_hash = Column(CHAR(10))
    total_debit = Column(CHAR(10))
    total_credit = Column(CHAR(10))
    company_identification = Column(CHAR(10))
    message_authentication_code = Column(CHAR(16))
    reserved = Column(CHAR(6))
    originating_dfi_id = Column(CHAR(8))
    batch_number = Column(CHAR(7))
    created_at = Column(DateTime, default=datetime.utcnow)


class ACHRecordType9(Base):
    __tablename__ = "ach_records_type_9"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    file_id = Column(UUID(as_uuid=True), ForeignKey("ach_files.id"), nullable=False)
    line_number = Column(Integer)
    raw_data = Column(CHAR(94), nullable=False)
    record_type_code = Column(CHAR(1))
    batch_count = Column(CHAR(6))
    entry_addenda_count = Column(CHAR(8))
    entry_hash = Column(CHAR(10))
    total_debit = Column(CHAR(12))
    total_credit = Column(CHAR(12))
    reserved = Column(CHAR(39))
    created_at = Column(DateTime, default=datetime.utcnow)


class ACHFileHeader(Base):
    __tablename__ = "ach_file_headers"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    file_id = Column(UUID(as_uuid=True), ForeignKey("ach_files.id"), nullable=False)
    priority_code = Column(Integer)
    immediate_destination = Column(String(10))
    immediate_origin = Column(String(10))
    file_creation_date = Column(String(6))
    file_creation_time = Column(String(4))
    file_id_modifier = Column(String(1))
    record_size = Column(Integer)
    blocking_factor = Column(Integer)
    format_code = Column(String(1))
    immediate_destination_name = Column(String(23))
    immediate_origin_name = Column(String(23))
    reference_code = Column(String(8))
    created_at = Column(DateTime, default=datetime.utcnow)


class ACHBatchHeader(Base):
    __tablename__ = "ach_batch_headers"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    file_id = Column(UUID(as_uuid=True), ForeignKey("ach_files.id"), nullable=False)
    service_class_code = Column(Integer)
    company_name = Column(String(16))
    company_discretionary_data = Column(String(20))
    company_identification = Column(String(10))
    standard_entry_class_code = Column(String(3))
    company_entry_description = Column(String(10))
    company_descriptive_date = Column(String(6))
    effective_entry_date = Column(String(6))
    settlement_date = Column(String(3))
    originator_status_code = Column(String(1))
    originating_dfi_id = Column(String(8))
    batch_number = Column(Integer)
    is_iat = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    entries = relationship("ACHEntryPPD", back_populates="batch")


class ACHEntryPPD(Base):
    __tablename__ = "ach_entry_ppd_details"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    file_id = Column(UUID(as_uuid=True), ForeignKey("ach_files.id"), nullable=False)
    batch_id = Column(UUID(as_uuid=True), ForeignKey("ach_batch_headers.id"), nullable=True)
    transaction_code = Column(Integer)
    receiving_dfi_id = Column(String(8))
    check_digit = Column(String(1))
    dfi_account_number = Column(String(17))
    amount = Column(Numeric(15, 2))
    individual_identification_number = Column(String(15))
    individual_name = Column(String(22))
    discretionary_data = Column(String(2))
    addenda_record_indicator = Column(Integer)
    trace_number = Column(String(15))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    batch = relationship("ACHBatchHeader", back_populates="entries")
    iat_addenda = relationship("ACHIATAddenda", back_populates="entry")


class ACHBatchControl(Base):
    __tablename__ = "ach_batch_control_records"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    file_id = Column(UUID(as_uuid=True), ForeignKey("ach_files.id"), nullable=False)
    service_class_code = Column(Integer)
    entry_addenda_count = Column(Integer)
    entry_hash = Column(String(10))
    total_debit = Column(Numeric(15, 2))
    total_credit = Column(Numeric(15, 2))
    company_identification = Column(String(10))
    message_authentication_code = Column(String(16))
    originating_dfi_id = Column(String(8))
    batch_number = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)


class ACHFileControl(Base):
    __tablename__ = "ach_file_control_records"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    file_id = Column(UUID(as_uuid=True), ForeignKey("ach_files.id"), nullable=False)
    batch_count = Column(Integer)
    entry_addenda_count = Column(Integer)
    entry_hash = Column(String(10))
    total_debit = Column(Numeric(15, 2))
    total_credit = Column(Numeric(15, 2))
    created_at = Column(DateTime, default=datetime.utcnow)


class ACHIATAddenda(Base):
    __tablename__ = "ach_iat_addenda_records"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    file_id = Column(UUID(as_uuid=True), ForeignKey("ach_files.id"), nullable=False)
    entry_detail_id = Column(UUID(as_uuid=True), ForeignKey("ach_entry_ppd_details.id"), nullable=True)
    addenda_type_code = Column(String(3))
    addenda_sequence_number = Column(String(4))
    payment_related_information = Column(Text)
    foreign_correspondent_information = Column(String(35))
    foreign_payment_amount = Column(String(18))
    originating_dfi_name = Column(String(35))
    originating_dfi_identification = Column(String(34))
    originating_dfi_country_code = Column(String(2))
    receiver_dfi_name = Column(String(35))
    receiver_dfi_identification = Column(String(34))
    receiver_dfi_country_code = Column(String(2))
    receiver_account_number = Column(String(34))
    originating_currency_code = Column(String(3))
    receiving_currency_code = Column(String(3))
    settlement_date = Column(String(6))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    entry = relationship("ACHEntryPPD", back_populates="iat_addenda")


class ACHException(Base):
    __tablename__ = "ach_exceptions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    file_id = Column(UUID(as_uuid=True), ForeignKey("ach_files.id"), nullable=False)
    exception_type = Column(String(50), nullable=False)
    exception_message = Column(Text)
    line_number = Column(Integer)
    raw_record = Column(CHAR(94))
    severity = Column(String(20), default="error")
    resolved = Column(Boolean, default=False)
    resolved_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class AuditLog(Base):
    __tablename__ = "audit_log"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=True)
    ip_address = Column(String(45))
    user_agent = Column(Text)
    method = Column(String(10))
    url = Column(String(500))
    request_body = Column(Text)
    response_status_code = Column(Integer)
    response_message = Column(Text)
    execution_time_ms = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)


class SDNList(Base):
    __tablename__ = "sdn_list"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    entity_id = Column(String(20))
    sdn_type = Column(String(50))
    program = Column(String(100))
    title = Column(String(255))
    call_sign = Column(String(20))
    vess_type = Column(String(100))
    tonnage = Column(String(50))
    grt = Column(String(50))
    vess_owner = Column(String(255))
    remarks = Column(Text)
    first_name = Column(String(255))
    last_name = Column(String(255))
    sdn_name = Column(String(500))
    sdn_aliases = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)


class SanctionedCountry(Base):
    __tablename__ = "sanctioned_countries"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    country_code = Column(String(2))
    country_name = Column(String(255))
    program = Column(String(100))
    entity_type = Column(String(50))
    name = Column(String(255))
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    comments = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)