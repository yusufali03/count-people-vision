from pathlib import Path
from uuid import uuid4


UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def save_upload_file(file, destination_dir: Path = UPLOAD_DIR) -> str:
    destination_dir.mkdir(parents=True, exist_ok=True)

    safe_name = f"{uuid4().hex}_{file.filename}"
    file_path = destination_dir / safe_name

    with open(file_path, "wb") as buffer:
        buffer.write(file.file.read())

    return str(file_path)