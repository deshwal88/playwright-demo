from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
import os
from main import run_robot

app = FastAPI(title="Playwright Robot API")

class RunRequest(BaseModel):
    product: str = "Sauce Labs Backpack"
    headless: bool = True

@app.post("/run")
def run_task(req: RunRequest):

    os.environ["HEADLESS"] = "0" if not req.headless else "1"
    try:
        result = run_robot(product_name=req.product)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run("api:app", host="0.0.0.0", port=3000)
