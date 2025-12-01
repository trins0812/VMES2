import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from yolo_detection.detector import VehicleDetector


def main():
    print("=" * 60)
    print("VMES II - YOLOv8 License Plate Detection System")
    print("=" * 60)
    print("\n⚠️  Make sure Django server is running!")
    print("   Run in another terminal: python manage.py runserver")
    print("\n" + "=" * 60)

    model_path = "best.pt"

    if not os.path.exists(model_path):
        print(f"\n❌ Model file not found: {model_path}")
        print("   Please make sure 'best.pt' is in the VMES2 folder")
        sys.exit(1)

    print(f"\n✅ Model found: {model_path}")

    detector = VehicleDetector(
        model_path=model_path, 
        confidence_threshold=0.3,
        flip_camera=False
    )

    print("\n📋 Select detection mode:")
    print("   1. Webcam (Real-time detection)")
    print("   2. Video file")
    print("   3. Image file")
    print("   4. Exit")

    while True:
        choice = input("\nEnter your choice (1-4): ").strip()

        if choice == "1":
            print("\n🎥 Starting webcam detection...")
            print("   Press 'q' to quit")
            print("   Press 's' to save screenshot")
            
            use_pi = input("\nAre you using Raspberry Pi Camera? (y/n, default=n): ").strip().lower()
            use_pi_camera = use_pi == 'y'
            
            detector.run_webcam(camera_index=0, use_pi_camera=use_pi_camera)
            print("\nDetection stopped. Select another mode or press 4 to exit.")

        elif choice == "2":
            video_path = input("\nEnter video file path: ").strip()
            if os.path.exists(video_path):
                detector.run_video(video_path)
            else:
                print(f"❌ Video file not found: {video_path}")

        elif choice == "3":
            image_path = input("\nEnter image file path: ").strip()
            if os.path.exists(image_path):
                detector.run_image(image_path)
            else:
                print(f"❌ Image file not found: {image_path}")

        elif choice == "4":
            print("\n👋 Exiting VMES detection system. Goodbye!")
            break

        else:
            print("❌ Invalid choice. Please enter 1-4")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Detection interrupted by user. Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback

        traceback.print_exc()
