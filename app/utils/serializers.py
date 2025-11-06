def serialize_user(user):
    return {
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role.value if hasattr(user.role, "value") else user.role,
        "is_active": user.is_active,
        "created_at": user.created_at.isoformat() if user.created_at else None,
        "updated_at": user.updated_at.isoformat() if user.updated_at else None,
    }


def serialize_upload(record):
    return {
        "id": record.id,
        "filename": record.filename,
        "file_path": record.file_path,
        "uploaded_at": record.uploaded_at.isoformat() if record.uploaded_at else None,
    }
