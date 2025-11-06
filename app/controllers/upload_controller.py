import csv
from pathlib import Path

from fastapi import HTTPException, status

from app.models import Upload
from app.utils.serializers import serialize_upload


def list_uploads(db):
    return [
        serialize_upload(row)
        for row in db.query(Upload).order_by(Upload.uploaded_at.desc()).all()
    ]


def get_upload_content(db, upload_id):
    record = db.query(Upload).filter(Upload.id == upload_id).first()
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Upload not found.",
        )

    file_path = Path(record.file_path)
    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found on disk.",
        )

    try:
        with file_path.open("r", encoding="utf-8") as file_obj:
            sample = file_obj.read(2048)
            file_obj.seek(0)

            try:
                if sample:
                    has_header = csv.Sniffer().has_header(sample)
                else:
                    has_header = False
            except csv.Error:
                has_header = False

            if has_header:
                rows = list(csv.DictReader(file_obj))
            else:
                rows = [row for row in csv.reader(file_obj)]
    except UnicodeDecodeError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Could not decode file as UTF-8: {exc}",
        ) from exc

    return {
        "upload": serialize_upload(record),
        "rows": rows,
    }
