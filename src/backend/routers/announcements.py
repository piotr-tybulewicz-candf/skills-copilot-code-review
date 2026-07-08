"""
Announcement endpoints for the High School Management System API
"""

from datetime import date, datetime
from typing import Any, Dict, List, Optional
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from ..database import announcements_collection, teachers_collection

router = APIRouter(
    prefix="/announcements",
    tags=["announcements"]
)


class AnnouncementPayload(BaseModel):
    message: str = Field(..., min_length=1, max_length=500)
    expiration_date: str
    start_date: Optional[str] = None


def _ensure_iso_date(value: str, field_name: str) -> str:
    try:
        date.fromisoformat(value)
        return value
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=f"{field_name} must be in YYYY-MM-DD format"
        ) from exc


def _validate_dates(start_date: Optional[str], expiration_date: str) -> Dict[str, Optional[str]]:
    start = _ensure_iso_date(start_date, "start_date") if start_date else None
    expiry = _ensure_iso_date(expiration_date, "expiration_date")

    if start and start > expiry:
        raise HTTPException(
            status_code=400,
            detail="start_date cannot be later than expiration_date"
        )

    return {
        "start_date": start,
        "expiration_date": expiry
    }


def _require_teacher(teacher_username: Optional[str]) -> Dict[str, Any]:
    if not teacher_username:
        raise HTTPException(status_code=401, detail="Authentication required for this action")

    teacher = teachers_collection.find_one({"_id": teacher_username})
    if not teacher:
        raise HTTPException(status_code=401, detail="Invalid teacher credentials")

    return teacher


def _serialize_announcement(doc: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "id": doc.get("_id"),
        "message": doc.get("message", ""),
        "start_date": doc.get("start_date"),
        "expiration_date": doc.get("expiration_date"),
        "created_at": doc.get("created_at")
    }


@router.get("", response_model=List[Dict[str, Any]])
@router.get("/", response_model=List[Dict[str, Any]])
def get_announcements(
    active_only: bool = True,
    teacher_username: Optional[str] = Query(None)
) -> List[Dict[str, Any]]:
    """
    Get announcements.

    - active_only=true (default): returns only currently active, non-expired announcements
    - active_only=false: returns all announcements (requires teacher authentication)
    """
    query: Dict[str, Any] = {}

    if active_only:
        today = date.today().isoformat()
        query = {
            "expiration_date": {"$gte": today},
            "$or": [
                {"start_date": {"$exists": False}},
                {"start_date": None},
                {"start_date": ""},
                {"start_date": {"$lte": today}}
            ]
        }
    else:
        _require_teacher(teacher_username)

    docs = announcements_collection.find(query).sort("created_at", -1)
    return [_serialize_announcement(doc) for doc in docs]


@router.post("", response_model=Dict[str, Any])
def create_announcement(
    payload: AnnouncementPayload,
    teacher_username: Optional[str] = Query(None)
) -> Dict[str, Any]:
    """Create an announcement (requires teacher authentication)."""
    _require_teacher(teacher_username)

    dates = _validate_dates(payload.start_date, payload.expiration_date)
    now = datetime.utcnow().replace(microsecond=0).isoformat()
    message = payload.message.strip()

    if not message:
        raise HTTPException(status_code=400, detail="message cannot be empty")

    announcement_id = str(uuid4())
    announcement_doc = {
        "_id": announcement_id,
        "message": message,
        "start_date": dates["start_date"],
        "expiration_date": dates["expiration_date"],
        "created_at": now
    }

    announcements_collection.insert_one(announcement_doc)
    return _serialize_announcement(announcement_doc)


@router.put("/{announcement_id}", response_model=Dict[str, Any])
def update_announcement(
    announcement_id: str,
    payload: AnnouncementPayload,
    teacher_username: Optional[str] = Query(None)
) -> Dict[str, Any]:
    """Update an announcement (requires teacher authentication)."""
    _require_teacher(teacher_username)

    if not announcements_collection.find_one({"_id": announcement_id}):
        raise HTTPException(status_code=404, detail="Announcement not found")

    dates = _validate_dates(payload.start_date, payload.expiration_date)
    message = payload.message.strip()

    if not message:
        raise HTTPException(status_code=400, detail="message cannot be empty")

    announcements_collection.update_one(
        {"_id": announcement_id},
        {
            "$set": {
                "message": message,
                "start_date": dates["start_date"],
                "expiration_date": dates["expiration_date"]
            }
        }
    )

    updated = announcements_collection.find_one({"_id": announcement_id})
    return _serialize_announcement(updated)


@router.delete("/{announcement_id}", response_model=Dict[str, str])
def delete_announcement(
    announcement_id: str,
    teacher_username: Optional[str] = Query(None)
) -> Dict[str, str]:
    """Delete an announcement (requires teacher authentication)."""
    _require_teacher(teacher_username)

    result = announcements_collection.delete_one({"_id": announcement_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Announcement not found")

    return {"message": "Announcement deleted"}
