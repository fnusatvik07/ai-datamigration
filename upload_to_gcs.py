from dotenv import load_dotenv
import os
from pathlib import Path
from google.cloud import storage

load_dotenv()

def upload_file_to_gcs(local_file: Path):
    if not local_file.exists():
        raise FileNotFoundError(local_file)

    bucket_name = os.environ["GCP_BUCKET_NAME"]

    client = storage.Client()  # uses GOOGLE_APPLICATION_CREDENTIALS from .env
    bucket = client.bucket(bucket_name)

    blob = bucket.blob(local_file.name)
    with open(local_file, "rb") as f:
        blob.upload_from_file(f)

    print(f"✅ Uploaded to GCS: gs://{bucket_name}/{local_file.name}")

if __name__ == "__main__":
    # Use the file you just downloaded from Snowflake
    file_path = Path("./workspace_download/sample.pdf")
    upload_file_to_gcs(file_path)
