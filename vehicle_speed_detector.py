# import cv2
# import numpy as np
# import math
# from datetime import datetime
# import os

# class VehicleSpeedDetector:
#     """
#     Real-time Vehicle Detection and Speed Estimation System
#     Based on background subtraction and contour detection
#     """

#     def __init__(self, video_path, pixel_to_meter_ratio=0.1, roi_y1=200, roi_y2=400):
#         """
#         Initialize the vehicle speed detector

#         Args:
#             video_path: Path to input video file
#             pixel_to_meter_ratio: Conversion ratio from pixels to meters
#             roi_y1: Top y-coordinate of Region of Interest
#             roi_y2: Bottom y-coordinate of Region of Interest
#         """
#         self.video_path = video_path
#         self.pixel_to_meter_ratio = pixel_to_meter_ratio
#         self.roi_y1 = roi_y1
#         self.roi_y2 = roi_y2

#         # Initialize video capture
#         self.cap = cv2.VideoCapture(video_path)
#         self.fps = int(self.cap.get(cv2.CAP_PROP_FPS))
#         self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
#         self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

#         # Background subtractor - using MOG2 as mentioned in paper
#         self.bg_subtractor = cv2.createBackgroundSubtractorMOG2(
#             history=500, varThreshold=20, detectShadows=True
#         )

#         # Vehicle tracking data
#         self.vehicles = {}
#         self.vehicle_id = 0
#         self.detected_vehicles = []
#         self.speed_records = []

#         # Create output directory
#         os.makedirs('detected_vehicles', exist_ok=True)
#         os.makedirs('output', exist_ok=True)

#     def preprocess_frame(self, frame):
#         """
#         Pre-processing step: Apply Gaussian filter to remove noise
#         Formula from paper: G(x) = (1/√(2πσ²)) * e^(-x²/2σ²)
#         """
#         # Apply Gaussian blur to reduce noise
#         gaussian_filtered = cv2.GaussianBlur(frame, (5, 5), 0)
#         return gaussian_filtered

#     def background_subtraction(self, frame):
#         """
#         Background subtraction to extract foreground objects
#         """
#         # Apply background subtraction
#         fg_mask = self.bg_subtractor.apply(frame)

#         # Remove shadows (value 127 in MOG2)
#         _, fg_mask = cv2.threshold(fg_mask, 200, 255, cv2.THRESH_BINARY)

#         return fg_mask

#     def morphological_operations(self, mask):
#         """
#         Morphological operations: Erosion followed by Dilation
#         """
#         # Define structuring element
#         kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))

#         # Erosion to remove noise
#         eroded = cv2.erode(mask, kernel, iterations=1)

#         # Dilation to increase object area
#         dilated = cv2.dilate(eroded, kernel, iterations=2)

#         # Additional morphological closing to fill gaps
#         closed = cv2.morphologyEx(dilated, cv2.MORPH_CLOSE, kernel, iterations=2)

#         return closed

#     def detect_vehicles(self, frame, mask):
#         """
#         Object tracking: Find contours and draw bounding boxes
#         """
#         # Find contours
#         contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

#         detected_objects = []

#         for contour in contours:
#             area = cv2.contourArea(contour)

#             # Filter small contours (noise) and very large ones
#             if area < 500 or area > 50000:
#                 continue

#             # Get bounding box
#             x, y, w, h = cv2.boundingRect(contour)

#             # Filter by aspect ratio
#             aspect_ratio = w / h if h != 0 else 0
#             if aspect_ratio < 0.2 or aspect_ratio > 5:
#                 continue

#             # Calculate centroid
#             cx = x + w // 2
#             cy = y + h // 2

#             detected_objects.append({
#                 'bbox': (x, y, w, h),
#                 'centroid': (cx, cy),
#                 'area': area
#             })

#         return detected_objects

#     def calculate_euclidean_distance(self, point1, point2):
#         """
#         Calculate Euclidean distance between two points
#         Formula from paper: Distance = √((x2-x1)² + (y2-y1)²)
#         """
#         x1, y1 = point1
#         x2, y2 = point2
#         distance = math.sqrt((x2 - x1)**2 + (y2 - y1)**2)
#         return distance

