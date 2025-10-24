import os
from tortoise.config import TortoiseORMConfig

TORTOISE_ORM = TortoiseORMConfig(
    dict(
        connections={"default": os.getenv("DATABASE_URL")},
        apps={
            "models": {
                "models": ["app.models", "aerich.models"],
                "default_connection": "default",
            },
        },
    )
)