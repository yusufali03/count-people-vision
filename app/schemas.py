from pydantic import BaseModel


class VideoProcessResponse(BaseModel):
    final_output: str
    max_simultaneous_people: int
    raw_unique_track_ids: int
    annotated_video_path: str | None
    annotated_video_url: str | None