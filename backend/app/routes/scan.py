from math import ceil

from fastapi import APIRouter, Depends, Query, status, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.scan import Scan, ScanStatus
from app.schemas.scan import ScanRead, ScanCreate, ScanList
from app.models.user import User
from app.security import get_current_user


router = APIRouter(
    prefix="/scans",
    tags=["Scans"],
)

# response_model tells FastAPI that the endpoint returns a list of ScanRead objects.


# GET: Retrieve scans with pagination
@router.get("/", response_model=ScanList)
def get_scans(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    offset = (page - 1) * page_size

    total = db.scalar(
        select(func.count()).select_from(Scan).where(Scan.user_id == current_user.id)
    ) or 0

    scans = db.scalars(
        select(Scan)
        .where(Scan.user_id == current_user.id)
        .order_by(Scan.id.asc())
        .offset(offset)
        .limit(page_size)
    ).all()

    return {
        "items": scans,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": ceil(total / page_size),
    }



# GET: Retrieve one scan belonging to the logged-in user
@router.get("/{scan_id}", response_model=ScanRead)
def get_scan(
    scan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    scan = db.scalar(
        select(Scan).where(
            Scan.id == scan_id,
            Scan.user_id == current_user.id,
        )
    )

    if scan is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scan not found",
        )

    return scan



# POST: Create a new scan
@router.post(
    "/",
    response_model=ScanRead,
    status_code=status.HTTP_201_CREATED,
)
def create_scan(
    scan_data: ScanCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    new_scan = Scan(
        user_id=current_user.id,
        repository_url=str(scan_data.repository_url),
        status=ScanStatus.PENDING,
        findings_count=0,
    )

    try:
        db.add(new_scan)
        db.commit()
        db.refresh(new_scan)
    except Exception:
        db.rollback()
        raise

    return new_scan



# DELETE: Delete a scan belonging to the logged-in user
@router.delete("/{scan_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_scan(
    scan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    scan = db.scalar(
        select(Scan).where(
            Scan.id == scan_id,
            Scan.user_id == current_user.id,
        )
    )

    if scan is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scan not found",
        )

    db.delete(scan)
    db.commit()

    return None
