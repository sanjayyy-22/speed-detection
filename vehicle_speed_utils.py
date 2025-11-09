# import cv2
# import numpy as np
# import json
# from datetime import datetime
# import matplotlib.pyplot as plt
# import sys

# class ROICalibrator:
#     """
#     Interactive tool to calibrate Region of Interest (ROI) and pixel-to-meter ratio
#     Compatible with headless OpenCV installations
#     """

#     def __init__(self, video_path, display_width=1280):
#         self.video_path = video_path
#         self.cap = cv2.VideoCapture(video_path)
#         self.roi_y1 = None
#         self.roi_y2 = None
#         self.reference_points = []

#         # Get video dimensions
#         ret, frame = self.cap.read()
#         if ret:
#             self.video_height, self.video_width = frame.shape[:2]
#             self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)  # Reset to start
#         else:
#             self.video_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
#             self.video_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

#         # Calculate display scale
#         self.display_width = display_width
#         self.display_scale = min(display_width / self.video_width, 1.0)
#         self.display_height = int(self.video_height * self.display_scale)

#         print(f"\nVideo Resolution: {self.video_width}×{self.video_height}")
#         if self.display_scale < 1.0:
#             print(f"Display Resolution: {self.display_width}×{self.display_height}")
#             print(f"Display Scale: {self.display_scale:.1%}")

#         # Check if GUI is available
#         self.gui_available = self._check_gui_support()

#     def _check_gui_support(self):
#         """Check if OpenCV GUI support is available"""
#         try:
#             test_img = np.zeros((100, 100, 3), dtype=np.uint8)
#             cv2.imshow('test', test_img)
#             cv2.destroyAllWindows()
#             return True
#         except cv2.error:
#             return False

#     def _resize_for_display(self, frame):
#         """Resize frame for display"""
#         if self.display_scale >= 1.0:
#             return frame

#         new_size = (self.display_width, self.display_height)
#         return cv2.resize(frame, new_size, interpolation=cv2.INTER_AREA)

#     def _scale_y_to_original(self, display_y):
#         """Convert display Y coordinate back to original video coordinate"""
#         return int(display_y / self.display_scale)

#     def select_roi_manual(self):
#         """
#         Manual ROI selection via console input (no GUI required)
#         """
#         ret, frame = self.cap.read()
#         if not ret:
#             print("Error: Cannot read video")
#             return None, None

#         height, width = frame.shape[:2]

#         print("\n" + "="*60)
#         print("ROI SELECTION (Manual Mode)")
#         print("="*60)
#         print(f"Video dimensions: {width} x {height} pixels")
#         print("\nThe Region of Interest (ROI) is the area where speed will be measured.")
#         print("You need to specify the TOP and BOTTOM Y-coordinates.\n")

#         # Save a reference frame
#         cv2.imwrite('roi_reference_frame.jpg', frame)
#         print("Reference frame saved as 'roi_reference_frame.jpg'")
#         print("Open this image to see the video frame and estimate coordinates.\n")

#         print("Recommended ROI setup:")
#         print(f"  - Top Y: Between {int(height*0.3)} and {int(height*0.4)}")
#         print(f"  - Bottom Y: Between {int(height*0.6)} and {int(height*0.7)}")
#         print(f"  - ROI height should be 150-300 pixels (about 10-15 meters real distance)")

#         # Get ROI top
#         while True:
#             try:
#                 print(f"\nEnter TOP Y-coordinate (0-{height}): ", end='')
#                 roi_y1 = int(input())
#                 if 0 <= roi_y1 < height:
#                     break
#                 print(f"Please enter a value between 0 and {height}")
#             except ValueError:
#                 print("Please enter a valid integer")

#         # Get ROI bottom
#         while True:
#             try:
#                 print(f"Enter BOTTOM Y-coordinate ({roi_y1}-{height}): ", end='')
#                 roi_y2 = int(input())
#                 if roi_y1 < roi_y2 <= height:
#                     break
#                 print(f"Please enter a value between {roi_y1} and {height}")
#             except ValueError:
#                 print("Please enter a valid integer")

#         # Create visualization
#         frame_viz = frame.copy()
#         cv2.line(frame_viz, (0, roi_y1), (width, roi_y1), (0, 255, 255), 3)
#         cv2.line(frame_viz, (0, roi_y2), (width, roi_y2), (0, 255, 255), 3)
#         cv2.putText(frame_viz, f"ROI Top: {roi_y1}", (10, roi_y1 - 10),
#                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
#         cv2.putText(frame_viz, f"ROI Bottom: {roi_y2}", (10, roi_y2 + 30),
#                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
#         cv2.rectangle(frame_viz, (0, roi_y1), (width, roi_y2), (0, 255, 0), 2)

#         cv2.imwrite('roi_selected.jpg', frame_viz)
#         print("\nROI visualization saved as 'roi_selected.jpg'")
#         print(f"ROI Height: {roi_y2 - roi_y1} pixels")

#         self.cap.release()
#         return roi_y1, roi_y2

#     def select_roi(self):
#         """
#         Select ROI - automatically chooses GUI or manual mode
#         """
#         if self.gui_available:
#             print("GUI support detected. Using interactive mode...")
#             return self._select_roi_gui()
#         else:
#             print("No GUI support detected. Using manual mode...")
#             return self.select_roi_manual()

