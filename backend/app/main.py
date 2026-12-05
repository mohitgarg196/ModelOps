from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import CORS_ORIGINS
from app.api.dataset_routes import router as dataset_router
from app.api.training_routes import router as training_router
from app.api.prediction_routes import router as prediction_router
from app.api.monitoring_routes import router as monitoring_router

app = FastAPI(
    title="ModelOps",
    description="A learning platform for the insurance ML lifecycle",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(dataset_router)
app.include_router(training_router)
app.include_router(prediction_router)
app.include_router(monitoring_router)

@app.get("/")
def root():
    return {"message": "Welcome to ModelOps", "status": "running"}

@app.get("/health")
def health():
    return {"status": "healthy"}
