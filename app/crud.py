"""Database CRUD operations for incidents."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Incident


def create_incident(db: Session, **fields) -> Incident:
    incident = Incident(**fields)
    db.add(incident)
    db.commit()
    db.refresh(incident)
    return incident


def get_incident(db: Session, incident_id: int) -> Incident | None:
    return db.get(Incident, incident_id)


def list_incidents(db: Session, limit: int = 100) -> list[Incident]:
    stmt = select(Incident).order_by(Incident.id.desc()).limit(limit)
    return list(db.scalars(stmt))


# TODO(student, Extension 8: /metrics Endpoint):
#   add aggregate queries here, e.g. counts grouped by severity and by service.
# def metrics(db: Session) -> dict: ...


# TODO(student, Extension 9: Human Review Queue):
#   add a query that returns incidents where needs_human_review is True.
# def review_queue(db: Session) -> list[Incident]: ...
