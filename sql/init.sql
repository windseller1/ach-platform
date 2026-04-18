-- ACH Platform Database Initialization Script
-- PostgreSQL 15

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "fuzzystrmatch";

-- ============================================
-- Companies Table
-- ============================================
CREATE TABLE companies (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    company_name VARCHAR(255) NOT NULL,
    company_number VARCHAR(50),
    address TEXT,
    city VARCHAR(100),
    state VARCHAR(50),
    zip_code VARCHAR(20),
    phone VARCHAR(20),
    email VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Company Limits Table
CREATE TABLE company_limits (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    company_id UUID REFERENCES companies(id) ON DELETE CASCADE,
    daily_debit_limit DECIMAL(15, 2) DEFAULT 0,
    daily_credit_limit DECIMAL(15, 2) DEFAULT 0,
    warning_threshold_percentage INTEGER DEFAULT 80,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Expected Files Table
CREATE TABLE expected_files (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    company_id UUID REFERENCES companies(id) ON DELETE CASCADE,
    file_pattern VARCHAR(255) NOT NULL,
    frequency VARCHAR(50) NOT NULL,
    last_expected_date DATE,
    last_received_date DATE,
    status VARCHAR(20) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- ACH Files Table (Basic Info)
-- ============================================
CREATE TABLE ach_files (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    file_name VARCHAR(255) NOT NULL,
    file_path TEXT,
    company_id UUID REFERENCES companies(id) ON DELETE SET NULL,
    upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    total_debit DECIMAL(15, 2) DEFAULT 0,
    total_credit DECIMAL(15, 2) DEFAULT 0,
    record_count INTEGER DEFAULT 0,
    batch_count INTEGER DEFAULT 0,
    status VARCHAR(50) DEFAULT 'pending',
    has_exceptions BOOLEAN DEFAULT FALSE,
    is_iat BOOLEAN DEFAULT FALSE,
    processed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- Raw/Unparsed Records Tables (94-char lines)
-- ============================================
CREATE TABLE ach_records_type_1 (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    file_id UUID REFERENCES ach_files(id) ON DELETE CASCADE,
    line_number INTEGER,
    raw_data CHAR(94) NOT NULL,
    record_type_code CHAR(1),
    priority_code CHAR(2),
    immediate_destination VARCHAR(10),
    immediate_origin VARCHAR(10),
    file_creation_date CHAR(6),
    file_creation_time CHAR(4),
    file_id_modifier CHAR(1),
    record_size CHAR(3),
    blocking_factor CHAR(2),
    format_code CHAR(1),
    immediate_destination_name VARCHAR(23),
    immediate_origin_name VARCHAR(23),
    reference_code VARCHAR(8),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE ach_records_type_5 (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    file_id UUID REFERENCES ach_files(id) ON DELETE CASCADE,
    line_number INTEGER,
    raw_data CHAR(94) NOT NULL,
    record_type_code CHAR(1),
    service_class_code CHAR(3),
    company_name VARCHAR(16),
    company_discretionary_data VARCHAR(20),
    company_identification CHAR(10),
    standard_entry_class_code CHAR(3),
    company_entry_description VARCHAR(10),
    company_descriptive_date CHAR(6),
    effective_entry_date CHAR(6),
    settlement_date CHAR(3),
    originator_status_code CHAR(1),
    originating_dfi_id CHAR(8),
    batch_number CHAR(7),
    is_iat BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE ach_records_type_6 (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    file_id UUID REFERENCES ach_files(id) ON DELETE CASCADE,
    line_number INTEGER,
    raw_data CHAR(94) NOT NULL,
    record_type_code CHAR(1),
    transaction_code CHAR(2),
    receiving_dfi_id CHAR(8),
    check_digit CHAR(1),
    dfi_account_number VARCHAR(17),
    amount CHAR(10),
    individual_identification_number VARCHAR(15),
    individual_name VARCHAR(22),
    discretionary_data VARCHAR(2),
    addenda_record_indicator CHAR(1),
    trace_number CHAR(15),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE ach_records_type_8 (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    file_id UUID REFERENCES ach_files(id) ON DELETE CASCADE,
    line_number INTEGER,
    raw_data CHAR(94) NOT NULL,
    record_type_code CHAR(1),
    service_class_code CHAR(3),
    entry_addenda_count CHAR(6),
    entry_hash CHAR(10),
    total_debit CHAR(10),
    total_credit CHAR(10),
    company_identification CHAR(10),
    message_authentication_code CHAR(16),
    reserved CHAR(6),
    originating_dfi_id CHAR(8),
    batch_number CHAR(7),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE ach_records_type_9 (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    file_id UUID REFERENCES ach_files(id) ON DELETE CASCADE,
    line_number INTEGER,
    raw_data CHAR(94) NOT NULL,
    record_type_code CHAR(1),
    batch_count CHAR(6),
    entry_addenda_count CHAR(8),
    entry_hash CHAR(10),
    total_debit CHAR(12),
    total_credit CHAR(12),
    reserved CHAR(39),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- Parsed Records Tables
-- ============================================
-- Type 1: File Header
CREATE TABLE ach_file_headers (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    file_id UUID REFERENCES ach_files(id) ON DELETE CASCADE,
    priority_code INTEGER,
    immediate_destination VARCHAR(10),
    immediate_origin VARCHAR(10),
    file_creation_date VARCHAR(6),
    file_creation_time VARCHAR(4),
    file_id_modifier VARCHAR(1),
    record_size INTEGER,
    blocking_factor INTEGER,
    format_code VARCHAR(1),
    immediate_destination_name VARCHAR(23),
    immediate_origin_name VARCHAR(23),
    reference_code VARCHAR(8),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Type 5: Batch Header
CREATE TABLE ach_batch_headers (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    file_id UUID REFERENCES ach_files(id) ON DELETE CASCADE,
    service_class_code INTEGER,
    company_name VARCHAR(16),
    company_discretionary_data VARCHAR(20),
    company_identification VARCHAR(10),
    standard_entry_class_code VARCHAR(3),
    company_entry_description VARCHAR(10),
    company_descriptive_date VARCHAR(6),
    effective_entry_date VARCHAR(6),
    settlement_date VARCHAR(3),
    originator_status_code VARCHAR(1),
    originating_dfi_id VARCHAR(8),
    batch_number INTEGER,
    is_iat BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Type 6: Entry Detail (PPD - Prearranged Payments and Deposits)
CREATE TABLE ach_entry_ppd_details (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    file_id UUID REFERENCES ach_files(id) ON DELETE CASCADE,
    batch_id UUID REFERENCES ach_batch_headers(id) ON DELETE CASCADE,
    transaction_code INTEGER,
    receiving_dfi_id VARCHAR(8),
    check_digit VARCHAR(1),
    dfi_account_number VARCHAR(17),
    amount DECIMAL(15, 2),
    individual_identification_number VARCHAR(15),
    individual_name VARCHAR(22),
    discretionary_data VARCHAR(2),
    addenda_record_indicator INTEGER,
    trace_number VARCHAR(15),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Type 8: Batch Control
CREATE TABLE ach_batch_control_records (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    file_id UUID REFERENCES ach_files(id) ON DELETE CASCADE,
    service_class_code INTEGER,
    entry_addenda_count INTEGER,
    entry_hash VARCHAR(10),
    total_debit DECIMAL(15, 2),
    total_credit DECIMAL(15, 2),
    company_identification VARCHAR(10),
    message_authentication_code VARCHAR(16),
    originating_dfi_id VARCHAR(8),
    batch_number INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Type 9: File Control
CREATE TABLE ach_file_control_records (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    file_id UUID REFERENCES ach_files(id) ON DELETE CASCADE,
    batch_count INTEGER,
    entry_addenda_count INTEGER,
    entry_hash VARCHAR(10),
    total_debit DECIMAL(15, 2),
    total_credit DECIMAL(15, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- IAT Additional Tables (Addenda Records 710-716)
-- ============================================
CREATE TABLE ach_iat_addenda_records (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    file_id UUID REFERENCES ach_files(id) ON DELETE CASCADE,
    entry_detail_id UUID REFERENCES ach_entry_ppd_details(id) ON DELETE CASCADE,
    addenda_type_code VARCHAR(3),
    addenda_sequence_number VARCHAR(4),
    payment_related_information TEXT,
    foreign_correspondent_information VARCHAR(35),
    foreign_payment_amount VARCHAR(18),
    originating_dfi_name VARCHAR(35),
    originating_dfi_identification VARCHAR(34),
    originating_dfi_country_code VARCHAR(2),
    receiver_dfi_name VARCHAR(35),
    receiver_dfi_identification VARCHAR(34),
    receiver_dfi_country_code VARCHAR(2),
    receiver_account_number VARCHAR(34),
    originating_currency_code VARCHAR(3),
    receiving_currency_code VARCHAR(3),
    settlement_date VARCHAR(6),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- Exceptions Table
-- ============================================
CREATE TABLE ach_exceptions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    file_id UUID REFERENCES ach_files(id) ON DELETE CASCADE,
    exception_type VARCHAR(50) NOT NULL,
    exception_message TEXT,
    line_number INTEGER,
    raw_record CHAR(94),
    severity VARCHAR(20) DEFAULT 'error',
    resolved BOOLEAN DEFAULT FALSE,
    resolved_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- Audit Log Table
-- ============================================
CREATE TABLE audit_log (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID,
    ip_address VARCHAR(45),
    user_agent TEXT,
    method VARCHAR(10),
    url VARCHAR(500),
    request_body JSONB,
    response_status_code INTEGER,
    response_message TEXT,
    execution_time_ms INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- SDN List (Specially Designated Nationals)
-- ============================================
CREATE TABLE sdn_list (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    entity_id VARCHAR(20),
    sdn_type VARCHAR(50),
    program VARCHAR(100),
    title VARCHAR(255),
    call_sign VARCHAR(20),
    vess_type VARCHAR(100),
    tonnage VARCHAR(50),
    grt VARCHAR(50),
    vess_owner VARCHAR(255),
    remarks TEXT,
    first_name VARCHAR(255),
    last_name VARCHAR(255),
    sdn_name VARCHAR(500),
    sdn_aliases TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Index for fuzzy matching on SDN names
CREATE INDEX idx_sdn_name_gin ON sdn_list USING gin(sdn_name gin_trgm_ops);
CREATE INDEX idx_sdn_aliases_gin ON sdn_list USING gin(sdn_aliases gin_trgm_ops);

-- ============================================
-- Sanctioned Countries Table
-- ============================================
CREATE TABLE sanctioned_countries (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    country_code VARCHAR(2),
    country_name VARCHAR(255),
    program VARCHAR(100),
    entity_type VARCHAR(50),
    name VARCHAR(255),
    start_date DATE,
    end_date DATE,
    comments TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- Create Indexes for Performance
-- ============================================
CREATE INDEX idx_ach_files_company ON ach_files(company_id);
CREATE INDEX idx_ach_files_upload_date ON ach_files(upload_date DESC);
CREATE INDEX idx_ach_files_status ON ach_files(status);
CREATE INDEX idx_ach_files_has_exceptions ON ach_files(has_exceptions);

CREATE INDEX idx_ach_records_file_type1 ON ach_records_type_1(file_id);
CREATE INDEX idx_ach_records_file_type5 ON ach_records_type_5(file_id);
CREATE INDEX idx_ach_records_file_type6 ON ach_records_type_6(file_id);
CREATE INDEX idx_ach_records_file_type8 ON ach_records_type_8(file_id);
CREATE INDEX idx_ach_records_file_type9 ON ach_records_type_9(file_id);

CREATE INDEX idx_exceptions_file ON ach_exceptions(file_id);
CREATE INDEX idx_exceptions_resolved ON ach_exceptions(resolved);
CREATE INDEX idx_exceptions_severity ON ach_exceptions(severity);

CREATE INDEX idx_audit_log_created ON audit_log(created_at DESC);
CREATE INDEX idx_audit_log_ip ON audit_log(ip_address);
CREATE INDEX idx_audit_log_user ON audit_log(user_id);

CREATE INDEX idx_entry_ppd_file ON ach_entry_ppd_details(file_id);
CREATE INDEX idx_entry_ppd_batch ON ach_entry_ppd_details(batch_id);
CREATE INDEX idx_entry_ppd_name ON ach_entry_ppd_details(individual_name);

-- ============================================
-- Insert Sample Data for Testing
-- ============================================
-- Sample Company
INSERT INTO companies (company_name, company_number, address, city, state, zip_code, email)
VALUES ('ACME Corporation', '12345', '123 Main Street', 'New York', 'NY', '10001', 'finance@acme.com');

-- Sample Company Limits
INSERT INTO company_limits (company_id, daily_debit_limit, daily_credit_limit)
SELECT id, 1000000.00, 2000000.00
FROM companies WHERE company_name = 'ACME Corporation';

-- Sample Expected Files
INSERT INTO expected_files (company_id, file_pattern, frequency, last_expected_date)
SELECT id, 'ACME_ACH_*.txt', 'Daily', CURRENT_DATE
FROM companies WHERE company_name = 'ACME Corporation';

-- Sample SDN Entry for Testing
INSERT INTO sdn_list (entity_id, sdn_type, program, title, sdn_name, first_name, last_name)
VALUES ('1001', 'Individual', 'US-NDLS', 'Blocked Person', 'JOHN DOE', 'John', 'Doe');

INSERT INTO sdn_list (entity_id, sdn_type, program, title, sdn_name, first_name, last_name)
VALUES ('1002', 'Entity', 'US-NDLS', 'Blocked Entity', 'TERRORIST ORGANIZATION INC', NULL, NULL);

-- Sample Sanctioned Country
INSERT INTO sanctioned_countries (country_code, country_name, program, entity_type, name)
VALUES ('IR', 'Iran', 'IRAN', 'Country', 'Islamic Republic of Iran');

INSERT INTO sanctioned_countries (country_code, country_name, program, entity_type, name)
VALUES ('KP', 'North Korea', 'DPRK', 'Country', 'Democratic People''s Republic of Korea');

-- ============================================
-- Create Views
-- ============================================
-- View for Dashboard Summary
CREATE VIEW v_dashboard_summary AS
SELECT 
    f.id,
    f.file_name,
    f.upload_date,
    f.total_debit,
    f.total_credit,
    f.status,
    f.has_exceptions,
    f.is_iat,
    c.company_name
FROM ach_files f
LEFT JOIN companies c ON f.company_id = c.id
ORDER BY f.upload_date DESC;

-- View for Exceptions Summary
CREATE VIEW v_exceptions_summary AS
SELECT 
    e.id,
    e.exception_type,
    e.exception_message,
    e.severity,
    e.resolved,
    e.created_at,
    f.file_name,
    f.file_id
FROM ach_exceptions e
JOIN ach_files f ON e.file_id = f.id
ORDER BY e.created_at DESC;