#     def estimate_speed(self, vehicle_data):
#         """
#         Speed estimation based on distance traveled and time taken
#         Speed = Distance / Time
#         """
#         if len(vehicle_data['positions']) < 2:
#             return None

#         # Get first and last position in ROI
#         first_pos = vehicle_data['positions'][0]
#         last_pos = vehicle_data['positions'][-1]
#         first_time = vehicle_data['timestamps'][0]
#         last_time = vehicle_data['timestamps'][-1]

#         # Calculate pixel distance
#         pixel_distance = self.calculate_euclidean_distance(first_pos, last_pos)

#         # Convert to meters
#         distance_meters = pixel_distance * self.pixel_to_meter_ratio

#         # Calculate time in seconds
#         time_seconds = (last_time - first_time).total_seconds()

#         if time_seconds == 0:
#             return None

#         # Calculate speed in m/s then convert to km/h
#         speed_ms = distance_meters / time_seconds
#         speed_kmh = speed_ms * 3.6

#         return speed_kmh

#     def track_vehicles(self, detected_objects, frame, frame_count):
#         """
#         Track vehicles across frames and manage vehicle IDs
#         """
#         current_time = datetime.now()

#         # Update existing vehicles or create new ones
#         matched_vehicles = []

#         for obj in detected_objects:
#             cx, cy = obj['centroid']
#             matched = False

#             # Try to match with existing vehicles
#             for vid, vdata in self.vehicles.items():
#                 if vid in matched_vehicles:
#                     continue

#                 last_pos = vdata['positions'][-1]
#                 distance = self.calculate_euclidean_distance((cx, cy), last_pos)

#                 # If close enough, consider it the same vehicle
#                 if distance < 100:  # Threshold for matching
#                     vdata['positions'].append((cx, cy))
#                     vdata['timestamps'].append(current_time)
#                     vdata['bbox'] = obj['bbox']
#                     vdata['last_seen'] = frame_count
#                     matched_vehicles.append(vid)
#                     matched = True
#                     break

#             # Create new vehicle if not matched
#             if not matched:
#                 self.vehicle_id += 1
#                 self.vehicles[self.vehicle_id] = {
#                     'positions': [(cx, cy)],
#                     'timestamps': [current_time],
#                     'bbox': obj['bbox'],
#                     'first_seen': frame_count,
#                     'last_seen': frame_count,
#                     'in_roi': False,
#                     'speed_calculated': False,
#                     'entered_roi_frame': None
#                 }

#         # Remove old vehicles (not seen for 30 frames)
#         to_remove = []
#         for vid, vdata in self.vehicles.items():
#             if frame_count - vdata['last_seen'] > 30:
#                 to_remove.append(vid)

#         for vid in to_remove:
#             del self.vehicles[vid]

#     def process_roi_and_speed(self, frame):
#         """
#         Process vehicles in ROI and calculate speeds
#         """
#         for vid, vdata in self.vehicles.items():
#             _, cy = vdata['positions'][-1]

#             # Check if vehicle is in ROI
#             in_roi = self.roi_y1 <= cy <= self.roi_y2

#             # Vehicle entering ROI
#             if in_roi and not vdata['in_roi']:
#                 vdata['in_roi'] = True
#                 vdata['entered_roi_frame'] = len(vdata['positions']) - 1

#             # Vehicle exiting ROI
#             elif not in_roi and vdata['in_roi'] and not vdata['speed_calculated']:
#                 # Calculate speed
#                 speed = self.estimate_speed(vdata)

#                 if speed is not None and speed > 0:
#                     vdata['speed'] = speed
#                     vdata['speed_calculated'] = True

#                     # Save vehicle image if speeding (threshold: 60 km/h)
#                     if speed > 60:
#                         x, y, w, h = vdata['bbox']
#                         vehicle_img = frame[y:y+h, x:x+w]
#                         timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
#                         filename = f"detected_vehicles/vehicle_{vid}_{speed:.1f}kmh_{timestamp}.jpg"
#                         cv2.imwrite(filename, vehicle_img)

