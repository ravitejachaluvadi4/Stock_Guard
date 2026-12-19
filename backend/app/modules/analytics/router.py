from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.modules.analytics.schemas import OverviewResponse
from app.modules.analytics.service import get_overview
from app.modules.auth.dependencies import get_current_user
from app.modules.users.models import User

router = APIRouter(prefix="/analytics", tags=["Analytics"])

@router.get("/overview", response_model=OverviewResponse)
def overview(db: Session = Depends(get_db), _: User = Depends(get_current_user)) -> OverviewResponse:
    return get_overview(db)
