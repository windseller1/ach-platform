from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import time
import uuid
from datetime import datetime

from database import engine, Base
from api.v1.routes import files, companies, exceptions, audit, search, ofac


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="ACH Platform API",
    description="ACH File Processing and Management API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def audit_logging_middleware(request: Request, call_next):
    request_id = str(uuid.uuid4())
    start_time = time.time()
    
    response = await call_next(request)
    
    execution_time = int((time.time() - start_time) * 1000)
    
    from sqlalchemy import text
    from database import SessionLocal
    
    db = SessionLocal()
    try:
        audit_entry = {
            "ip_address": request.client.host if request.client else "unknown",
            "user_agent": request.headers.get("user-agent", "unknown"),
            "method": request.method,
            "url": str(request.url),
            "response_status_code": response.status_code,
            "execution_time_ms": execution_time,
            "created_at": datetime.utcnow()
        }
        
        db.execute(text("""
            INSERT INTO audit_log (id, ip_address, user_agent, method, url, response_status_code, execution_time_ms, created_at)
            VALUES (:id, :ip_address, :user_agent, :method, :url, :response_status_code, :execution_time_ms, :created_at)
        """), {"id": request_id, **audit_entry})
        db.commit()
    except Exception as e:
        print(f"Audit log error: {e}")
    finally:
        db.close()
    
    return response


app.include_router(files.router, prefix="/api/v1/files", tags=["Files"])
app.include_router(companies.router, prefix="/api/v1/companies", tags=["Companies"])
app.include_router(exceptions.router, prefix="/api/v1/exceptions", tags=["Exceptions"])
app.include_router(audit.router, prefix="/api/v1/audit", tags=["Audit"])
app.include_router(search.router, prefix="/api/v1/search", tags=["Search"])
app.include_router(ofac.router, prefix="/api/v1/ofac", tags=["OFAC"])


@app.get("/", tags=["Root"])
async def root():
    return {"message": "ACH Platform API", "version": "1.0.0", "docs": "/docs"}


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow()}