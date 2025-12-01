# VMES II - YOLOv8 License Plate Detection Setup Guide

## 🎉 Your VMES System is Now Complete!

This guide will help you run the **YOLOv8 license plate detection** integrated with your VMES backend.

---

## ✅ What's Already Done

- ✅ Django backend with all views working
- ✅ Database models and migrations
- ✅ Vehicle entry/exit API endpoints
- ✅ YOLOv8 model (`best.pt`) in VMES2 folder
- ✅ Detection scripts created (`yolo_detection/detector.py`)
- ✅ Easy run script (`run_detection.py`)

---

## 📋 Requirements

### 1. Python Packages

Install all required packages:

```cmd
cd C:\Users\Acer\OneDrive\Documents\vmes\VMES2
pip install ultralytics opencv-python easyocr torch torchvision
```

Or install everything from requirements.txt:

```cmd
pip install -r requirements.txt
```

### 2. Check Model File

Make sure `best.pt` is in the VMES2 folder:

```
C:\Users\Acer\OneDrive\Documents\vmes\VMES2\best.pt
```

---

## 🚀 How to Run

### Step 1: Start Django Server

**Terminal 1:**
```cmd
cd C:\Users\Acer\OneDrive\Documents\vmes\VMES2
python manage.py runserver
```

**Keep this terminal running!**

### Step 2: Start YOLOv8 Detection

**Terminal 2:**
```cmd
cd C:\Users\Acer\OneDrive\Documents\vmes\VMES2
python run_detection.py
```

---

## 🎯 Detection Modes

### Mode 1: Webcam (Real-time)

```
1. Choose option 1
2. Camera will open
3. Show license plate to camera
4. System detects and logs to VMES automatically
5. Press 'q' to quit
6. Press 's' to save screenshot
```

**Perfect for demo!**

### Mode 2: Video File

```
1. Choose option 2
2. Enter video file path (e.g., test_video.mp4)
3. System processes video frame by frame
4. Detections logged to VMES
5. Press 'q' to quit
```

### Mode 3: Image File

```
1. Choose option 3
2. Enter image path (e.g., car_plate.jpg)
3. System detects plates in image
4. Shows result window
5. Saves annotated image
```

---

## 🎬 Complete Demo Flow

### For Capstone Defense:

1. **Show Backend**
   - Open browser: http://127.0.0.1:8000
   - Login: admin / admin123
   - Show dashboard with current statistics

2. **Start Detection**
   - Run `python run_detection.py`
   - Choose webcam mode
   - Show vehicle/license plate to camera

3. **Show Auto-Detection**
   - YOLOv8 detects license plate
   - Extracts plate number
   - Automatically sends to VMES API
   - Vehicle logged to database

