"""Settings come from environment variables, so one test suite can run against any stand."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    base_url: str = os.getenv("PETSTORE_URL", "https://petstore3.swagger.io/api/v3")
    api_key: str = os.getenv("PETSTORE_API_KEY", "special-key")  # public demo key from the Petstore docs
    timeout: float = float(os.getenv("API_TIMEOUT", "15"))
    service_key: str = os.getenv("SERVICE_KEY", "petstore")
    coverage_dir: str = os.getenv("COVERAGE_DIR", "swagger-coverage/raw")

    @property
    def openapi_url(self) -> str:
        return f"{self.base_url}/openapi.json"


settings = Settings()
