from aiogram.filters import BaseFilter
from aiogram.types import TelegramObject, User

from app.core.config import settings

class AdminFilter(BaseFilter):

    async def __call__(
        self,
        event: TelegramObject,
        event_from_user: User | None = None,
    ) -> bool:

        if event_from_user is None:
            return False

        return event_from_user.id == settings.ADMIN_ID
    