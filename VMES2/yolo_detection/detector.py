import os
import sys
import time
from datetime import datetime

import cv2
import numpy as np
import requests
from ultralytics import YOLO

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class PiCameraWrapper:
    """Wrapper to make picamera2 compatible with cv2.VideoCapture interface"""
    def __init__(self, picam):
        self.picam = picam
        self.is_open = True
    
    def isOpened(self):
        return self.is_open
    
    def read(self):
        try:
            frame = self.picam.capture_array()
            return True, frame
        except:
            return False, None
    
    def release(self):
        self.picam.stop()
        self.is_open = False
    
    def set(self, prop, value):
        pass


class VehicleDetector:
    def __init__(self, model_path="best.pt", confidence_threshold=0.3, flip_camera=False, camera_width=1920, camera_height=1080):
        self.model_path = model_path
        self.confidence_threshold = confidence_threshold
        self.flip_camera = flip_camera
        self.camera_width = camera_width
        self.camera_height = camera_height
        self.model = None
        self.detection_history = {}
        self.cooldown_seconds = 10
        self.ocr_reader = None

        try:
            self.model = YOLO(model_path)
            print(f"✅ Model loaded successfully from {model_path}")
        except Exception as e:
            print(f"❌ Error loading model: {e}")
            sys.exit(1)
        
        try:
            import easyocr
            print("🔧 Initializing EasyOCR (this may take a moment)...")
            self.ocr_reader = easyocr.Reader(["en"], gpu=False)
            print("✅ EasyOCR initialized successfully")
        except Exception as e:
            print(f"⚠️  EasyOCR initialization failed: {e}")
            print("   Will use fallback plate numbering")
            self.ocr_reader = None

    def detect_plate(self, frame):
        results = self.model(frame, conf=self.confidence_threshold)
        detections = []

        for result in results:
            boxes = result.boxes
            for box in boxes:
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                confidence = float(box.conf[0])
                class_id = int(box.cls[0])

                detection = {
                    "bbox": [int(x1), int(y1), int(x2), int(y2)],
                    "confidence": confidence,
                    "class_name": "license_plate",
                    "timestamp": datetime.now().isoformat(),
                }

                plate_crop = frame[int(y1) : int(y2), int(x1) : int(x2)]
                plate_number = self.extract_plate_number(plate_crop)
                detection["plate_number"] = plate_number

                detections.append(detection)

        return detections

    def extract_plate_number(self, plate_image):
        if self.ocr_reader is not None:
            try:
                results = self.ocr_reader.readtext(plate_image)
                
                if results:
                    plate_text = "".join([res[1] for res in results])
                    plate_text = "".join(
                        c for c in plate_text if c.isalnum() or c in ["-", " "]
                    )
                    return plate_text.strip()
            except Exception as e:
                print(f"⚠️  OCR error: {e}")
        
        timestamp = int(time.time())
        return f"VEH-{timestamp % 10000}"

    def check_cooldown(self, plate_number):
        current_time = time.time()

        if plate_number in self.detection_history:
            last_detection = self.detection_history[plate_number]
            if current_time - last_detection < self.cooldown_seconds:
                return False

        self.detection_history[plate_number] = current_time
        return True

    def send_to_vmes(self, plate_number, vehicle_type="Car", confidence=0.0):
        try:
            response = requests.post(
                "http://127.0.0.1:8000/api/vehicle/entry/",
                json={
                    "plate_number": plate_number,
                    "gate": "Main Gate",
                    "notes": f"Auto-detected by YOLOv8 (confidence: {confidence:.2f})",
                },
                timeout=5,
            )

            if response.status_code == 200:
                result = response.json()
                if result.get("success"):
                    print(f"✅ Logged to VMES: {plate_number}")
                    return True
                else:
                    print(f"⚠️  VMES Response: {result.get('message', 'Unknown error')}")
                    return False
            else:
                print(f"❌ HTTP Error {response.status_code}")
                return False

        except requests.exceptions.ConnectionError:
            print(
                f"❌ Cannot connect to VMES. Make sure server is running at http://127.0.0.1:8000"
            )
            return False
        except Exception as e:
            print(f"❌ Error sending to VMES: {e}")
            return False

    def draw_detections(self, frame, detections):
        for detection in detections:
            bbox = detection["bbox"]
            plate_number = detection.get("plate_number", "Unknown")
            confidence = detection["confidence"]

            x1, y1, x2, y2 = bbox

            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

            label = f"{plate_number} ({confidence:.2f})"
            label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)

            cv2.rectangle(
                frame,
                (x1, y1 - label_size[1] - 10),
                (x1 + label_size[0], y1),
                (0, 255, 0),
                -1,
            )

            cv2.putText(
                frame, label, (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2
            )

        return frame

    def _init_opencv_camera(self, camera_index):
        """Initialize camera using OpenCV VideoCapture with multiple backend attempts"""
        backends = [
            ("V4L2", cv2.CAP_V4L2),
            ("ANY", cv2.CAP_ANY),
        ]
        
        cap = None
        for name, backend in backends:
            try:
                cap = cv2.VideoCapture(camera_index, backend)
                if cap.isOpened():
                    print(f"✅ Camera opened with {name} backend")
                    break
                else:
                    cap.release()
            except Exception as e:
                print(f"⚠️  {name} backend failed: {e}")
        
        if not cap or not cap.isOpened():
            print("❌ Cannot open camera with any backend!")
            print("\n🔧 Troubleshooting steps:")
            print("   1. Enable camera: sudo raspi-config > Interface Options > Camera")
            print("   2. Add user to video group: sudo usermod -a -G video $USER")
            print("   3. Reboot the system")
            print("   4. Check camera connection")
            return None
        
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.camera_width)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.camera_height)
        cap.set(cv2.CAP_PROP_AUTOFOCUS, 1)
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        
        actual_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        actual_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        print(f"📐 Camera resolution: {actual_width}x{actual_height}")
        
        return cap
    
    def _init_pi_camera(self):
        """Initialize Raspberry Pi Camera using picamera2"""
        try:
            from picamera2 import Picamera2
            
            print("🔧 Initializing Raspberry Pi Camera (picamera2)...")
            picam = Picamera2(0)
            config = picam.create_preview_configuration(
                main={"size": (self.camera_width, self.camera_height), "format": "RGB888"}
            )
            picam.configure(config)
            picam.start()
            print(f"✅ Pi Camera initialized at {self.camera_width}x{self.camera_height}")
            
            return PiCameraWrapper(picam)
            
        except ImportError:
            print("⚠️  picamera2 not available")
            print("   Install with: sudo apt install -y python3-picamera2")
            return None
        except Exception as e:
            print(f"❌ Pi Camera initialization failed: {e}")
            return None
    
    def run_webcam(self, camera_index=0, use_pi_camera=False):
        if use_pi_camera:
            cap = self._init_pi_camera()
            if cap is None:
                print("⚠️  Falling back to OpenCV camera...")
                cap = self._init_opencv_camera(camera_index)
        else:
            cap = self._init_opencv_camera(camera_index)
        
        if cap is None:
            return

        print("\n🎥 Starting webcam detection...")
        print("Press 'q' to quit, 's' to save screenshot")
        if self.flip_camera:
            print("🔄 Camera flip correction: ENABLED")

        frame_count = 0

        while True:
            ret, frame = cap.read()
            if not ret:
                print("❌ Failed to grab frame")
                break
            
            if self.flip_camera:
                frame = cv2.flip(frame, 1)

            frame_count += 1

            if frame_count % 2 == 0:
                detections = self.detect_plate(frame)

                for detection in detections:
                    plate_number = detection.get("plate_number", "Unknown")
                    confidence = detection["confidence"]

                    if self.check_cooldown(plate_number):
                        print(
                            f"\n🚗 Detected: {plate_number} (Confidence: {confidence:.2f})"
                        )
                        self.send_to_vmes(plate_number, "Car", confidence)

                frame = self.draw_detections(frame, detections)

            cv2.putText(
                frame,
                f"VMES - License Plate Detection",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2,
            )
            cv2.putText(
                frame,
                f"Press 'q' to quit",
                (10, 60),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                1,
            )

            cv2.imshow("VMES - YOLOv8 Detection", frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            elif key == ord("s"):
                filename = f"detection_{int(time.time())}.jpg"
                cv2.imwrite(filename, frame)
                print(f"📸 Screenshot saved: {filename}")

        cap.release()
        cv2.destroyAllWindows()
        print("\n✅ Detection stopped")

    def run_video(self, video_path):
        cap = cv2.VideoCapture(video_path)

        if not cap.isOpened():
            print(f"❌ Cannot open video file: {video_path}")
            return

        print(f"🎥 Processing video: {video_path}")
        frame_count = 0

        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            if self.flip_camera:
                frame = cv2.flip(frame, 1)

            frame_count += 1

            if frame_count % 10 == 0:
                detections = self.detect_plate(frame)

                for detection in detections:
                    plate_number = detection.get("plate_number", "Unknown")
                    confidence = detection["confidence"]

                    if self.check_cooldown(plate_number):
                        print(
                            f"🚗 Detected: {plate_number} (Confidence: {confidence:.2f})"
                        )
                        self.send_to_vmes(plate_number, "Car", confidence)

                frame = self.draw_detections(frame, detections)

            cv2.imshow("VMES - Video Processing", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

        cap.release()
        cv2.destroyAllWindows()
        print(f"\n✅ Video processing completed ({frame_count} frames)")

    def run_image(self, image_path):
        frame = cv2.imread(image_path)

        if frame is None:
            print(f"❌ Cannot load image: {image_path}")
            return
        
        if self.flip_camera:
            frame = cv2.flip(frame, 1)

        print(f"🖼️  Processing image: {image_path}")

        detections = self.detect_plate(frame)

        print(f"\n📊 Found {len(detections)} detection(s)")

        for i, detection in enumerate(detections, 1):
            plate_number = detection.get("plate_number", "Unknown")
            confidence = detection["confidence"]

            print(f"  {i}. Plate: {plate_number} | Confidence: {confidence:.2f}")
            self.send_to_vmes(plate_number, "Car", confidence)

        annotated_frame = self.draw_detections(frame, detections)

        cv2.imshow("VMES - Detection Result", annotated_frame)
        cv2.waitKey(0)
        cv2.destroyAllWindows()

        output_path = f"detected_{os.path.basename(image_path)}"
        cv2.imwrite(output_path, annotated_frame)
        print(f"\n✅ Result saved: {output_path}")


if __name__ == "__main__":
    print("=" * 60)
    print("VMES II - YOLOv8 License Plate Detection")
    print("=" * 60)

    detector = VehicleDetector(model_path="best.pt", confidence_threshold=0.5)

    print("\nSelect detection mode:")
    print("1. Webcam (real-time)")
    print("2. Video file")
    print("3. Image file")

    choice = input("\nEnter choice (1-3): ").strip()

    if choice == "1":
        camera_index = input("Enter camera index (0 for default): ").strip()
        camera_index = int(camera_index) if camera_index else 0
        detector.run_webcam(camera_index)

    elif choice == "2":
        video_path = input("Enter video file path: ").strip()
        detector.run_video(video_path)

    elif choice == "3":
        image_path = input("Enter image file path: ").strip()
        detector.run_image(image_path)

    else:
        print("❌ Invalid choice")
