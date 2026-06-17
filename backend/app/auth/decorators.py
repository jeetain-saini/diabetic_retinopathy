"""Permission decorators for non-route (service/util) functions.

Routes use the dependency guards in `dependencies.py`; these decorators cover
plain async functions that receive a `current_user` keyword argument.
"""

from __future__ import annotations

import functools
from typing import Callable

from fastapi import HTTPException, status

from app.auth.permissions import Permission, has_permission
from app.models.user import User


def require_permissions(*perms: Permission) -> Callable:
    def wrapper(fn: Callable) -> Callable:
        @functools.wraps(fn)
        async def inner(*args, **kwargs):
            user: User | None = kwargs.get("current_user")
            if user is None or not all(has_permission(user.role, p) for p in perms):
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                    detail="You do not have permission to perform this action.")
            return await fn(*args, **kwargs)

        return inner

    return wrapper
