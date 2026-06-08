from router.endponits import app
from fastapi import FastAPI
def main():
    import uvicorn
    uvicorn.run(app)


if __name__ == "__main__":
    main()
