import cv2
import subprocess
from pathlib import Path
from ultralytics import YOLO
from uuid import uuid4


PERSON_CLASS_ID = 0
MIN_BOX_AREA = 5000
MIN_BOX_WIDTH = 60
MIN_BOX_HEIGHT = 120
MIN_ASPECT_RATIO = 0.25
MAX_ASPECT_RATIO = 1.2
MIN_TRACK_FRAMES = 5


def open_video(video_path: str):
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError(f"Could not open video: {video_path}")
    return cap


def get_video_properties(cap):
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    if fps <= 0:
        fps = 25.0

    return fps, width, height


def generate_output_paths(output_dir: str = "outputs"):
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    base_name = uuid4().hex
    temp_output = Path(output_dir) / f"{base_name}_temp.mp4"
    final_output = Path(output_dir) / f"{base_name}_annotated.mp4"

    return str(temp_output), str(final_output)


def create_video_writer(output_path: str, fps: float, width: int, height: int):
    fourcc = cv2.VideoWriter_fourcc(*"avc1")
    writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

    if not writer.isOpened():
        raise RuntimeError(f"Failed to initialize VideoWriter for: {output_path}")

    return writer


def convert_video_to_h264(input_path: str, output_path: str) -> bool:
    command = [
        "ffmpeg",
        "-y",
        "-i", input_path,
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "23",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        "-an",
        output_path,
    ]

    try:
        result = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=True,
        )
        print(result.stderr)
        return Path(output_path).exists() and Path(output_path).stat().st_size > 0
    except FileNotFoundError:
        print("ffmpeg not found in PATH.")
        return False
    except subprocess.CalledProcessError as e:
        print("ffmpeg conversion failed:")
        print(e.stderr)
        return False

def run_tracking(model: YOLO, frame, conf: float):
    results = model.track(
        source=frame,
        persist=True,
        tracker="bytetrack.yaml",
        conf=conf,
        verbose=False,
    )
    return results[0]


def extract_person_tracks(result):
    people = []

    if result.boxes is None or len(result.boxes) == 0:
        return people

    boxes = result.boxes
    xyxy_list = boxes.xyxy.cpu().numpy()
    cls_list = boxes.cls.cpu().numpy().astype(int)

    if boxes.id is not None:
        id_list = boxes.id.cpu().numpy().astype(int)
    else:
        id_list = [-1] * len(cls_list)

    for box, cls_id, track_id in zip(xyxy_list, cls_list, id_list):
        if cls_id != PERSON_CLASS_ID:
            continue

        x1, y1, x2, y2 = map(int, box)
        w = x2 - x1
        h = y2 - y1
        area = w * h
        aspect_ratio = w / float(h + 1e-6)

        if area < MIN_BOX_AREA:
            continue
        if w < MIN_BOX_WIDTH or h < MIN_BOX_HEIGHT:
            continue
        if not (MIN_ASPECT_RATIO <= aspect_ratio <= MAX_ASPECT_RATIO):
            continue

        people.append({
            "bbox": (x1, y1, x2, y2),
            "track_id": int(track_id),
        })

    return people


def update_confirmed_tracks(people, track_frame_counts: dict, confirmed_ids: set):
    for person in people:
        track_id = person["track_id"]
        if track_id == -1:
            continue

        track_frame_counts[track_id] = track_frame_counts.get(track_id, 0) + 1

        if track_frame_counts[track_id] >= MIN_TRACK_FRAMES:
            confirmed_ids.add(track_id)

    confirmed_ids_in_frame = {
        person["track_id"]
        for person in people
        if person["track_id"] in confirmed_ids
    }

    current_frame_confirmed_count = len(confirmed_ids_in_frame)
    frame_has_person = current_frame_confirmed_count > 0

    return current_frame_confirmed_count, frame_has_person


def draw_people_boxes(frame, people):
    annotated_frame = frame.copy()

    for person in people:
        x1, y1, x2, y2 = person["bbox"]
        track_id = person["track_id"]
        label = f"person ID:{track_id}" if track_id != -1 else "person"

        cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(
            annotated_frame,
            label,
            (x1, max(30, y1 - 10)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2,
        )

    return annotated_frame


def draw_summary(frame, frame_index, current_frame_count, max_simultaneous_people):
    cv2.putText(frame, f"Frame: {frame_index}", (20, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    cv2.putText(frame, f"Current people: {current_frame_count}", (20, 65),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    cv2.putText(frame, f"Max simultaneous: {max_simultaneous_people}", (20, 100),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    return frame


def build_final_result(max_simultaneous_people: int, raw_unique_track_ids: int, output_path: str | None):
    final_output = "odam yo'q" if max_simultaneous_people == 0 else f"odam {max_simultaneous_people} ta"

    return {
        "final_output": final_output,
        "max_simultaneous_people": max_simultaneous_people,
        "raw_unique_track_ids": raw_unique_track_ids,
        "annotated_video_path": output_path,
        "annotated_video_url": None,
    }


def process_video(
    video_path: str,
    model_path: str = "yolov8n.pt",
    conf: float = 0.55,
    save_output: bool = True,
):
    model = YOLO(model_path)
    cap = open_video(video_path)
    fps, width, height = get_video_properties(cap)

    temp_output_path = None
    final_output_path = None
    writer = None

    if save_output:
        temp_output_path, final_output_path = generate_output_paths()
        writer = create_video_writer(temp_output_path, fps, width, height)

    track_frame_counts = {}
    confirmed_ids = set()
    max_simultaneous_people = 0
    frame_index = 0

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            result = run_tracking(model, frame, conf)
            people = extract_person_tracks(result)

            current_frame_count, frame_has_person = update_confirmed_tracks(
                people, track_frame_counts, confirmed_ids
            )

            if frame_has_person:
                max_simultaneous_people = max(max_simultaneous_people, current_frame_count)

            annotated_frame = draw_people_boxes(frame, people)
            annotated_frame = draw_summary(
                annotated_frame,
                frame_index=frame_index,
                current_frame_count=current_frame_count,
                max_simultaneous_people=max_simultaneous_people,
            )

            if writer is not None:
                writer.write(annotated_frame)

            frame_index += 1

    finally:
        cap.release()
        if writer is not None:
            writer.release()

    browser_ready_video = None

    if save_output and temp_output_path and Path(temp_output_path).exists():
        converted = convert_video_to_h264(temp_output_path, final_output_path)
        if converted and Path(final_output_path).exists():
            browser_ready_video = final_output_path
        else:
            browser_ready_video = temp_output_path

    return build_final_result(
        max_simultaneous_people=max_simultaneous_people,
        raw_unique_track_ids=len(confirmed_ids),
        output_path=browser_ready_video,
    )