#     def _select_roi_gui(self):
#         """
#         GUI-based ROI selection (original method)
#         """
#         ret, frame = self.cap.read()
#         if not ret:
#             print("Error: Cannot read video")
#             return None, None

#         print("\nROI Selection Instructions:")
#         print("1. Click to set the TOP line of ROI")
#         print("2. Click to set the BOTTOM line of ROI")
#         print("Press 'r' to reset, 'c' to confirm")

#         def mouse_callback(event, x, y, flags, param):
#             if event == cv2.EVENT_LBUTTONDOWN:
#                 if self.roi_y1 is None:
#                     self.roi_y1 = y
#                     print(f"ROI Top set at Y = {y}")
#                 elif self.roi_y2 is None:
#                     self.roi_y2 = y
#                     print(f"ROI Bottom set at Y = {y}")

#         cv2.namedWindow('ROI Selection')
#         cv2.setMouseCallback('ROI Selection', mouse_callback)

#         while True:
#             display = frame.copy()

#             if self.roi_y1 is not None:
#                 cv2.line(display, (0, self.roi_y1), (frame.shape[1], self.roi_y1),
#                         (0, 255, 255), 2)
#                 cv2.putText(display, f"ROI Top: {self.roi_y1}", (10, self.roi_y1 - 10),
#                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)

#             if self.roi_y2 is not None:
#                 cv2.line(display, (0, self.roi_y2), (frame.shape[1], self.roi_y2),
#                         (0, 255, 255), 2)
#                 cv2.putText(display, f"ROI Bottom: {self.roi_y2}", (10, self.roi_y2 + 20),
#                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)

#             cv2.imshow('ROI Selection', display)

#             key = cv2.waitKey(1) & 0xFF
#             if key == ord('r'):
#                 self.roi_y1 = None
#                 self.roi_y2 = None
#                 print("ROI reset")
#             elif key == ord('c') and self.roi_y1 is not None and self.roi_y2 is not None:
#                 print("ROI confirmed")
#                 break
#             elif key == ord('q'):
#                 break

#         cv2.destroyAllWindows()
#         self.cap.release()

#         return self.roi_y1, self.roi_y2

#     def calibrate_pixel_to_meter_manual(self, frame_path='roi_reference_frame.jpg'):
#         """
#         Manual pixel-to-meter calibration (no GUI required)
#         """
#         # Read frame
#         if hasattr(self, 'cap') and self.cap.isOpened():
#             ret, frame = self.cap.read()
#         else:
#             self.cap = cv2.VideoCapture(self.video_path)
#             ret, frame = self.cap.read()

#         if not ret:
#             print("Error: Cannot read video")
#             return None

#         height, width = frame.shape[:2]

#         print("\n" + "="*60)
#         print("PIXEL-TO-METER CALIBRATION (Manual Mode)")
#         print("="*60)
#         print("\nYou need to identify a known distance in the video.")
#         print("Common references:")
#         print("  - Road lane width: 3.5 meters")
#         print("  - Lane marking length: 3 meters")
#         print("  - Lane marking gap: 9 meters")
#         print("  - Vehicle length (sedan): 4-5 meters")

#         cv2.imwrite('calibration_frame.jpg', frame)
#         print("\nCalibration frame saved as 'calibration_frame.jpg'")
#         print("Open this image to identify two points with known distance.\n")

#         # Get known distance
#         while True:
#             try:
#                 print("Enter the known distance in METERS: ", end='')
#                 known_distance = float(input())
#                 if known_distance > 0:
#                     break
#                 print("Distance must be positive")
#             except ValueError:
#                 print("Please enter a valid number")

#         print(f"\nNow enter the pixel coordinates of two points {known_distance}m apart.")

#         # Get first point
#         print("\nFirst Point:")
#         while True:
#             try:
#                 x1 = int(input(f"  X1 (0-{width}): "))
#                 y1 = int(input(f"  Y1 (0-{height}): "))
#                 if 0 <= x1 < width and 0 <= y1 < height:
#                     break
#                 print("Coordinates out of bounds")
#             except ValueError:
#                 print("Please enter valid integers")

#         # Get second point
#         print("\nSecond Point:")
#         while True:
#             try:
#                 x2 = int(input(f"  X2 (0-{width}): "))
#                 y2 = int(input(f"  Y2 (0-{height}): "))
#                 if 0 <= x2 < width and 0 <= y2 < height:
#                     break
#                 print("Coordinates out of bounds")
#             except ValueError:
#                 print("Please enter valid integers")

#         # Calculate pixel distance
#         pixel_distance = np.sqrt((x2 - x1)**2 + (y2 - y1)**2)
#         pixel_to_meter_ratio = known_distance / pixel_distance

#         # Visualize
#         frame_viz = frame.copy()
#         cv2.circle(frame_viz, (x1, y1), 8, (0, 0, 255), -1)
#         cv2.circle(frame_viz, (x2, y2), 8, (0, 0, 255), -1)
#         cv2.line(frame_viz, (x1, y1), (x2, y2), (0, 255, 0), 3)
#         cv2.putText(frame_viz, f"Distance: {known_distance}m",
#                    (int((x1+x2)/2), int((y1+y2)/2)-10),
#                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
#         cv2.putText(frame_viz, f"Pixel Distance: {pixel_distance:.1f}px",
#                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
#         cv2.putText(frame_viz, f"Ratio: {pixel_to_meter_ratio:.6f}",
#                    (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

