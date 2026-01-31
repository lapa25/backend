from typing import Iterable

from models.user import User


def select_top_users_by_rate(users: Iterable[User], top_size: int) -> list[User]:
    sort: list[User] = sorted(users, key=lambda u: u.rate, reverse=True)
    return sort[:top_size]
