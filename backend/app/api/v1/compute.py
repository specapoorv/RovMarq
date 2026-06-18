from fastapi import APIRouter, Depends
import asyncio
from ...api.deps import get_executor
from ...compute.local_engine import execute_heavy_coordinate_transform
from ...compute.agent_engine import run_agent_diagnostics

router = APIRouter()

@router.post("/analyze")
async def analyze_data(payload: dict, executor = Depends(get_executor)):
    """
    Offloads heavy local tasks to ProcessPoolExecutor.
    """
    loop = asyncio.get_running_loop()
    
    # Execute in the standalone process space to keep threads 1, 2, and 3 clear
    result = await loop.run_in_executor(
        executor, 
        execute_heavy_coordinate_transform, 
        payload
    )
    
    return result

@router.post("/diagnostics")
async def run_diagnostics(payload: dict):
    """
    Invokes the LangGraph Agent for fault isolation and fix suggestions.
    """
    telemetry_data = payload.get("telemetry_history", [])
    result = await run_agent_diagnostics(telemetry_data)
    return result
