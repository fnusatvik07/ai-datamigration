from google.cloud import storage
import os
from dotenv import load_dotenv
load_dotenv()

bucket_name = os.environ["GCP_BUCKET_NAME"]

client = storage.Client()  # uses GOOGLE_APPLICATION_CREDENTIALS automatically
bucket = client.bucket(bucket_name)

blob = bucket.blob("test.txt")
blob.upload_from_string("Hello from agent")

print("✅ Upload successful")
