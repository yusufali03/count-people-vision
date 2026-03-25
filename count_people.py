from numpy.ma.extras import unique
from ultralytics import YOLO
import cv2
import argparse

from pathlib import Path

def process_video(video_path: str, model_path:str = "yolov8n.pt", conf: float=0.35, save_output:bool =True ):

    model= YOLO(model_path)

    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        raise ValueError(f"Couldn't open video: {video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    output_path = None
    writer = None

    if save_output:
        video_file = Path(video_path)
        output_path = str(video_file.with_name(f"{video_file.name}_annotated.mp4"))
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

    unique_person_ids = set()
    max_simultaneous_people = 0
    found_any_person = False
    frame_index = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Track with persistence so the tracker remembers previous frames
        results = model.track(
            source=frame,
            persist=True,
            tracker="bytetrack.yaml",
            conf=conf,
            verbose=False,
        )

        result = results[0]
        annotated_frame = frame.copy()

        current_frame_ids = set()
        current_frame_count = 0

        if result.boxes is not None and len(result.boxes) > 0:
            boxes = result.boxes

            xyxy_list = boxes.xyxy.cpu().numpy()
            cls_list = boxes.cls.cpu().numpy().astype(int)

            if boxes.id is not None:
                id_list = boxes.id.cpu().numpy().astype(int)
            else:
                id_list = [-1] * len(cls_list)

            for box, cls_id, track_id in zip(xyxy_list, cls_list, id_list):
                # COCO class 0 = person
                if cls_id != 0:
                    continue

                x1, y1, x2, y2 = map(int, box)

                # Optional small-box filtering to reduce noise
                area = (x2 - x1) * (y2 - y1)
                if area < 1500:
                    continue

                found_any_person = True
                current_frame_count += 1

                if track_id != -1:
                    current_frame_ids.add(track_id)
                    unique_person_ids.add(track_id)

                # Draw bbox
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

        max_simultaneous_people = max(max_simultaneous_people, current_frame_count)

        # Overlay summary
        cv2.putText(
            annotated_frame,
            f"Frame: {frame_index}",
            (20, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2,
        )
        cv2.putText(
            annotated_frame,
            f"Current people: {current_frame_count}",
            (20, 65),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2,
        )
        cv2.putText(
            annotated_frame,
            f"Unique people: {len(unique_person_ids)}",
            (20, 100),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2,
        )
        cv2.putText(
            annotated_frame,
            f"Max simultaneous: {max_simultaneous_people}",
            (20, 135),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2,
        )

        if writer is not None:
            writer.write(annotated_frame)

        frame_index += 1

    cap.release()
    if writer is not None:
        writer.release()

    if not found_any_person:
        final_text = "odam yo'q"
    else:
        final_text = f"odam {len(unique_person_ids)} ta"

    return {
        "final_output": final_text,
        "unique_people": len(unique_person_ids),
        "max_simultaneous_people": max_simultaneous_people,
        "annotated_video": output_path,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--video", required=True, help="Path to input video")
    parser.add_argument("--model", default="yolov8n.pt", help="YOLO model path")
    parser.add_argument("--conf", type=float, default=0.35, help="Confidence threshold")
    parser.add_argument("--no-save", action="store_true", help="Do not save annotated video")
    args = parser.parse_args()

    result = process_video(
        video_path=args.video,
        model_path=args.model,
        conf = args.conf,
        save_output=not args.no_save,
    )

    print("\n=== RESULT ===")
    print("Final output:", result["final_output"])
    print("Unique people:", result["unique_people"])
    print("Max simultaneous people:", result["max_simultaneous_people"])
    print("Annotated video:", result["annotated_video"])


if __name__ == "__main__":
    main()