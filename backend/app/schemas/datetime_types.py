from datetime import datetime
from typing import Annotated

from pydantic import PlainSerializer

# Время в ответах — ISO 8601 с часовым поясом (БД хранит timestamptz)
UtcDateTime = Annotated[datetime, PlainSerializer(lambda v: v.isoformat(), return_type=str, when_used="json")]
