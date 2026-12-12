"""Ограничение числа неудачных входов: не больше max_attempts за window секунд на ключ (IP + e-mail).
Хранится в памяти процесса: при нескольких воркерах лимит действует на каждый отдельно (для продакшена — Redis/шлюз)."""

import time
from collections import defaultdict, deque
from collections.abc import Callable

from app.core.errors import TooManyRequestsError


class FailureLimiter:
    def __init__(self, max_attempts: int, window_seconds: int, clock: Callable[[], float] = time.monotonic) -> None:
        self.max_attempts, self.window, self.clock = max_attempts, window_seconds, clock
        self._failures: dict[str, deque[float]] = defaultdict(deque)

    def _prune(self, key: str) -> deque[float]:
        queue = self._failures[key]
        while queue and queue[0] <= self.clock() - self.window:
            queue.popleft()
        if not queue:
            self._failures.pop(key, None)
            return deque()
        return queue

    def ensure_allowed(self, key: str) -> None:
        queue = self._prune(key)
        if len(queue) >= self.max_attempts:
            retry = max(1, int(queue[0] + self.window - self.clock()) + 1)
            raise TooManyRequestsError("Слишком много неудачных попыток входа, попробуйте позже", retry)

    def register_failure(self, key: str) -> None:
        self._prune(key)
        self._failures[key].append(self.clock())

    def reset(self, key: str) -> None:
        self._failures.pop(key, None)
