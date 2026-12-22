from fastapi import APIRouter, HTTPException, Request

from backend.app.schemas.system import SystemInfoResponse
from backend.app.services.system import SystemService

router = APIRouter()


@router.get(
    "/info",
    response_model=SystemInfoResponse,
)
def get_system_info(request: Request):

    collector = request.app.state.cpu_collector
    cpu_usage = collector.get_usage()

    if cpu_usage is None:
        raise HTTPException(
            status_code=503,
            detail="CPU metrics are not initialized",
        )

    return SystemService.get_system_info(cpu_usage)
