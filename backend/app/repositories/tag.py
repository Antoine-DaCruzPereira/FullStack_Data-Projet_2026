from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.tag import Tag


class TagRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_or_create_many(self, labels: list[str]) -> list[Tag]:
        if not labels:
            return []

        statement = select(Tag).where(Tag.label.in_(labels))
        existing = list(self.db.scalars(statement))
        existing_by_label = {tag.label: tag for tag in existing}
        missing_by_label = {
            label: Tag(label=label)
            for label in labels
            if label not in existing_by_label
        }
        self.db.add_all(missing_by_label.values())
        self.db.flush()
        return [
            existing_by_label.get(label) or missing_by_label[label]
            for label in labels
        ]

    def list_for_catalog(self) -> list[Tag]:
        statement = (
            select(Tag)
            .where(Tag.items.any())
            .order_by(Tag.label)
        )
        return list(self.db.scalars(statement))
