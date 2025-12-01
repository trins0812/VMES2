from pathlib import Path
import gi
gi.require_version('Gst', '1.0')
from gi.repository import Gst, GLib
import os
import numpy as np
import cv2
import hailo
from hailo_apps.hailo_app_python.core.common.buffer_utils import get_caps_from_pad, get_numpy_from_buffer
from hailo_apps.hailo_app_python.core.gstreamer.gstreamer_app import app_callback_class

from hailo_apps.hailo_app_python.apps.detection.detection_pipeline import GStreamerDetectionApp
from gpiozero import AngularServo

class user_app_callback_class(app_callback_class):
    def __init__(self):
        super().__init__()
        
        self.detection_counter = 0
        self.no_detection_counter = 0
        
        self.is_it_active = False
        
        self.servo = AngularServo(18, min_pulse_width=0.0006, max_pulse_width=0.0023)
        

def app_callback(pad, info, user_data):
    buffer = info.get_buffer()
    if buffer is None:
        return Gst.PadProbeReturn.OK
    
    user_data.increment()
    
    format, width, height = get_caps_from_pad(pad)
    frame = None
    if user_data.use_frame and format is not None and width is not None and height is not None:
        frame = get_numpy_from_buffer(buffer, format, width, height)
    
    roi = hailo.get_roi_from_buffer(buffer)
    detections = roi.get_objects_typed(hailo.HAILO_DETECTION)
    
    object_detected = False
    detection_string = ""
    
    for detection in detections:
        label = detection.get_label()
        confidence = detection.get_confidence()
        
        if confidence > 0.4:
            if label == "license_plate":
                object_detected = True
                detection_string += f"Detection: License Plate (confidence {confidence:.2f})\n"

    if object_detected:
        user_data.detection_counter += 1
        user_data.no_detection_counter = 0
        
        if user_data.detection_counter >= 4 and not user_data.is_it_active:
            user_data.servo.angle = 90
            user_data.is_it_active = True
            print("OBJECT DETECTED!")
    else:
        user_data.no_detection_counter += 1
        user_data.detection_counter = 0
        
        if user_data.no_detection_counter >= 5 and user_data.is_it_active:
            user_data.servo.angle = 0
            user_data.is_it_active = False
            print("Object Gone.")

    if detection_string:
        print(detection_string, end='')
    
    return Gst.PadProbeReturn.OK

if __name__ == "__main__":
    user_data = user_app_callback_class()
    app = GStreamerDetectionApp(app_callback, user_data)
    app.run()
