from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.database import engine, Base
from app.api.routes import auth, suppliers, procurement, evaluation, dashboard, admin, reports

Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Supplier Selection System", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

app.include_router(auth.router)
app.include_router(suppliers.router)
app.include_router(procurement.router)
app.include_router(evaluation.router)
app.include_router(dashboard.router)
app.include_router(admin.router)
app.include_router(reports.router)


@app.get("/api/health")
def health():
    return {"status": "healthy"}
