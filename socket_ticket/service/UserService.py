from service.dbhelper import session_scope
from entity.Model import User


def get_user_by_id(user_id):
    with session_scope() as session:
        user = session.query(User).filter(
            User.id == user_id,
            User.is_deleted == False
        ).first()
        return user

def get_all_users():
    with session_scope() as session:
        return session.query(User).all()

def login(username, password):
    with session_scope() as session:
        user = session.query(User).filter(
            User.username == username,
            True != User.is_deleted
        ).first()

        if user and user.password == password:
            return user
        return None


def register(username, password):
    with session_scope() as session:
        user = User(username=username, password=password, role="USER")
        session.add(user)
