from typing import Iterable

from models.comment import Comment
from models.user import User


def filter_comments_by_author(comments: Iterable[Comment], author: User) -> list[Comment]:
    result: list[Comment] = []
    for c in comments:
        if c.author_id == author.id:
            result.append(c)
    return result
