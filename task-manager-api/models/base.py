from database import db


class BaseModel(db.Model):
    __abstract__ = True

    @classmethod
    def find(cls, entity_id):
        return db.session.get(cls, entity_id)

    @classmethod
    def find_all(cls):
        return db.session.scalars(db.select(cls).order_by(cls.id)).all()

    @classmethod
    def count(cls):
        return db.session.scalar(db.select(db.func.count(cls.id)))

    def assign(self, fields):
        for name, value in fields.items():
            setattr(self, name, value)

    def save(self):
        db.session.add(self)
        db.session.commit()

    def delete(self):
        db.session.delete(self)
        db.session.commit()
