
from functools import lru_cache

from pydantic import BaseModel, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class PostgresConfig(BaseModel):
    host: str = "postgres"
    port: int = 5432
    database: str
    user: str
    password: SecretStr

    @property
    def jdbc_url(self) -> str:
        return (
            f"jdbc:postgresql://"
            f"{self.host}:{self.port}/{self.database}"
        )


class MinioConfig(BaseModel):
    endpoint: str = "minio:9000"
    access_key: str
    secret_key: SecretStr
    bucket: str = "olist"
    secure: bool = False


class SparkConfig(BaseModel):
    master: str = "spark://spark-master:7077"
    worker_cores: int = 2
    worker_memory: str = "2g"


class AirflowConfig(BaseModel):
    port: int = 8080
    admin_username: str = "admin"
    admin_password: SecretStr
    admin_email: str = "admin@example.com"


class Settings(BaseSettings):
    project_name: str = "olist-data-platform"

    postgres: PostgresConfig
    minio: MinioConfig
    spark: SparkConfig = SparkConfig()
    airflow: AirflowConfig

    model_config = SettingsConfigDict(
        env_file=".env",
        env_nested_delimiter="__",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
