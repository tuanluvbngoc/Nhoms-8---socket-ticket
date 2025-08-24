from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from contextlib import contextmanager


# db
DATABASE_URL = "mysql+mysqlconnector://root:123456@localhost:3306/ticket_order"

# create engine and session
engine = create_engine(DATABASE_URL, echo=False)

SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


# base
Base = declarative_base()


def get_session():
    return SessionLocal()

@contextmanager
def session_scope():
    session = get_session()
    try:
        yield session
        session.commit()
    except Exception as e:
        session.rollback()
        raise e
    finally:
        session.close()

