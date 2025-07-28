from fastapi import FastAPI
from backend.routes import ( agentRoute, patrolRoutes, checkPointsRoutes, \
    preferences_groups, buildingsRoute, dashboardRoute, \
    realtimeLocationRoute, chatRoute)
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Agent Management API",
    version="1.0.0",
    description="API to manage active and inactive agents."
)

# Optional: Set CORS if needed
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include your router
app.include_router(agentRoute.router, prefix="/agents", tags=["Agents"])
app.include_router(patrolRoutes.router, prefix="/patrols", tags=["Patrols"])
app.include_router(checkPointsRoutes.router, prefix="/checkpoints", tags=["CheckPoints"])

app.include_router(preferences_groups.router, prefix="/meta", tags=["preferences & groups"])
app.include_router(buildingsRoute.router, prefix="/buildings", tags=["Buildings"])
app.include_router(dashboardRoute.router, prefix="/kpis", tags=["Dashboard"])
app.include_router(realtimeLocationRoute.router, prefix="/location", tags=["locations"])
app.include_router(chatRoute.router, tags=["Chat"])

# Optionally add root route
@app.get("/")
async def root():
    return {"message": "Agent Management API is running"}
