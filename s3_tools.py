import boto3
from io import BytesIO
from strands import tool
import mimetypes

# For PDF parsing
from pypdf import PdfReader

AWS_PROFILE = "my-sso-profile"
S3_BUCKET = "<YOUR_BUCKET_NAME>"


def get_s3_client():
    return boto3.Session(profile_name=AWS_PROFILE).client("s3")


@tool
def upload_document_to_s3(file_bytes: bytes, file_name: str, s3_key: str) -> str:
    # Restrict allowed types
    ext = file_name.lower().split(".")[-1]
    if ext not in ["pdf", "txt"]:
        return "Error: Only PDF and TXT files allowed!"
    s3 = get_s3_client()
    s3.upload_fileobj(BytesIO(file_bytes), S3_BUCKET, s3_key)
    return f"Uploaded {file_name} to s3://{S3_BUCKET}/{s3_key}"


@tool
def read_s3_file(s3_key: str) -> str:
    """
    Reads and extracts text content from PDF or TXT file stored in S3
    """
    s3 = get_s3_client()
    obj = s3.get_object(Bucket=S3_BUCKET, Key=s3_key)
    data = obj["Body"].read()
    ext = s3_key.lower().split(".")[-1]
    if ext == "txt":
        text = data.decode("utf-8", errors="ignore")
    elif ext == "pdf":
        reader = PdfReader(BytesIO(data))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
    else:
        text = "Error: File type not supported for text extraction"
    return text


@tool
def download_document_from_s3(s3_key: str) -> bytes:
    """
    Downloads file as bytes for saving/downloading
    """
    s3 = get_s3_client()
    file_stream = BytesIO()
    s3.download_fileobj(S3_BUCKET, s3_key, file_stream)
    file_stream.seek(0)
    return file_stream.read()
