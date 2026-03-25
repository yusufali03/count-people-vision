# People Counting API

A FastAPI-based computer vision service that detects whether people are present in a video and returns the number of people visible in the scene.

This project was built as part of an AI Engineer task. It uses a YOLO-based person detector with tracking and returns the final result as:

- `odam yo'q` — if no people are detected
- `odam N ta` — where `N` is the maximum number of people visible simultaneously in the video

## Features

- Upload a video through API
- Detect people in the video
- Track detections across frames
- Generate annotated output video
- Return public URL for annotated video
- FastAPI Swagger documentation included

## Tech Stack

- Python
- FastAPI
- OpenCV
- Ultralytics YOLO
- ByteTrack

## Project Structure

```bash
AkfaBuildingTask/
│
├── app/
│   ├── main.py
│   ├── schemas.py
│   ├── services/
│   │   └── video_processor.py
│   └── utils/
│       └── file_utils.py
│
├── uploads/
├── outputs/
├── count_people.py
├── requirements.txt
├── .gitignore
└── README.md
```


## Installation

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd AkfaBuildingTask
```


### 2. Create a virtual environment
```bash
python -m venv .venv
```

### 3. Activate the virtual environment

```bash
Windows
.venv\Scripts\activate
Linux / macOS
source .venv/bin/activate

```

### 4. Install dependencies
```bash
pip install -r requirements.txt
```
Run the API

Start the FastAPI server:

```bash
uvicorn main:app --reload
```
Swagger Documentation


Once the server is running, open:

http://127.0.0.1:8000/docs
Test the API
Using cURL (Windows PowerShell)
curl.exe -X POST "http://127.0.0.1:8000/process-video" `
  -H "accept: application/json" `
  -H "Content-Type: multipart/form-data" `
  -F "video=@videos/show.mp4"
Using cURL (Linux / macOS)
curl -X POST "http://127.0.0.1:8000/process-video" \
  -H "accept: application/json" \
  -F "video=@videos/show.mp4"
Local CLI Usage (Optional)

You can also run the pipeline without API:

python count_people.py --video videos/show.mp4
Output

The API returns:

{
  "final_output": "odam 3 ta",
  "max_simultaneous_people": 3,
  "raw_unique_track_ids": 7,
  "annotated_video_path": "outputs/sample_annotated.mp4",
  "annotated_video_url": "http://127.0.0.1:8000/outputs/sample_annotated.mp4"
}