#         cv2.imwrite('calibration_result.jpg', frame_viz)
#         print("\nCalibration visualization saved as 'calibration_result.jpg'")

#         print("\n" + "="*60)
#         print("CALIBRATION RESULT")
#         print("="*60)
#         print(f"Pixel Distance: {pixel_distance:.2f} pixels")
#         print(f"Real Distance: {known_distance} meters")
#         print(f"Pixel-to-Meter Ratio: {pixel_to_meter_ratio:.6f}")
#         print("="*60)

#         self.cap.release()
#         return pixel_to_meter_ratio

#     def calibrate_pixel_to_meter(self, known_distance_meters=10):
#         """
#         Calibrate pixel-to-meter ratio - automatically chooses GUI or manual mode
#         """
#         if self.gui_available:
#             print("Using interactive calibration...")
#             return self._calibrate_pixel_to_meter_gui(known_distance_meters)
#         else:
#             print("Using manual calibration...")
#             return self.calibrate_pixel_to_meter_manual()

#     def _calibrate_pixel_to_meter_gui(self, known_distance_meters=10):
#         """
#         GUI-based calibration (original method)
#         """
#         self.cap = cv2.VideoCapture(self.video_path)
#         ret, frame = self.cap.read()
#         if not ret:
#             print("Error: Cannot read video")
#             return None

#         print(f"\nPixel-to-Meter Calibration:")
#         print(f"Click two points that are {known_distance_meters} meters apart in real world")
#         print("Press 'r' to reset, 'c' to confirm")

#         points = []

#         def mouse_callback(event, x, y, flags, param):
#             if event == cv2.EVENT_LBUTTONDOWN and len(points) < 2:
#                 points.append((x, y))
#                 print(f"Point {len(points)} selected: ({x}, {y})")

#         cv2.namedWindow('Calibration')
#         cv2.setMouseCallback('Calibration', mouse_callback)

#         while True:
#             display = frame.copy()

#             for i, pt in enumerate(points):
#                 cv2.circle(display, pt, 5, (0, 0, 255), -1)
#                 cv2.putText(display, f"P{i+1}", (pt[0] + 10, pt[1]),
#                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

#             if len(points) == 2:
#                 cv2.line(display, points[0], points[1], (0, 255, 0), 2)
#                 pixel_distance = np.sqrt((points[1][0] - points[0][0])**2 +
#                                         (points[1][1] - points[0][1])**2)
#                 cv2.putText(display, f"Pixel Distance: {pixel_distance:.1f}",
#                            (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

#             cv2.imshow('Calibration', display)

#             key = cv2.waitKey(1) & 0xFF
#             if key == ord('r'):
#                 points.clear()
#                 print("Points reset")
#             elif key == ord('c') and len(points) == 2:
#                 break
#             elif key == ord('q'):
#                 break

#         cv2.destroyAllWindows()
#         self.cap.release()

#         if len(points) == 2:
#             pixel_distance = np.sqrt((points[1][0] - points[0][0])**2 +
#                                     (points[1][1] - points[0][1])**2)
#             pixel_to_meter_ratio = known_distance_meters / pixel_distance
#             print(f"\nCalibration Result:")
#             print(f"Pixel Distance: {pixel_distance:.2f} pixels")
#             print(f"Real Distance: {known_distance_meters} meters")
#             print(f"Pixel-to-Meter Ratio: {pixel_to_meter_ratio:.6f}")
#             return pixel_to_meter_ratio

#         return None


# class SpeedAnalyzer:
#     """
#     Analyze and visualize speed detection results
#     """

#     def __init__(self, speed_records):
#         self.speed_records = speed_records

#     def generate_report(self, output_file='speed_report.txt'):
#         """
#         Generate text report of speed detection results
#         """
#         with open(output_file, 'w') as f:
#             f.write("="*60 + "\n")
#             f.write("VEHICLE SPEED DETECTION REPORT\n")
#             f.write("="*60 + "\n\n")
#             f.write(f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")

#             if not self.speed_records:
#                 f.write("No vehicles detected.\n")
#                 return

#             f.write(f"Total Vehicles: {len(self.speed_records)}\n\n")

#             speeds = [r['speed'] for r in self.speed_records]
#             f.write("Speed Statistics:\n")
#             f.write(f"  Average Speed: {np.mean(speeds):.2f} km/h\n")
#             f.write(f"  Median Speed: {np.median(speeds):.2f} km/h\n")
#             f.write(f"  Max Speed: {np.max(speeds):.2f} km/h\n")
#             f.write(f"  Min Speed: {np.min(speeds):.2f} km/h\n")
#             f.write(f"  Std Deviation: {np.std(speeds):.2f} km/h\n\n")

#             # Speed violations (assuming 60 km/h limit)
#             violations = [r for r in self.speed_records if r['speed'] > 60]
#             f.write(f"Speed Violations (>60 km/h): {len(violations)}\n")
#             f.write(f"Violation Rate: {len(violations)/len(self.speed_records)*100:.1f}%\n\n")