#                     # Record speed
#                     self.speed_records.append({
#                         'vehicle_id': vid,
#                         'speed': speed,
#                         'timestamp': datetime.now()
#                     })

#                 vdata['in_roi'] = False

#     def draw_overlay(self, frame):
#         """
#         Draw bounding boxes, speeds, and ROI on frame
#         """
#         output = frame.copy()

#         # Draw ROI lines
#         cv2.line(output, (0, self.roi_y1), (self.width, self.roi_y1), (0, 255, 255), 2)
#         cv2.line(output, (0, self.roi_y2), (self.width, self.roi_y2), (0, 255, 255), 2)
#         cv2.putText(output, "ROI", (10, self.roi_y1 - 10),
#                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)

#         # Draw vehicles
#         for vid, vdata in self.vehicles.items():
#             x, y, w, h = vdata['bbox']
#             cx, cy = vdata['positions'][-1]

#             # Choose color based on ROI status
#             if vdata['in_roi']:
#                 color = (0, 255, 0)  # Green for vehicles in ROI
#             else:
#                 color = (255, 0, 0)  # Blue for other vehicles

#             # Draw bounding box
#             cv2.rectangle(output, (x, y), (x + w, y + h), color, 2)

#             # Draw centroid
#             cv2.circle(output, (cx, cy), 4, (0, 0, 255), -1)

#             # Display vehicle ID
#             cv2.putText(output, f"ID: {vid}", (x, y - 10),
#                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

#             # Display speed if calculated
#             if vdata['speed_calculated'] and 'speed' in vdata:
#                 speed_text = f"Speed: {vdata['speed']:.1f} km/h"
#                 cv2.putText(output, speed_text, (x, y + h + 20),
#                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

#         # Display statistics
#         cv2.putText(output, f"Vehicles Tracked: {len(self.vehicles)}", (10, 30),
#                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
#         cv2.putText(output, f"Speed Records: {len(self.speed_records)}", (10, 60),
#                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

#         return output

#     def run(self, display=True, save_output=True):
#         """
#         Main processing loop
#         """
#         frame_count = 0

#         # Video writer for output
#         if save_output:
#             fourcc = cv2.VideoWriter_fourcc(*'mp4v')
#             out = cv2.VideoWriter('output/output_video.mp4', fourcc, self.fps,
#                                  (self.width, self.height))

#         print("Processing video...")
#         print(f"Resolution: {self.width}x{self.height}")
#         print(f"FPS: {self.fps}")
#         print(f"ROI: Y={self.roi_y1} to Y={self.roi_y2}")

#         while True:
#             ret, frame = self.cap.read()

#             if not ret:
#                 break

#             frame_count += 1

#             # Step 1: Pre-processing
#             preprocessed = self.preprocess_frame(frame)

#             # Step 2: Background Subtraction
#             fg_mask = self.background_subtraction(preprocessed)

#             # Step 3: Morphological Operations
#             morphed_mask = self.morphological_operations(fg_mask)

#             # Step 4: Object Detection
#             detected_objects = self.detect_vehicles(frame, morphed_mask)

#             # Step 5: Vehicle Tracking
#             self.track_vehicles(detected_objects, frame, frame_count)

#             # Step 6: Speed Estimation
#             self.process_roi_and_speed(frame)

#             # Step 7: Draw overlay
#             output_frame = self.draw_overlay(frame)

#             # Display frames
#             if display:
#                 cv2.imshow('Original', frame)
#                 cv2.imshow('Foreground Mask', fg_mask)
#                 cv2.imshow('Morphological', morphed_mask)
#                 cv2.imshow('Vehicle Detection', output_frame)

#                 if cv2.waitKey(30) & 0xFF == ord('q'):
#                     break

#             # Save output video
#             if save_output:
#                 out.write(output_frame)

#             # Progress indicator
#             if frame_count % 30 == 0:
#                 print(f"Processed {frame_count} frames...")

#         # Cleanup
#         self.cap.release()
#         if save_output:
#             out.release()
#         cv2.destroyAllWindows()

