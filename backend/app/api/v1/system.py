from fastapi import APIRouter, Depends, HTTPException, Request

from backend.app.schemas.system import SystemInfoResponse
from backend.app.security.dependencies import get_current_active_user
from backend.app.services.system import SystemService

router = APIRouter()


@router.get(
    "/info",
    response_model=SystemInfoResponse,
    dependencies=[Depends(get_current_active_user)],
    summary="Get system metrics",
    description="Returns system metrics for authenticated active users.",
    responses={
        401: {"description": "Authentication failed"},
        503: {"description": "CPU metrics are not initialized"},
    },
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