#             f.write("Individual Vehicle Records:\n")
#             f.write("-"*60 + "\n")
#             for i, record in enumerate(self.speed_records, 1):
#                 f.write(f"{i}. Vehicle ID: {record['vehicle_id']}\n")
#                 f.write(f"   Speed: {record['speed']:.2f} km/h\n")
#                 f.write(f"   Time: {record['timestamp'].strftime('%H:%M:%S')}\n")
#                 if record['speed'] > 60:
#                     f.write(f"   Status: VIOLATION\n")
#                 f.write("\n")

#         print(f"Report saved to {output_file}")

#     def plot_speed_distribution(self, output_file='speed_distribution.png'):
#         """
#         Create histogram of speed distribution
#         """
#         if not self.speed_records:
#             print("No speed records to plot")
#             return

#         speeds = [r['speed'] for r in self.speed_records]

#         plt.figure(figsize=(10, 6))
#         plt.hist(speeds, bins=20, color='skyblue', edgecolor='black', alpha=0.7)
#         plt.axvline(60, color='red', linestyle='--', linewidth=2, label='Speed Limit (60 km/h)')
#         plt.xlabel('Speed (km/h)', fontsize=12)
#         plt.ylabel('Number of Vehicles', fontsize=12)
#         plt.title('Vehicle Speed Distribution', fontsize=14, fontweight='bold')
#         plt.legend()
#         plt.grid(True, alpha=0.3)
#         plt.tight_layout()
#         plt.savefig(output_file, dpi=300)
#         print(f"Speed distribution plot saved to {output_file}")
#         plt.close()

#     def plot_speed_timeline(self, output_file='speed_timeline.png'):
#         """
#         Create timeline plot of vehicle speeds
#         """
#         if not self.speed_records:
#             print("No speed records to plot")
#             return

#         times = [(r['timestamp'] - self.speed_records[0]['timestamp']).total_seconds()
#                  for r in self.speed_records]
#         speeds = [r['speed'] for r in self.speed_records]

#         plt.figure(figsize=(12, 6))
#         plt.scatter(times, speeds, c=speeds, cmap='RdYlGn_r', s=100, alpha=0.6, edgecolors='black')
#         plt.axhline(60, color='red', linestyle='--', linewidth=2, label='Speed Limit')
#         plt.colorbar(label='Speed (km/h)')
#         plt.xlabel('Time (seconds)', fontsize=12)
#         plt.ylabel('Speed (km/h)', fontsize=12)
#         plt.title('Vehicle Speed Timeline', fontsize=14, fontweight='bold')
#         plt.legend()
#         plt.grid(True, alpha=0.3)
#         plt.tight_layout()
#         plt.savefig(output_file, dpi=300)
#         print(f"Speed timeline plot saved to {output_file}")
#         plt.close()

#     def export_to_json(self, output_file='speed_data.json'):
#         """
#         Export speed records to JSON format
#         """
#         data = {
#             'report_date': datetime.now().isoformat(),
#             'total_vehicles': len(self.speed_records),
#             'vehicles': []
#         }

#         for record in self.speed_records:
#             data['vehicles'].append({
#                 'vehicle_id': record['vehicle_id'],
#                 'speed_kmh': round(record['speed'], 2),
#                 'timestamp': record['timestamp'].isoformat(),
#                 'violation': record['speed'] > 60
#             })

#         with open(output_file, 'w') as f:
#             json.dump(data, f, indent=4)

#         print(f"Speed data exported to {output_file}")


# class ConfigManager:
#     """
#     Manage configuration settings
#     """

#     @staticmethod
#     def save_config(config_dict, filename='config.json'):
#         """
#         Save configuration to JSON file
#         """
#         with open(filename, 'w') as f:
#             json.dump(config_dict, f, indent=4)
#         print(f"Configuration saved to {filename}")

#     @staticmethod
#     def load_config(filename='config.json'):
#         """
#         Load configuration from JSON file
#         """
#         try:
#             with open(filename, 'r') as f:
#                 config = json.load(f)
#             print(f"Configuration loaded from {filename}")
#             return config
#         except FileNotFoundError:
#             print(f"Configuration file {filename} not found")
#             return None


# def create_default_config():
#     """
#     Create default configuration file
#     """
#     config = {
#         'video_path': 'input_video.mp4',
#         'pixel_to_meter_ratio': 0.1,
#         'roi_y1': 200,
#         'roi_y2': 400,
#         'speed_limit_kmh': 60,
#         'min_contour_area': 500,
#         'max_contour_area': 50000,
#         'tracking_distance_threshold': 100,
#         'vehicle_timeout_frames': 30,
#         'bg_subtractor_history': 500,
#         'bg_subtractor_threshold': 20,
#         'gaussian_kernel_size': 5,
#         'morphology_kernel_size': 5
#     }

#     ConfigManager.save_config(config)
#     return config


# if __name__ == "__main__":
#     print("Vehicle Speed Detection - Utility Modules")
#     print("="*50)
#     print("\nAvailable utilities:")
#     print("1. ROI Calibrator - Interactive ROI selection")
#     print("2. Speed Analyzer - Generate reports and visualizations")
#     print("3. Config Manager - Manage configuration settings")
#     print("\nImport these modules in your main script to use them.")


