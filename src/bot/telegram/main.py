from telegram.ext import Application

from src.core.config import settings
from src.core.logging import setup_logging
from src.integrations.sheets.google import GoogleSheetsClient

from .handlers import register_handlers


def create_app() -> Application:
    application = Application.builder().token(settings.tg_bot_token).build()
    application.bot_data["google_sheets_client"] = GoogleSheetsClient()
    register_handlers(application)
    return application


def main() -> None:
    setup_logging()
    app = create_app()
    app.run_polling()


if __name__ == "__main__":
    main()
