from fastapi import FastAPI
from .routers import attendance, classes, reports, students, teachers

app=FastAPI(title="SmartAttend API",version="1.0.0",description="Student attendance management API")
for router in (students.router,teachers.router,classes.router,attendance.router,reports.router):
    app.include_router(router,prefix="/api/v1")
@app.get("/health",tags=["health"])
def health():return {"status":"ok"}
