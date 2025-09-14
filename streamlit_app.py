import streamlit as st
from s3_tools import (
    upload_document_to_s3,
    read_s3_file,
    download_document_from_s3,
    AWS_PROFILE,
    S3_BUCKET,
)
import boto3
from io import BytesIO


def get_s3_client():
    return boto3.Session(profile_name=AWS_PROFILE).client("s3")


st.title("S3 PDF/TXT Manager (SSO Auth)")

tab_upload, tab_preview, tab_download = st.tabs(
    ["Upload (PDF/TXT)", "Preview S3 File", "Download S3 File"]
)

with tab_upload:
    st.header("Upload PDF/TXT file")
    up_file = st.file_uploader("Choose PDF or TXT file", type=["pdf", "txt"])
    if up_file is not None:
        s3_key = st.text_input("S3 Destination Key", value=f"uploads/{up_file.name}")
        ext = up_file.name.lower().split(".")[-1]
        st.text(f"Preview (first 500B): {up_file.read(500)}")
        up_file.seek(0)
        if st.button("Upload"):
            result = upload_document_to_s3(up_file.read(), up_file.name, s3_key)
            st.success(result)

with tab_preview:
    st.header("Read/Preview S3 PDF or TXT (no download)")
    s3 = get_s3_client()
    objects = s3.list_objects_v2(Bucket=S3_BUCKET).get("Contents", [])
    file_keys = [
        obj["Key"] for obj in objects if obj["Key"].lower().endswith((".txt", ".pdf"))
    ]
    if file_keys:
        selected_key = st.selectbox("Select S3 file for preview", file_keys)
        if st.button("Preview S3 File"):
            text = read_s3_file(selected_key)
            st.text_area("File content preview", text[:5000])
    else:
        st.info("No PDF/TXT files found in S3 bucket.")

with tab_download:
    st.header("Download PDF/TXT from S3")
    file_keys = [
        obj["Key"] for obj in objects if obj["Key"].lower().endswith((".pdf", ".txt"))
    ]
    if file_keys:
        selected_key = st.selectbox(
            "Select S3 file to download", file_keys, key="download"
        )
        if st.button("Download S3 File"):
            file_bytes = download_document_from_s3(selected_key)
            st.download_button(
                label=f"Download {selected_key}",
                data=file_bytes,
                file_name=selected_key.split("/")[-1],
            )
    else:
        st.info("No PDF/TXT files found in S3 bucket.")
