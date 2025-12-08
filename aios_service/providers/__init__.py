"""Provider adapters for email/calendar capabilities."""

from .gmail import GmailProvider
from .outlook_email import OutlookEmailProvider
from .google_calendar import GoogleCalendarProvider
from .outlook_calendar import OutlookCalendarProvider

__all__ = [
    "GmailProvider",
    "OutlookEmailProvider",
    "GoogleCalendarProvider",
    "OutlookCalendarProvider",
]