import cv2
import numpy as np
import json
from datetime import datetime
import matplotlib.pyplot as plt
import sys

class ROICalibrator:
    """
    Interactive tool to calibrate Region of Interest (ROI) and pixel-to-meter ratio
    Compatible with headless OpenCV installations
    """

    def __init__(self, video_path, display_width=1280):
        self.video_path = video_path
        self.cap = cv2.VideoCapture(video_path)
        self.roi_y1 = None
        self.roi_y2 = None
        self.reference_points = []

        # Get video dimensions
        ret, frame = self.cap.read()
        if ret:
            self.video_height, self.video_width = frame.shape[:2]
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)  # Reset to start
        else:
            self.video_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            self.video_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        # Calculate display scale
        self.display_width = display_width
        self.display_scale = min(display_width / self.video_width, 1.0)
        self.display_height = int(self.video_height * self.display_scale)

        print(f"\nVideo Resolution: {self.video_width}×{self.video_height}")
        if self.display_scale < 1.0:
            print(f"Display Resolution: {self.display_width}×{self.display_height}")
            print(f"Display Scale: {self.display_scale:.1%}")

        # Check if GUI is available
        self.gui_available = self._check_gui_support()

    def _check_gui_support(self):
        """Check if OpenCV GUI support is available"""
        try:
            test_img = np.zeros((100, 100, 3), dtype=np.uint8)
            cv2.imshow('test', test_img)
            cv2.destroyAllWindows()
            return True
        except cv2.error:
            return False

    def _resize_for_display(self, frame):
        """Resize frame for display"""
        if self.display_scale >= 1.0:
            return frame

        new_size = (self.display_width, self.display_height)
        return cv2.resize(frame, new_size, interpolation=cv2.INTER_AREA)

    def _scale_y_to_original(self, display_y):
        """Convert display Y coordinate back to original video coordinate"""
        return int(display_y / self.display_scale)

    def select_roi_manual(self):
        """
        Manual ROI selection via console input (no GUI required)
        """
        ret, frame = self.cap.read()
        if not ret:
            print("Error: Cannot read video")
            return None, None

        height, width = frame.shape[:2]

        print("\n" + "="*60)
        print("ROI SELECTION (Manual Mode)")
        print("="*60)
        print(f"Video dimensions: {width} x {height} pixels")
        print("\nThe Region of Interest (ROI) is the area where speed will be measured.")
        print("You need to specify the TOP and BOTTOM Y-coordinates.\n")

        # Save a reference frame
        cv2.imwrite('roi_reference_frame.jpg', frame)
        print("Reference frame saved as 'roi_reference_frame.jpg'")
        print("Open this image to see the video frame and estimate coordinates.\n")

        print("Recommended ROI setup:")
        print(f"  - Top Y: Between {int(height*0.3)} and {int(height*0.4)}")
        print(f"  - Bottom Y: Between {int(height*0.6)} and {int(height*0.7)}")
        print(f"  - ROI height should be 150-300 pixels (about 10-15 meters real distance)")

        # Get ROI top
        while True:
            try:
                print(f"\nEnter TOP Y-coordinate (0-{height}): ", end='')
                roi_y1 = int(input())
                if 0 <= roi_y1 < height:
                    break
                print(f"Please enter a value between 0 and {height}")
            except ValueError:
                print("Please enter a valid integer")

        # Get ROI bottom
        while True:
            try:
                print(f"Enter BOTTOM Y-coordinate ({roi_y1}-{height}): ", end='')
                roi_y2 = int(input())
                if roi_y1 < roi_y2 <= height:
                    break
                print(f"Please enter a value between {roi_y1} and {height}")
            except ValueError:
                print("Please enter a valid integer")

        # Create visualization
        frame_viz = frame.copy()
        cv2.line(frame_viz, (0, roi_y1), (width, roi_y1), (0, 255, 255), 3)
        cv2.line(frame_viz, (0, roi_y2), (width, roi_y2), (0, 255, 255), 3)
        cv2.putText(frame_viz, f"ROI Top: {roi_y1}", (10, roi_y1 - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
        cv2.putText(frame_viz, f"ROI Bottom: {roi_y2}", (10, roi_y2 + 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
        cv2.rectangle(frame_viz, (0, roi_y1), (width, roi_y2), (0, 255, 0), 2)

        cv2.imwrite('roi_selected.jpg', frame_viz)
        print("\nROI visualization saved as 'roi_selected.jpg'")
        print(f"ROI Height: {roi_y2 - roi_y1} pixels")

        self.cap.release()
        return roi_y1, roi_y2

    def _scale_y_to_display(self, original_y):
        """Convert original Y coordinate to display coordinate"""
        return int(original_y * self.display_scale)


    def select_roi(self):
        """
        Select ROI - automatically chooses GUI or manual mode
        """
        if self.gui_available:
            print("GUI support detected. Using interactive mode...")
            return self._select_roi_gui()
        else:
            print("No GUI support detected. Using manual mode...")
            return self.select_roi_manual()

    def _select_roi_gui(self):
        """
        GUI-based ROI selection (original method)
        """
        ret, frame = self.cap.read()
        if not ret:
            print("Error: Cannot read video")
            return None, None

        print("\nROI Selection Instructions:")
        print("1. Click to set the TOP line of ROI")
        print("2. Click to set the BOTTOM line of ROI")
        print("Press 'r' to reset, 'c' to confirm")

        # def mouse_callback(event, x, y, flags, param):
        #     if event == cv2.EVENT_LBUTTONDOWN:
        #         if self.roi_y1 is None:
        #             self.roi_y1 = y
        #             print(f"ROI Top set at Y = {y}")
        #         elif self.roi_y2 is None:
        #             self.roi_y2 = y
        #             print(f"ROI Bottom set at Y = {y}")

        def mouse_callback(event, x, y, flags, param):
            if event == cv2.EVENT_LBUTTONDOWN:
                # Convert click position from display to original video coordinates
                original_y = self._scale_y_to_original(y)
                if self.roi_y1 is None:
                    self.roi_y1 = original_y
                    print(f"ROI Top set at Y = {self.roi_y1} (display Y={y})")
                elif self.roi_y2 is None:
                    self.roi_y2 = original_y
                    print(f"ROI Bottom set at Y = {self.roi_y2} (display Y={y})")


        cv2.namedWindow('ROI Selection')
        cv2.setMouseCallback('ROI Selection', mouse_callback)

        while True:
            display = frame.copy()

            if self.roi_y1 is not None:
                disp_y1 = self._scale_y_to_display(self.roi_y1)
                cv2.line(display, (0, disp_y1), (frame.shape[1], disp_y1), (0, 255, 255), 2)
                cv2.putText(display, f"ROI Top: {self.roi_y1}", (10, disp_y1 - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)

            if self.roi_y2 is not None:
                disp_y2 = self._scale_y_to_display(self.roi_y2)
                cv2.line(display, (0, disp_y2), (frame.shape[1], disp_y2), (0, 255, 255), 2)
                cv2.putText(display, f"ROI Bottom: {self.roi_y2}", (10, disp_y2 + 20),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)

            display_resized = self._resize_for_display(display)
            cv2.imshow('ROI Selection', display_resized)


            key = cv2.waitKey(1) & 0xFF
            if key == ord('r'):
                self.roi_y1 = None
                self.roi_y2 = None
                print("ROI reset")
            elif key == ord('c') and self.roi_y1 is not None and self.roi_y2 is not None:
                print("ROI confirmed")
                break
            elif key == ord('q'):
                break

        cv2.destroyAllWindows()
        self.cap.release()

        return self.roi_y1, self.roi_y2

    def calibrate_pixel_to_meter_manual(self, frame_path='roi_reference_frame.jpg'):
        """
        Manual pixel-to-meter calibration (no GUI required)
        """
        # Read frame
        if hasattr(self, 'cap') and self.cap.isOpened():
            ret, frame = self.cap.read()
        else:
            self.cap = cv2.VideoCapture(self.video_path)
            ret, frame = self.cap.read()

        if not ret:
            print("Error: Cannot read video")
            return None

        height, width = frame.shape[:2]

        print("\n" + "="*60)
        print("PIXEL-TO-METER CALIBRATION (Manual Mode)")
        print("="*60)
        print("\nYou need to identify a known distance in the video.")
        print("Common references:")
        print("  - Road lane width: 3.5 meters")
        print("  - Lane marking length: 3 meters")
        print("  - Lane marking gap: 9 meters")
        print("  - Vehicle length (sedan): 4-5 meters")

        cv2.imwrite('calibration_frame.jpg', frame)
        print("\nCalibration frame saved as 'calibration_frame.jpg'")
        print("Open this image to identify two points with known distance.\n")

        # Get known distance
        while True:
            try:
                print("Enter the known distance in METERS: ", end='')
                known_distance = float(input())
                if known_distance > 0:
                    break
                print("Distance must be positive")
            except ValueError:
                print("Please enter a valid number")

        print(f"\nNow enter the pixel coordinates of two points {known_distance}m apart.")

        # Get first point
        print("\nFirst Point:")
        while True:
            try:
                x1 = int(input(f"  X1 (0-{width}): "))
                y1 = int(input(f"  Y1 (0-{height}): "))
                if 0 <= x1 < width and 0 <= y1 < height:
                    break
                print("Coordinates out of bounds")
            except ValueError:
                print("Please enter valid integers")

        # Get second point
        print("\nSecond Point:")
        while True:
            try:
                x2 = int(input(f"  X2 (0-{width}): "))
                y2 = int(input(f"  Y2 (0-{height}): "))
                if 0 <= x2 < width and 0 <= y2 < height:
                    break
                print("Coordinates out of bounds")
            except ValueError:
                print("Please enter valid integers")

        # Calculate pixel distance
        pixel_distance = np.sqrt((x2 - x1)*2 + (y2 - y1)*2)
        pixel_to_meter_ratio = known_distance / pixel_distance

        # Visualize
        frame_viz = frame.copy()
        cv2.circle(frame_viz, (x1, y1), 8, (0, 0, 255), -1)
        cv2.circle(frame_viz, (x2, y2), 8, (0, 0, 255), -1)
        cv2.line(frame_viz, (x1, y1), (x2, y2), (0, 255, 0), 3)
        cv2.putText(frame_viz, f"Distance: {known_distance}m",
                   (int((x1+x2)/2), int((y1+y2)/2)-10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        cv2.putText(frame_viz, f"Pixel Distance: {pixel_distance:.1f}px",
                   (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        cv2.putText(frame_viz, f"Ratio: {pixel_to_meter_ratio:.6f}",
                   (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

        cv2.imwrite('calibration_result.jpg', frame_viz)
        print("\nCalibration visualization saved as 'calibration_result.jpg'")

        print("\n" + "="*60)
        print("CALIBRATION RESULT")
        print("="*60)
        print(f"Pixel Distance: {pixel_distance:.2f} pixels")
        print(f"Real Distance: {known_distance} meters")
        print(f"Pixel-to-Meter Ratio: {pixel_to_meter_ratio:.6f}")
        print("="*60)

        self.cap.release()
        return pixel_to_meter_ratio

    def calibrate_pixel_to_meter(self, known_distance_meters=10):
        """
        Calibrate pixel-to-meter ratio - automatically chooses GUI or manual mode
        """
        if self.gui_available:
            print("Using interactive calibration...")
            return self._calibrate_pixel_to_meter_gui(known_distance_meters)
        else:
            print("Using manual calibration...")
            return self.calibrate_pixel_to_meter_manual()

    def _calibrate_pixel_to_meter_gui(self, known_distance_meters=10):
        """
        GUI-based calibration (original method)
        """
        self.cap = cv2.VideoCapture(self.video_path)
        ret, frame = self.cap.read()
        if not ret:
            print("Error: Cannot read video")
            return None

        print(f"\nPixel-to-Meter Calibration:")
        print(f"Click two points that are {known_distance_meters} meters apart in real world")
        print("Press 'r' to reset, 'c' to confirm")

        points = []

        # def mouse_callback(event, x, y, flags, param):
        #     if event == cv2.EVENT_LBUTTONDOWN and len(points) < 2:
        #         points.append((x, y))
        #         print(f"Point {len(points)} selected: ({x}, {y})")
        def mouse_callback(event, x, y, flags, param):
            if event == cv2.EVENT_LBUTTONDOWN and len(points) < 2:
                # Convert click position to original coordinate
                original_x = int(x / self.display_scale)
                original_y = int(y / self.display_scale)
                points.append((original_x, original_y))
                print(f"Point {len(points)} selected: ({original_x}, {original_y}) (display: {x}, {y})")


        cv2.namedWindow('Calibration')
        cv2.setMouseCallback('Calibration', mouse_callback)

        while True:
            display = frame.copy()

            for i, pt in enumerate(points):
                cv2.circle(display, pt, 5, (0, 0, 255), -1)
                cv2.putText(display, f"P{i+1}", (pt[0] + 10, pt[1]),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

            if len(points) == 2:
                cv2.line(display, points[0], points[1], (0, 255, 0), 2)
                pixel_distance = np.sqrt((points[1][0] - points[0][0])**2 +
                                        (points[1][1] - points[0][1])**2)
                cv2.putText(display, f"Pixel Distance: {pixel_distance:.1f}",
                           (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

            #cv2.imshow('Calibration', display)
            display_resized = self._resize_for_display(display)
            cv2.imshow('Calibration', display_resized)


            key = cv2.waitKey(1) & 0xFF
            if key == ord('r'):
                points.clear()
                print("Points reset")
            elif key == ord('c') and len(points) == 2:
                break
            elif key == ord('q'):
                break

        cv2.destroyAllWindows()
        self.cap.release()

        if len(points) == 2:
            pixel_distance = np.sqrt((points[1][0] - points[0][0])**2 +
                                    (points[1][1] - points[0][1])**2)
            pixel_to_meter_ratio = known_distance_meters / pixel_distance
            print(f"\nCalibration Result:")
            print(f"Pixel Distance: {pixel_distance:.2f} pixels")
            print(f"Real Distance: {known_distance_meters} meters")
            print(f"Pixel-to-Meter Ratio: {pixel_to_meter_ratio:.6f}")
            return pixel_to_meter_ratio

        return None


class SpeedAnalyzer:
    """
    Analyze and visualize speed detection results
    """

    def __init__(self, speed_records):
        self.speed_records = speed_records

    def generate_report(self, output_file='speed_report.txt'):
        """
        Generate text report of speed detection results
        """
        with open(output_file, 'w') as f:
            f.write("="*60 + "\n")
            f.write("VEHICLE SPEED DETECTION REPORT\n")
            f.write("="*60 + "\n\n")
            f.write(f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")

            if not self.speed_records:
                f.write("No vehicles detected.\n")
                return

            f.write(f"Total Vehicles: {len(self.speed_records)}\n\n")

            speeds = [r['speed'] for r in self.speed_records]
            f.write("Speed Statistics:\n")
            f.write(f"  Average Speed: {np.mean(speeds):.2f} km/h\n")
            f.write(f"  Median Speed: {np.median(speeds):.2f} km/h\n")
            f.write(f"  Max Speed: {np.max(speeds):.2f} km/h\n")
            f.write(f"  Min Speed: {np.min(speeds):.2f} km/h\n")
            f.write(f"  Std Deviation: {np.std(speeds):.2f} km/h\n\n")

            # Speed violations (assuming 60 km/h limit)
            violations = [r for r in self.speed_records if r['speed'] > 60]
            f.write(f"Speed Violations (>60 km/h): {len(violations)}\n")
            f.write(f"Violation Rate: {len(violations)/len(self.speed_records)*100:.1f}%\n\n")

            f.write("Individual Vehicle Records:\n")
            f.write("-"*60 + "\n")
            for i, record in enumerate(self.speed_records, 1):
                f.write(f"{i}. Vehicle ID: {record['vehicle_id']}\n")
                f.write(f"   Speed: {record['speed']:.2f} km/h\n")
                f.write(f"   Time: {record['timestamp'].strftime('%H:%M:%S')}\n")
                if record['speed'] > 60:
                    f.write(f"   Status: VIOLATION\n")
                f.write("\n")

        print(f"Report saved to {output_file}")

    def plot_speed_distribution(self, output_file='speed_distribution.png'):
        """
        Create histogram of speed distribution
        """
        if not self.speed_records:
            print("No speed records to plot")
            return

        speeds = [r['speed'] for r in self.speed_records]

        plt.figure(figsize=(10, 6))
        plt.hist(speeds, bins=20, color='skyblue', edgecolor='black', alpha=0.7)
        plt.axvline(60, color='red', linestyle='--', linewidth=2, label='Speed Limit (60 km/h)')
        plt.xlabel('Speed (km/h)', fontsize=12)
        plt.ylabel('Number of Vehicles', fontsize=12)
        plt.title('Vehicle Speed Distribution', fontsize=14, fontweight='bold')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(output_file, dpi=300)
        print(f"Speed distribution plot saved to {output_file}")
        plt.close()

    def plot_speed_timeline(self, output_file='speed_timeline.png'):
        """
        Create timeline plot of vehicle speeds
        """
        if not self.speed_records:
            print("No speed records to plot")
            return

        times = [(r['timestamp'] - self.speed_records[0]['timestamp']).total_seconds()
                 for r in self.speed_records]
        speeds = [r['speed'] for r in self.speed_records]

        plt.figure(figsize=(12, 6))
        plt.scatter(times, speeds, c=speeds, cmap='RdYlGn_r', s=100, alpha=0.6, edgecolors='black')
        plt.axhline(60, color='red', linestyle='--', linewidth=2, label='Speed Limit')
        plt.colorbar(label='Speed (km/h)')
        plt.xlabel('Time (seconds)', fontsize=12)
        plt.ylabel('Speed (km/h)', fontsize=12)
        plt.title('Vehicle Speed Timeline', fontsize=14, fontweight='bold')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(output_file, dpi=300)
        print(f"Speed timeline plot saved to {output_file}")
        plt.close()

    def export_to_json(self, output_file='speed_data.json'):
        """
        Export speed records to JSON format
        """
        data = {
            'report_date': datetime.now().isoformat(),
            'total_vehicles': len(self.speed_records),
            'vehicles': []
        }

        for record in self.speed_records:
            data['vehicles'].append({
                'vehicle_id': record['vehicle_id'],
                'speed_kmh': round(record['speed'], 2),
                'timestamp': record['timestamp'].isoformat(),
                'violation': record['speed'] > 60
            })

        with open(output_file, 'w') as f:
            json.dump(data, f, indent=4)

        print(f"Speed data exported to {output_file}")


class ConfigManager:
    """
    Manage configuration settings
    """

    @staticmethod
    def save_config(config_dict, filename='config.json'):
        """
        Save configuration to JSON file
        """
        with open(filename, 'w') as f:
            json.dump(config_dict, f, indent=4)
        print(f"Configuration saved to {filename}")

    @staticmethod
    def load_config(filename='config.json'):
        """
        Load configuration from JSON file
        """
        try:
            with open(filename, 'r') as f:
                config = json.load(f)
            print(f"Configuration loaded from {filename}")
            return config
        except FileNotFoundError:
            print(f"Configuration file {filename} not found")
            return None


def create_default_config():
    """
    Create default configuration file
    """
    config = {
        'video_path': 'input_video.mp4',
        'pixel_to_meter_ratio': 0.1,
        'roi_y1': 200,
        'roi_y2': 400,
        'speed_limit_kmh': 60,
        'min_contour_area': 500,
        'max_contour_area': 50000,
        'tracking_distance_threshold': 100,
        'vehicle_timeout_frames': 30,
        'bg_subtractor_history': 500,
        'bg_subtractor_threshold': 20,
        'gaussian_kernel_size': 5,
        'morphology_kernel_size': 5
    }

    ConfigManager.save_config(config)
    return config


if __name__ == "_main_":
    print("Vehicle Speed Detection - Utility Modules")
    print("="*50)
    print("\nAvailable utilities:")
    print("1. ROI Calibrator - Interactive ROI selection")
    print("2. Speed Analyzer - Generate reports and visualizations")
    print("3. Config Manager - Manage configuration settings")
    print("\nImport these modules in your main script to use them.")