4. **Show Dashboard Update**
   - Refresh dashboard
   - Numbers updated (vehicles inside, today's entries)
   - Check Logs page - new entry appears
   - Show detection notes: "Auto-detected by YOLOv8"

---

## 📊 How It Works

```
Camera/Video/Image
    ↓
YOLOv8 Model (best.pt)
    ↓
Detects License Plate
    ↓
EasyOCR (reads text)
    ↓
Sends to API: POST /api/vehicle/entry/
    ↓
Django Backend logs to database
    ↓
Dashboard shows updated statistics
```

---

## 🔧 Testing Without Camera

### Test with Sample Image:

1. Download a car image with license plate
2. Save it as `test_car.jpg` in VMES2 folder
3. Run detection:
   ```cmd
   python run_detection.py
   ```
4. Choose option 3
5. Enter: test_car.jpg
6. Check VMES dashboard for new entry

---

## 🎨 Features

### Detection Script Features:

✅ **Real-time webcam detection**
✅ **Video file processing**
✅ **Image file processing**
✅ **Automatic plate number extraction (OCR)**
✅ **Auto-logging to VMES database**
✅ **Cooldown system** (prevents duplicate detections)
✅ **Visual bounding boxes** (green rectangles)
✅ **Confidence score display**
✅ **Screenshot capture** (press 's')

### VMES Backend Features:

✅ **Automatic vehicle entry logging**
✅ **Dashboard real-time statistics**
✅ **Vehicle management with search**
✅ **Entry/exit logs with timestamps**
✅ **User management**
✅ **Activity tracking**

---

## 🆘 Troubleshooting

### Issue 1: "Model file not found"

**Solution:**
```cmd
dir best.pt
```
If not found, copy `best.pt` to VMES2 folder.

### Issue 2: "Cannot connect to VMES"

**Solution:**
Make sure Django server is running:
```cmd
python manage.py runserver
```

### Issue 3: "Camera not found"

**Solution:**
Try different camera index:
```python
detector.run_webcam(camera_index=1)  # or 2
```

### Issue 4: "Module 'ultralytics' not found"

**Solution:**
```cmd
pip install ultralytics opencv-python easyocr
```

### Issue 5: OCR not working

**Solution:**
The system will generate plate numbers automatically if OCR fails.
Format: `VEH-XXXX`

### Issue 6: Torch/CUDA errors

**Solution:**
For CPU only (no GPU):
```cmd
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
```

---

## 🎓 For Capstone Defense

### Demonstration Script:

**1. Introduction (2 min)**
- "VMES II - Vehicle Monitoring E-System"
- "License plate detection using YOLOv8"
- "Automatic entry logging"

**2. Backend Demo (3 min)**
- Show dashboard
- Show vehicle management
- Show logs
- Explain database structure

**3. Detection Demo (5 min)**
- Start YOLOv8 detection
- Show live camera feed
- Detect license plate
- Show bounding box and confidence
- Explain OCR extraction

**4. Integration Demo (3 min)**
- Show detection logs to VMES
- Refresh dashboard - numbers update
- Check logs page - entry appears
- Show detection notes

**5. Features Summary (2 min)**
- Real-time detection
- Automatic logging
- Dashboard statistics
- Search and filters
- Activity tracking

---

## 📝 Key Talking Points

✅ "YOLOv8 trained on 3.4k images from Roboflow"
✅ "Real-time license plate detection"
✅ "Automatic text extraction with EasyOCR"
✅ "RESTful API integration"
✅ "Django backend with SQLite database"
✅ "Cooldown system prevents duplicate entries"
✅ "Confidence threshold filtering"
✅ "User authentication and authorization"
✅ "Activity audit trail"
✅ "Responsive web interface"

---

## 📂 Project Structure

```
VMES2/
├── best.pt                      # YOLOv8 model
├── run_detection.py             # Main detection script
├── manage.py                    # Django management
├── db.sqlite3                   # Database
│
├── yolo_detection/              # Detection module
│   └── detector.py              # Detection logic
│
├── vmes2/                       # Django config
│   ├── settings.py
│   ├── urls.py
│   └── asgi.py
│
├── website/                     # Main app
│   ├── models.py                # Database models
│   ├── views.py                 # API endpoints
│   ├── urls.py                  # URL routing
│   └── templates/               # HTML templates
│
└── static/                      # CSS/JS files
```

---

## 🔄 Workflow Diagram

```
┌─────────────────┐
│  Camera/Video   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  YOLOv8 Model   │ (best.pt)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Plate Detection │ (bounding box)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   EasyOCR       │ (extract text)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  VMES API       │ POST /api/vehicle/entry/
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Database      │ (log entry)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Dashboard     │ (update stats)
└─────────────────┘
```

---

## 📊 Dataset Information

**Source:** Roboflow Universe
**Dataset:** https://universe.roboflow.com/thesis2-reurw/plate_number-coiz6
**Type:** Object Detection
**Images:** 3,400+ images
**Class:** license_plate
**License:** CC BY 4.0

---

## ⚡ Quick Commands Reference

### Start System:
```cmd
# Terminal 1
python manage.py runserver

# Terminal 2
python run_detection.py
```

### Test Detection:
```cmd
# Webcam
python run_detection.py  → Choose 1

# Video
python run_detection.py  → Choose 2 → Enter path

# Image
python run_detection.py  → Choose 3 → Enter path
```

### Check Logs:
```cmd
# Browser
http://127.0.0.1:8000/logs/
```

### Add Sample Data:
```cmd
python add_sample_data.py
```

---

## 🎯 Success Checklist

- [ ] Django server running
- [ ] YOLOv8 model (best.pt) exists
- [ ] Packages installed (ultralytics, opencv-python, easyocr)
- [ ] Detection script runs without errors
- [ ] Camera opens successfully
- [ ] License plates detected with bounding boxes
- [ ] Plate numbers extracted (or auto-generated)
- [ ] Detections logged to VMES database
- [ ] Dashboard shows updated statistics
- [ ] Logs page shows detection entries

---

## 🚀 System is Ready!

Your VMES II capstone project is **fully functional** with:

✅ YOLOv8 license plate detection
✅ Automatic vehicle entry logging
✅ Real-time dashboard updates
✅ Complete backend API
✅ User management system
✅ Activity tracking
✅ Search and filters

**Good luck with your capstone defense! 🎉**

---

## 📞 Need Help?

Check these files:
- `run_detection.py` - Main detection script
- `yolo_detection/detector.py` - Detection logic
- `website/views.py` - API endpoints
- `website/models.py` - Database structure

Everything is ready to demo! 🚀