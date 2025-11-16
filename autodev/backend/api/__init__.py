"""AutoDev API Router"""

from fastapi import APIRouter
from .routes import analyze, github, upload

router = APIRouter()

# Include sub-routers
router.include_router(analyze.router, prefix="/analyze", tags=["Analysis"])
router.include_router(github.router, prefix="/github", tags=["GitHub"])
router.include_router(upload.router, prefix="/upload", tags=["Upload"])

__all__ = ['router']
