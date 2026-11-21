# defining exactly which fields are exposed to the client.
# Pydantic response schema to define exactly what data our API should return.
from datetime import datetime

from pydantic import BaseModel, ConfigDict, HttpUrl, field_validator

from app.models.scan import ScanStatus


from pydantic import Field


# Incoming request schema
class ScanCreate(BaseModel):
    repository_url: HttpUrl

    @field_validator("repository_url")
    @classmethod
    def validate_repository_url(cls, value: HttpUrl) -> HttpUrl:
        if value.scheme != "https":
            raise ValueError("Repository URL must use HTTPS")

        if value.host != "github.com":
            raise ValueError("Only GitHub repositories are supported")

        if value.port not in (None, 443):
            raise ValueError("Custom ports are not allowed")

        if value.username or value.password:
            raise ValueError("Credentials are not allowed in repository URLs")

        path_parts = value.path.strip("/").split("/")

        if len(path_parts) != 2:
            raise ValueError(
                "Repository URL must contain an owner and repository name"
            )

        owner, repository = path_parts

        if not owner or not repository:
            raise ValueError("Invalid GitHub repository URL")

        if repository.endswith(".git"):
            repository = repository[:-4]

        if not repository:
            raise ValueError("Invalid repository name")

        return value



# Outgoing response schema
class ScanRead(BaseModel):
    id: int
    repository_url: str
    status: ScanStatus
    findings_count: int
    created_at: datetime

class ScanList(BaseModel):
    items: list[ScanRead]
    total: int
    page: int
    page_size: int
    total_pages: int
    
    model_config = ConfigDict(from_attributes=True)


# This tells Pydantic to read values from Python object attributes, including SQLAlchemy model instances. Without it, Pydantic would expect dictionary-like input by default.