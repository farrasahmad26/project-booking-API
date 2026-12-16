from app.routers.auth import router as auth_router
from app.routers.bookings import router as bookings_router
from app.routers.schedules import router as schedule_router
from app.routers.users import router as users_router
from app.routers.venues import router as venues_router
from fastapi import FastAPI

app = FastAPI()

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(venues_router)
app.include_router(schedule_router)
app.include_router(bookings_router)


@app.get("/")
def root():
    return {"message": "Booking API is running"}


@app.get("/health")
def health_check():
    return {"status": "ok"}
