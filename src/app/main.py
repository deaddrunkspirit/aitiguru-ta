from fastapi import FastAPI
from .services.api import router
import uvicorn


app = FastAPI()

app.include_router(router)

def main():
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )

if __name__ == '__main__':
    main()

