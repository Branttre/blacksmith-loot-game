# main.py
from fastapi import FastAPI
from routes import discovery_api
from routes import game_api  # Uncomment when game_api is added

app = FastAPI()
app.include_router(discovery_api.router)
app.include_router(game_api.router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
