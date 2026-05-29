"""
Shared rate limiter (slowapi). Import `limiter` and decorate routes with
`@limiter.limit("5/minute")`. The route must accept `request: Request`.
"""
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
