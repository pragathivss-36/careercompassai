from pydantic import BaseModel


class NotificationMarkReadRequest(BaseModel):
    is_read: bool = True
