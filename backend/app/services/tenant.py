from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.api.auth import get_current_user
from app.db import get_db
from app.models.organization import MembershipModel, UserModel

def get_current_membership(
    user: UserModel = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MembershipModel:
    membership = (
        db.query(MembershipModel)
        .filter(MembershipModel.user_id == user.id)
        .first()
    )
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User has no organization membership",
        )
    return membership
