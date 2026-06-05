from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
from fastapi.security import APIKeyHeader
from src.dependencies.auth import get_current_user
from src.api.v1.organization import router as organizations_router
from src.api.v1.users import router as users_router
from src.api.v1.internships import router as internships_router
from src.api.v1.daily_log import router as daily_logs_router
from src.api.v1.documents import router as documents_router
from src.api.v1.evaluations import router as evaluations_router
from src.api.v1.members import router as members_router
from src.api.v1.batches import router as batches_router
from src.api.v1.notifications import router as notifications_router
from src.api.v1.invitations import router as invitations_router
from src.api.v1.profiles import router as profiles_router
from src.core.config import settings

api_key_header = APIKeyHeader(name="x-api-key", auto_error=False)

app = FastAPI(
    title="PractiCore API",
    version="0.1.0",
    docs_url="/docs" if settings.ENVIRONMENT == "development" else None,
    redoc_url="/redoc" if settings.ENVIRONMENT == "development" else None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(organizations_router)
app.include_router(users_router)
app.include_router(internships_router)
app.include_router(daily_logs_router)
app.include_router(documents_router)
app.include_router(evaluations_router)
app.include_router(members_router)
app.include_router(batches_router)
app.include_router(notifications_router)
app.include_router(invitations_router)
app.include_router(profiles_router)


def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = get_openapi(
        title="PractiCore API",
        version="0.1.0",
        routes=app.routes,
    )
    openapi_schema["components"]["securitySchemes"] = {
        "ApiKeyAuth": {
            "type": "apiKey",
            "in": "header",
            "name": "x-api-key",
        }
    }
    openapi_schema["security"] = [{"ApiKeyAuth": []}]
    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi


@app.get("/")
async def root():
    return {"message": "PractiCore API is running"}


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/me")
async def me(current_user=Depends(get_current_user)):
    return {
        "id": current_user["id"],
        "name": current_user["name"],
        "email": current_user["email"],
        "role": current_user["role"],
        "organization_id": current_user["organization_id"],
    }
