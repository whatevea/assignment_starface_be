# Stargate API Frontend Context

This document summarizes the API surface and database models so a frontend can be implemented end to end.

## Base URL
- Local development typically runs at `http://localhost:8000`.

## Authentication Overview
- `POST /auth/login` issues JWT bearer tokens. Send JSON body with `email` and `password`.
- Response now includes:
  ```json
  {
    "access_token": "<jwt>",
    "token_type": "bearer",
    "user": {
      "id": 1,
      "email": "admin@example.com",
      "full_name": "Admin",
      "role": "admin",
      "is_active": true,
      "created_at": "2025-01-01T00:00:00+00:00",
      "updated_at": "2025-01-01T00:00:00+00:00"
    }
  }
  ```
- Include the token in subsequent requests via `Authorization: Bearer <token>`.
- Tokens embed the user role in the `role` claim; backend uses it for authorization.

## User Roles
- `admin`: Full admin access to user management and CSV uploads.
- `client`: Default role for newly registered accounts; limited to reading uploads.

## Database Models

### `users`
| Column        | Type       | Notes                                         |
|---------------|------------|-----------------------------------------------|
| `id`          | Integer PK | Auto-increment primary key.                   |
| `email`       | String     | Unique, indexed; also used as login subject.  |
| `full_name`   | String     | Display name.                                 |
| `hashed_password` | String | SHA-256 hash with per-user salt.              |
| `role`        | Enum       | `admin` or `client`; defaults to `client`.    |
| `is_active`   | Boolean    | Defaults to `true`.                           |
| `created_at`  | DateTime   | Server default `now()`.                       |
| `updated_at`  | DateTime   | Auto-updated on modification.                 |

### `uploads`
| Column       | Type       | Notes                                         |
|--------------|------------|-----------------------------------------------|
| `id`         | Integer PK | Auto-increment primary key.                   |
| `filename`   | String     | Original filename.                            |
| `file_path`  | String     | Absolute/relative path stored on disk.        |
| `uploaded_at`| DateTime   | Server default `now()`.                       |

Uploads are stored under the `uploads/` directory on disk. Filenames are deduplicated by appending counters when necessary.

## Routes

### Health
- `GET /`  
  Returns `{"status": "ok"}`. No auth required.

### Auth
- `POST /auth/signup`  
  Body: `{"email": "...", "full_name": "...", "password": "..."}`  
  Response: serialized user object (no token). Role defaults to `client`.
- `POST /auth/login`  
  Body: `{"email": "...", "password": "..."}`  
  Response: access token bundle shown above. Required for every protected route.

### Uploads (Authenticated)
- `GET /uploads`  
  Returns list of stored uploads, each serialized as `{id, filename, file_path, uploaded_at}`.
- `GET /uploads/{upload_id}/content`  
  Returns:
  ```json
  {
    "upload": { ...upload metadata... },
    "rows": [
      {"header1": "value", "header2": "value"},
      ...
    ]
  }
  ```
  The `rows` payload is a list of `dict` objects when the CSV has a header row; otherwise, it is a list of value arrays.

### Admin (Requires `role == "admin"`)
- `POST /admin/upload`  
  Multipart form upload (`file` field) accepting CSV files only. The server saves the file and returns the upload metadata.
- `GET /admin/users`  
  Lists every user except the caller. Useful for admin dashboards.
- `DELETE /admin/users/{user_id}`  
  Deletes a target user (cannot delete oneself). Response: `{"deleted": <user_id>}`.

## Initial Admin Account
- Alembic migration `a1b2c3d4e5f6_seed_superuser.py` seeds an admin user based on environment variables:
  - `SUPERUSER_EMAIL` (default `admin@example.com`)
  - `SUPERUSER_PASSWORD` (default `admin123`)
  - `SUPERUSER_NAME` (default `Admin`)
- Update these before running migrations in production so the seeded admin credentials are secure.

## Error Handling
- Validation issues return `400` with a descriptive `detail` message.
- Authentication failures produce `401` with `{"detail": "..."}` and a `WWW-Authenticate` header.
- Authorization failures return `403` with `{"detail": "Admin access required."}`.
- Missing resources yield `404` with context-specific details.

## Frontend Integration Notes
- Persist the JWT token client-side and attach it to every protected request.
- Use the `user.role` from the login response to branch admin vs. client flows.
- For CSV previews, honor both object and array forms of the `rows` payload.
- Consider polling or manual refresh of `GET /uploads` to reflect newly uploaded files.

