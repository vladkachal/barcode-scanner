import asyncio
import datetime
import logging

from gspread import service_account
from gspread.utils import ValueInputOption

from src.core.config import settings

from .exceptions import SheetsError, SheetsUnavailableError
from .models import SheetRecord

logger = logging.getLogger(__name__)


class GoogleSheetsClient:
    def __init__(self) -> None:
        if not settings.google_credentials_path:
            raise SheetsError("google_credentials_path is required")  # noqa TRY003

        if not settings.google_spreadsheet_id:
            raise SheetsError("google_spreadsheet_id is required")  # noqa TRY003

        self.client = service_account(filename=settings.google_credentials_path)
        self.spreadsheet = self.client.open_by_key(settings.google_spreadsheet_id)
        self.worksheet = self.spreadsheet.get_worksheet_by_id(
            settings.google_worksheet_id
        )

    async def append_rows(self, records: list[SheetRecord]) -> None:
        if not records:
            return

        rows = [self._to_row(r) for r in records]

        try:
            logger.info("Appending %d rows to Google Sheets", len(rows))
            await asyncio.to_thread(
                self.worksheet.append_rows,
                rows,
                value_input_option=ValueInputOption.user_entered,
            )
        except Exception as e:
            raise SheetsUnavailableError(str(e)) from e

    @staticmethod
    def _to_row(record: SheetRecord) -> list[str]:
        return [
            record.timestamp.isoformat(),
            str(record.user_id),
            record.username or "",
            record.order or "",
            record.barcode or "",
            record.message_url or "",
        ]

    @staticmethod
    def build_sheet_records(
        *,
        user_id: int,
        username: str | None,
        results: list,
    ) -> list[SheetRecord]:
        timestamp = datetime.datetime.now(tz=datetime.UTC)
        return [
            SheetRecord(
                timestamp=timestamp,
                user_id=user_id,
                username=username,
                message_url=r.link,
                order=r.order,
                barcode=r.barcode,
            )
            for r in results
        ]
