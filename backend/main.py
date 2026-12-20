from fastapi import FastAPI
from routes.predict import router as predict_router

app = FastAPI(title="SafeRide API", version="0.1.0")

app.include_router(predict_router)


@app.get("/")
def root():
    return {"message": "SafeRide backend is running"}