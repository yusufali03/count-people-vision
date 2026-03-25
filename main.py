import traceback
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from app.schemas import VideoProcessResponse
from app.services.video_processor import process_video
from app.utils.file_utils import save_upload_file

app = FastAPI(title="People Counting API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/outputs", StaticFiles(directory="outputs"), name="outputs")


@app.post("/process-video", response_model=VideoProcessResponse)
def process_video_endpoint(request: Request, video: UploadFile = File(...)):
    if not video.filename:
        raise HTTPException(status_code=400, detail="No file uploaded")

    allowed_extensions = (".mp4", ".avi", ".mov", ".mkv")
    if not video.filename.lower().endswith(allowed_extensions):
        raise HTTPException(status_code=400, detail="Unsupported video format")

    try:
        saved_video_path = save_upload_file(video)

        result = process_video(
            video_path=saved_video_path,
            model_path="yolov8n.pt",
            conf=0.55,
            save_output=True,
        )

        if result["annotated_video_path"]:
            normalized_path = result["annotated_video_path"].replace("\\", "/")
            file_path = Path(normalized_path)

            if file_path.exists():
                filename = file_path.name
                base_url = str(request.base_url).rstrip("/")
                result["annotated_video_path"] = normalized_path
                result["annotated_video_url"] = f"{base_url}/outputs/{filename}"
            else:
                result["annotated_video_path"] = None
                result["annotated_video_url"] = None

        return result

    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))