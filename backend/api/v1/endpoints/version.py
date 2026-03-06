# © 2026 TechEmpower. All rights reserved.
# No part of this material may be copied, shared, reproduced, or distributed without written permission

from fastapi import APIRouter
from fastapi.responses import PlainTextResponse
from services.version_service import get_version

router = APIRouter()

@router.get("/", response_class=PlainTextResponse)
def version():
    return str(get_version())

