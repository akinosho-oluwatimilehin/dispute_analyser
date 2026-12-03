from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from schemas import DisputeAnalysis, DisputeRequest
from dispute_analyser import parse_result

app = FastAPI()

@app.post("/Document")
async def submit_complaint(request: DisputeRequest):
    try:
        result = await parse_result(request.customer_message)
        return result.model_dump()

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# @app.post("/Document")
# async def submit_complaint(request: DisputeRequest):
#     result = await parse_result(request.customer_message)
#     return result.model_dump()