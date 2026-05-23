from app.db.base import Base
from app.db.session import engine

# import models so sqlalchemy registers them
from app.db import models


def init_db():
    Base.metadata.create_all(bind=engine)
    print("db tables created")


if __name__ == "__main__":
    init_db()