#         # Print summary
#         self.print_summary()

#     def print_summary(self):
#         """
#         Print detection and speed estimation summary
#         """
#         print("\n" + "="*50)
#         print("DETECTION SUMMARY")
#         print("="*50)
#         print(f"Total vehicles detected: {self.vehicle_id}")
#         print(f"Speed records: {len(self.speed_records)}")

#         if self.speed_records:
#             print("\nSpeed Records:")
#             for record in self.speed_records:
#                 print(f"  Vehicle {record['vehicle_id']}: {record['speed']:.2f} km/h - "
#                       f"{record['timestamp'].strftime('%H:%M:%S')}")

#             speeds = [r['speed'] for r in self.speed_records]
#             print(f"\nAverage Speed: {np.mean(speeds):.2f} km/h")
#             print(f"Max Speed: {np.max(speeds):.2f} km/h")
#             print(f"Min Speed: {np.min(speeds):.2f} km/h")

#         print("="*50)


# if __name__ == "__main__":
#     # Configuration
#     VIDEO_PATH = "speed_source.mp4"  # Change to your video path
#     PIXEL_TO_METER_RATIO = 0.1  # Adjust based on your camera setup
#     ROI_Y1 = 200  # Top of ROI
#     ROI_Y2 = 400  # Bottom of ROI

#     # Create detector instance
#     detector = VehicleSpeedDetector(
#         video_path=VIDEO_PATH,
#         pixel_to_meter_ratio=PIXEL_TO_METER_RATIO,
#         roi_y1=ROI_Y1,
#         roi_y2=ROI_Y2
#     )

#     # Run detection
#     detector.run(display=True, save_output=True)

import cv2
import numpy as np
import math
from datetime import datetime
import os

