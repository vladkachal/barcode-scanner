from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    tg_bot_token: str
    tg_target_thread_id: int

    google_credentials_path: str = "./google-credentials.json"
    google_spreadsheet_id: str
    google_worksheet_id: int = 0

    log_level: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )


settings = Settings()
