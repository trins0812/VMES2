#!/usr/bin/env python3
"""
Camera diagnostic tool for VMES II
Tests different camera backends and configurations on Raspberry Pi
"""

import cv2
import sys


def test_opencv_camera(index=0):
    """Test OpenCV camera access with different backends"""
    print("\n" + "="*60)
    print("Testing OpenCV Camera Access")
    print("="*60)
    
    backends = [
        ("CAP_V4L2", cv2.CAP_V4L2),
        ("CAP_ANY", cv2.CAP_ANY),
    ]
    
    working_backend = None
    
    for name, backend in backends:
        print(f"\n🔧 Testing backend: {name}")
        try:
            cap = cv2.VideoCapture(index, backend)
            
            if cap.isOpened():
                ret, frame = cap.read()
                if ret and frame is not None:
                    print(f"  ✅ SUCCESS - Frame size: {frame.shape}")
                    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                    print(f"     Resolution: {width}x{height}")
                    
                    # Test if we can set higher resolution
                    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
                    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)
                    new_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                    new_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                    print(f"     Max resolution: {new_width}x{new_height}")
                    
                    working_backend = name
                    cap.release()
                    break
                else:
                    print(f"  ❌ FAILED - Could not read frame")
                    cap.release()
            else:
                print(f"  ❌ FAILED - Could not open camera")
                cap.release()
        except Exception as e:
            print(f"  ❌ ERROR - {e}")
    
    return working_backend is not None


def test_pi_camera():
    """Test Raspberry Pi camera using picamera2"""
    print("\n" + "="*60)
    print("Testing Raspberry Pi Camera (picamera2)")
    print("="*60)
    
    try:
        from picamera2 import Picamera2
        
        print("\n🔧 Initializing picamera2...")
        picam = Picamera2()
        
        # Get camera properties
        camera_properties = picam.camera_properties
        print(f"  📷 Camera Model: {camera_properties.get('Model', 'Unknown')}")
        
        config = picam.create_preview_configuration(
            main={"size": (1920, 1080), "format": "RGB888"}
        )
        picam.configure(config)
        picam.start()
        
        # Capture a test frame
        frame = picam.capture_array()
        print(f"  ✅ SUCCESS - Frame size: {frame.shape}")
        print(f"     Resolution: 1920x1080")
        
        picam.stop()
        return True
        
    except ImportError:
        print("\n  ⚠️  picamera2 not installed")
        print("     Install with: sudo apt install -y python3-picamera2")
        return False
    except Exception as e:
        print(f"\n  ❌ FAILED - {e}")
        return False


def check_system_config():
    """Check system configuration for camera support"""
    print("\n" + "="*60)
    print("Checking System Configuration")
    print("="*60)
    
    import os
    import subprocess
    
    # Check if running on Raspberry Pi
    try:
        with open('/proc/device-tree/model', 'r') as f:
            model = f.read().strip()
            print(f"\n📟 Device: {model}")
    except:
        print("\n📟 Device: Not a Raspberry Pi (or cannot detect)")
    
    # Check video devices
    print("\n📹 Video Devices:")
    video_devices = []
    for i in range(5):
        device_path = f"/dev/video{i}"
        if os.path.exists(device_path):
            video_devices.append(device_path)
            print(f"  ✅ Found: {device_path}")
    
    if not video_devices:
        print("  ❌ No video devices found!")
        print("     Make sure camera is connected and enabled")
    
    # Check user groups
    print("\n👤 User Groups:")
    try:
        result = subprocess.run(['groups'], capture_output=True, text=True)
        groups = result.stdout.strip()
        print(f"  {groups}")
        
        if 'video' in groups:
            print("  ✅ User is in 'video' group")
        else:
            print("  ⚠️  User is NOT in 'video' group")
            print("     Add with: sudo usermod -a -G video $USER")
            print("     Then reboot")
    except:
        print("  ⚠️  Could not check user groups")
    
    return len(video_devices) > 0


def main():
    print("="*60)
    print("VMES II - Camera Diagnostic Tool")
    print("="*60)
    print("\nThis tool will test camera access on your Raspberry Pi")
    print("and help diagnose any configuration issues.\n")
    
    # Check system configuration
    system_ok = check_system_config()
    
    # Test OpenCV camera
    opencv_ok = test_opencv_camera(0)
    
    # Test Pi camera
    pi_camera_ok = test_pi_camera()
    
    # Summary
    print("\n" + "="*60)
    print("DIAGNOSTIC SUMMARY")
    print("="*60)
    print(f"\n📋 System Configuration: {'✅ OK' if system_ok else '❌ Issues Found'}")
    print(f"📋 OpenCV Camera:        {'✅ Working' if opencv_ok else '❌ Not Working'}")
    print(f"📋 Pi Camera (picamera2): {'✅ Working' if pi_camera_ok else '❌ Not Working'}")
    
    if not opencv_ok and not pi_camera_ok:
        print("\n" + "="*60)
        print("⚠️  NO WORKING CAMERA FOUND!")
        print("="*60)
        print("\n🔧 Troubleshooting Steps:")
        print("\n1. Enable Camera Interface:")
        print("   sudo raspi-config")
        print("   Navigate to: Interface Options > Camera > Enable")
        print("\n2. Add User to Video Group:")
        print("   sudo usermod -a -G video $USER")
        print("\n3. Install picamera2 (for Raspberry Pi Camera):")
        print("   sudo apt update")
        print("   sudo apt install -y python3-picamera2")
        print("\n4. Reboot the System:")
        print("   sudo reboot")
        print("\n5. Check Physical Connection:")
        print("   - Ensure camera cable is properly connected")
        print("   - Check for any damage to cable or connector")
        print("   - Try a different camera if available")
        print("\n6. Run this diagnostic again after completing steps 1-4")
        sys.exit(1)
    else:
        print("\n" + "="*60)
        print("✅ AT LEAST ONE CAMERA METHOD IS WORKING!")
        print("="*60)
        
        if opencv_ok and pi_camera_ok:
            print("\n🎉 Both OpenCV and picamera2 are working!")
            print("   You can use either method in VMES II")
        elif opencv_ok:
            print("\n✅ OpenCV camera is working")
            print("   Use this method in VMES II (answer 'n' when asked about Pi Camera)")
        elif pi_camera_ok:
            print("\n✅ Raspberry Pi Camera (picamera2) is working")
            print("   Use this method in VMES II (answer 'y' when asked about Pi Camera)")
        
        print("\n📝 Next Steps:")
        print("   1. Run: python run_detection.py")
        print("   2. Select option 1 (Webcam)")
        print("   3. Choose the appropriate camera method")
        print("\n✨ Your VMES II system is ready to use!")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Diagnostic interrupted by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