class VehicleSpeedDetector:
    """
    Real-time Vehicle Detection and Speed Estimation System
    Based on background subtraction and contour detection
    """

    def __init__(self, video_path, pixel_to_meter_ratio=0.1, roi_y1=200, roi_y2=400, display_width=1280):
        """
        Initialize the vehicle speed detector

        Args:
            video_path: Path to input video file
            pixel_to_meter_ratio: Conversion ratio from pixels to meters
            roi_y1: Top y-coordinate of Region of Interest
            roi_y2: Bottom y-coordinate of Region of Interest
            display_width: Maximum width for display windows (does not affect processing)
        """
        self.video_path = video_path
        self.pixel_to_meter_ratio = pixel_to_meter_ratio
        self.roi_y1 = roi_y1
        self.roi_y2 = roi_y2

        # Initialize video capture
        self.cap = cv2.VideoCapture(video_path)
        self.fps = int(self.cap.get(cv2.CAP_PROP_FPS))
        self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        # Calculate display scale (for viewing only, not processing)
        self.display_width = display_width
        self.display_scale = min(display_width / self.width, 1.0)
        self.display_height = int(self.height * self.display_scale)

        # Background subtractor - using MOG2 as mentioned in paper
        self.bg_subtractor = cv2.createBackgroundSubtractorMOG2(
            history=500, varThreshold=20, detectShadows=True
        )

        # Vehicle tracking data
        self.vehicles = {}
        self.vehicle_id = 0
        self.detected_vehicles = []
        self.speed_records = []

        # Create output directory
        os.makedirs('detected_vehicles', exist_ok=True)
        os.makedirs('output', exist_ok=True)

        # Print resolution info
        print(f"\n{'='*60}")
        print("VEHICLE SPEED DETECTOR INITIALIZED")
        print(f"{'='*60}")
        print(f"Processing Resolution: {self.width}×{self.height}")
        if self.display_scale < 1.0:
            print(f"Display Resolution: {int(self.width*self.display_scale)}×{self.display_height}")
            print(f"Display Scale: {self.display_scale:.1%}")
        else:
            print("Display Resolution: Original size")
        print(f"{'='*60}\n")

    def resize_for_display(self, frame):
        """
        Resize frame for comfortable display without affecting processing
        """
        if self.display_scale >= 1.0:
            return frame

        if len(frame.shape) == 2:  # Grayscale
            h, w = frame.shape
        else:  # Color
            h, w = frame.shape[:2]

        new_w = int(w * self.display_scale)
        new_h = int(h * self.display_scale)

        return cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_AREA)

    def preprocess_frame(self, frame):
        """
        Pre-processing step: Apply Gaussian filter to remove noise
        Formula from paper: G(x) = (1/√(2πσ²)) * e^(-x²/2σ²)
        """
        # Apply Gaussian blur to reduce noise
        gaussian_filtered = cv2.GaussianBlur(frame, (5, 5), 0)
        return gaussian_filtered

    def background_subtraction(self, frame):
        """
        Background subtraction to extract foreground objects
        """
        # Apply background subtraction
        fg_mask = self.bg_subtractor.apply(frame)

        # Remove shadows (value 127 in MOG2)
        _, fg_mask = cv2.threshold(fg_mask, 200, 255, cv2.THRESH_BINARY)

        return fg_mask

    def morphological_operations(self, mask):
        """
        Morphological operations: Erosion followed by Dilation
        """
        # Define structuring element
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))

        # Erosion to remove noise
        eroded = cv2.erode(mask, kernel, iterations=1)

        # Dilation to increase object area
        dilated = cv2.dilate(eroded, kernel, iterations=2)

        # Additional morphological closing to fill gaps
        closed = cv2.morphologyEx(dilated, cv2.MORPH_CLOSE, kernel, iterations=2)

        return closed

    def detect_vehicles(self, frame, mask):
        """
        Object tracking: Find contours and draw bounding boxes
        """
        # Find contours
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        detected_objects = []

        for contour in contours:
            area = cv2.contourArea(contour)

            # Filter small contours (noise) and very large ones
            if area < 500 or area > 50000:
                continue

            # Get bounding box
            x, y, w, h = cv2.boundingRect(contour)

            # Filter by aspect ratio
            aspect_ratio = w / h if h != 0 else 0
            if aspect_ratio < 0.2 or aspect_ratio > 5:
                continue

            # Calculate centroid
            cx = x + w // 2
            cy = y + h // 2

            detected_objects.append({
                'bbox': (x, y, w, h),
                'centroid': (cx, cy),
                'area': area
            })

        return detected_objects

    def calculate_euclidean_distance(self, point1, point2):
        """
        Calculate Euclidean distance between two points
        Formula from paper: Distance = √((x2-x1)² + (y2-y1)²)
        """
        x1, y1 = point1
        x2, y2 = point2
        distance = math.sqrt((x2 - x1)**2 + (y2 - y1)**2)
        return distance

    def estimate_speed(self, vehicle_data):
        """
        Speed estimation based on distance traveled and time taken
        Speed = Distance / Time
        """
        if len(vehicle_data['positions']) < 2:
            return None

        # Get first and last position in ROI
        first_pos = vehicle_data['positions'][0]
        last_pos = vehicle_data['positions'][-1]
        first_time = vehicle_data['timestamps'][0]
        last_time = vehicle_data['timestamps'][-1]

        # Calculate pixel distance
        pixel_distance = self.calculate_euclidean_distance(first_pos, last_pos)

        # Convert to meters
        distance_meters = pixel_distance * self.pixel_to_meter_ratio

        # Calculate time in seconds
        time_seconds = (last_time - first_time).total_seconds()

        if time_seconds == 0:
            return None

        # Calculate speed in m/s then convert to km/h
        speed_ms = distance_meters / time_seconds
        speed_kmh = speed_ms * 3.6

        return speed_kmh

    def track_vehicles(self, detected_objects, frame, frame_count):
        """
        Track vehicles across frames and manage vehicle IDs
        """
        current_time = datetime.now()

        # Update existing vehicles or create new ones
        matched_vehicles = []

        for obj in detected_objects:
            cx, cy = obj['centroid']
            matched = False

            # Try to match with existing vehicles
            for vid, vdata in self.vehicles.items():
                if vid in matched_vehicles:
                    continue

                last_pos = vdata['positions'][-1]
                distance = self.calculate_euclidean_distance((cx, cy), last_pos)

                # If close enough, consider it the same vehicle
                if distance < 100:  # Threshold for matching
                    vdata['positions'].append((cx, cy))
                    vdata['timestamps'].append(current_time)
                    vdata['bbox'] = obj['bbox']
                    vdata['last_seen'] = frame_count
                    matched_vehicles.append(vid)
                    matched = True
                    break

            # Create new vehicle if not matched
            if not matched:
                self.vehicle_id += 1
                self.vehicles[self.vehicle_id] = {
                    'positions': [(cx, cy)],
                    'timestamps': [current_time],
                    'bbox': obj['bbox'],
                    'first_seen': frame_count,
                    'last_seen': frame_count,
                    'in_roi': False,
                    'speed_calculated': False,
                    'entered_roi_frame': None
                }

        # Remove old vehicles (not seen for 30 frames)
        to_remove = []
        for vid, vdata in self.vehicles.items():
            if frame_count - vdata['last_seen'] > 30:
                to_remove.append(vid)

        for vid in to_remove:
            del self.vehicles[vid]

    def process_roi_and_speed(self, frame):
        """
        Process vehicles in ROI and calculate speeds
        """
        for vid, vdata in self.vehicles.items():
            cx, cy = vdata['positions'][-1]

            # Check if vehicle is in ROI
            in_roi = self.roi_y1 <= cy <= self.roi_y2

            # Vehicle entering ROI
            if in_roi and not vdata['in_roi']:
                vdata['in_roi'] = True
                vdata['entered_roi_frame'] = len(vdata['positions']) - 1

            # Vehicle exiting ROI
            elif not in_roi and vdata['in_roi'] and not vdata['speed_calculated']:
                # Calculate speed
                speed = self.estimate_speed(vdata)

                if speed is not None and speed > 0:
                    vdata['speed'] = speed
                    vdata['speed_calculated'] = True

                    # Save vehicle image if speeding (threshold: 60 km/h)
                    if speed > 60:
                        x, y, w, h = vdata['bbox']
                        vehicle_img = frame[y:y+h, x:x+w]
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        filename = f"detected_vehicles/vehicle_{vid}_{speed:.1f}kmh_{timestamp}.jpg"
                        cv2.imwrite(filename, vehicle_img)

                    # Record speed
                    self.speed_records.append({
                        'vehicle_id': vid,
                        'speed': speed,
                        'timestamp': datetime.now()
                    })

                vdata['in_roi'] = False

    def draw_overlay(self, frame):
        """
        Draw bounding boxes, speeds, and ROI on frame
        """
        output = frame.copy()

        # Draw ROI lines
        cv2.line(output, (0, self.roi_y1), (self.width, self.roi_y1), (0, 255, 255), 2)
        cv2.line(output, (0, self.roi_y2), (self.width, self.roi_y2), (0, 255, 255), 2)
        cv2.putText(output, "ROI", (10, self.roi_y1 - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)

        # Draw vehicles
        for vid, vdata in self.vehicles.items():
            x, y, w, h = vdata['bbox']
            cx, cy = vdata['positions'][-1]

            # Choose color based on ROI status
            if vdata['in_roi']:
                color = (0, 255, 0)  # Green for vehicles in ROI
            else:
                color = (255, 0, 0)  # Blue for other vehicles

            # Draw bounding box
            cv2.rectangle(output, (x, y), (x + w, y + h), color, 2)

            # Draw centroid
            cv2.circle(output, (cx, cy), 4, (0, 0, 255), -1)

            # Display vehicle ID
            cv2.putText(output, f"ID: {vid}", (x, y - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

            # Display speed if calculated
            if vdata['speed_calculated'] and 'speed' in vdata:
                speed_text = f"Speed: {vdata['speed']:.1f} km/h"
                cv2.putText(output, speed_text, (x, y + h + 20),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        # Display statistics
        cv2.putText(output, f"Vehicles Tracked: {len(self.vehicles)}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(output, f"Speed Records: {len(self.speed_records)}", (10, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        return output

    def run(self, display=True, save_output=True):
        """
        Main processing loop
        """
        frame_count = 0

        # Video writer for output
        if save_output:
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter('output/output_video.mp4', fourcc, self.fps,
                                 (self.width, self.height))

        print("\n" + "="*60)
        print("PROCESSING VIDEO")
        print("="*60)
        print(f"Resolution: {self.width}×{self.height}")
        print(f"FPS: {self.fps}")
        print(f"ROI: Y={self.roi_y1} to Y={self.roi_y2}")
        print(f"ROI Height: {self.roi_y2 - self.roi_y1} pixels")
        print("="*60)
        print("Press 'q' to stop processing")
        print("="*60 + "\n")

        while True:
            ret, frame = self.cap.read()

            if not ret:
                break

            frame_count += 1

            # Step 1: Pre-processing
            preprocessed = self.preprocess_frame(frame)

            # Step 2: Background Subtraction
            fg_mask = self.background_subtraction(preprocessed)

            # Step 3: Morphological Operations
            morphed_mask = self.morphological_operations(fg_mask)

            # Step 4: Object Detection
            detected_objects = self.detect_vehicles(frame, morphed_mask)

            # Step 5: Vehicle Tracking
            self.track_vehicles(detected_objects, frame, frame_count)

            # Step 6: Speed Estimation
            self.process_roi_and_speed(frame)

            # Step 7: Draw overlay
            output_frame = self.draw_overlay(frame)

            # Display frames (RESIZED for comfortable viewing)
            if display:
                cv2.imshow('Original', self.resize_for_display(frame))
                cv2.imshow('Foreground Mask', self.resize_for_display(fg_mask))
                cv2.imshow('Morphological', self.resize_for_display(morphed_mask))
                cv2.imshow('Vehicle Detection', self.resize_for_display(output_frame))

                if cv2.waitKey(30) & 0xFF == ord('q'):
                    print("\nProcessing stopped by user")
                    break

            # Save output video (ORIGINAL resolution)
            if save_output:
                out.write(output_frame)

            # Progress indicator
            if frame_count % 30 == 0:
                print(f"Processed {frame_count} frames... ({len(self.vehicles)} vehicles tracked)")

        # Cleanup
        self.cap.release()
        if save_output:
            out.release()
        cv2.destroyAllWindows()

        # Print summary
        self.print_summary()

    def print_summary(self):
        """
        Print detection and speed estimation summary
        """
        print("\n" + "="*60)
        print("DETECTION SUMMARY")
        print("="*60)
        print(f"Total vehicles detected: {self.vehicle_id}")
        print(f"Speed records: {len(self.speed_records)}")

        if self.speed_records:
            print("\nSpeed Records:")
            for record in self.speed_records:
                print(f"  Vehicle {record['vehicle_id']}: {record['speed']:.2f} km/h - "
                      f"{record['timestamp'].strftime('%H:%M:%S')}")

            speeds = [r['speed'] for r in self.speed_records]
            print(f"\nAverage Speed: {np.mean(speeds):.2f} km/h")
            print(f"Max Speed: {np.max(speeds):.2f} km/h")
            print(f"Min Speed: {np.min(speeds):.2f} km/h")

        print("="*60 + "\n")


if __name__ == "__main__":
    # Configuration
    VIDEO_PATH = "input_video.mp4"  # Change to your video path
    PIXEL_TO_METER_RATIO = 0.1  # Adjust based on your camera setup
    ROI_Y1 = 200  # Top of ROI
    ROI_Y2 = 400  # Bottom of ROI
    DISPLAY_WIDTH = 1400  # Maximum display width (processing uses original)

    # Create detector instance
    detector = VehicleSpeedDetector(
        video_path=VIDEO_PATH,
        pixel_to_meter_ratio=PIXEL_TO_METER_RATIO,
        roi_y1=ROI_Y1,
        roi_y2=ROI_Y2,
        display_width=DISPLAY_WIDTH  # NEW: Controls window size
    )

    # Run detection
    detector.run(display=True, save_output=True)