import boto3
from botocore.exceptions import ClientError
from .config import settings

class S3Client:
    def __init__(self):
        kwargs = {}
        if settings.S3_ENDPOINT:
            kwargs["endpoint_url"] = settings.S3_ENDPOINT
        self.s3 = boto3.client(
            "s3",
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID or None,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY or None,
            region_name=settings.AWS_REGION or None,
            **kwargs
        )

    def upload_fileobj(self, fileobj, bucket, key):
        fileobj.seek(0)
        self.s3.upload_fileobj(fileobj, bucket, key)

    def get_object_url(self, bucket, key, expires_in=3600):
        # si usas MinIO con endpoint público, esto devuelve la url directa
        if settings.S3_ENDPOINT:
            return f"{settings.S3_ENDPOINT}/{bucket}/{key}"
        try:
            return self.s3.generate_presigned_url('get_object', Params={'Bucket': bucket, 'Key': key}, ExpiresIn=expires_in)
        except ClientError:
            return ""
