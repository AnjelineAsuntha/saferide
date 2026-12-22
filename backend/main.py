from fastapi import FastAPI
from routes.predict import router as predict_router
from fastapi.middleware.cors import CORSMiddleware
app = FastAPI(title="SafeRide API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(predict_router)


@app.get("/")
def root():
    return {"message": "SafeRide backend is running"}