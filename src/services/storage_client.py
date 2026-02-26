import boto3
from botocore.exceptions import ClientError

from src.core.config import settings
from src.core.exceptions import DomainError


class StorageClient:
    def __init__(self) -> None:
        self._s3 = boto3.client(
            "s3",
            aws_access_key_id=settings.aws_access_key_id,
            aws_secret_access_key=settings.aws_secret_access_key,
            region_name=settings.aws_region,
        )

    def generate_signed_url(self, key: str, expires_in: int = 3600) -> str:
        try:
            return self._s3.generate_presigned_url(
                "get_object",
                Params={"Bucket": settings.aws_s3_bucket, "Key": key},
                ExpiresIn=expires_in,
            )
        except ClientError as exc:
            raise DomainError(f"Storage error: {exc}") from exc
