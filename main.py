"""
Complete Example: Vehicle Speed Detection System
This script demonstrates the full workflow from calibration to analysis
Updated with display scaling support
"""

import cv2
import sys
from pathlib import Path

from vehicle_speed_detector import VehicleSpeedDetector
from vehicle_speed_utils import ConfigManager, ROICalibrator, SpeedAnalyzer, create_default_config


def get_video_resolution(video_path):
    """
    Get video resolution to recommend display settings
    """
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        return None, None

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    cap.release()

    return width, height


def recommend_display_width(video_width):
    """
    Recommend display width based on video resolution
    """
    if video_width > 1920:
        return 1280  # 4K video -> display at 1280
    elif video_width > 1280:
        return 1280  # 1080p -> display at 1280
    else:
        return video_width  # Smaller videos -> original size


def setup_and_calibrate(video_path):
    """
    Interactive setup and calibration process
    """
    print("\n" + "="*60)
    print("VEHICLE SPEED DETECTION SYSTEM - SETUP")
    print("="*60)

    # Check if video exists
    if not Path(video_path).exists():
        print(f"Error: Video file '{video_path}' not found!")
        return None

    # Get video resolution
    width, height = get_video_resolution(video_path)
    if width and height:
        print(f"\nVideo Resolution: {width}×{height}")
        recommended_display = recommend_display_width(width)
        print(f"Recommended Display Width: {recommended_display}")
    else:
        recommended_display = 1280

    print("\nStep 1: ROI Calibration")
    print("-" * 40)
    calibrator = ROICalibrator(video_path, display_width=recommended_display)
    roi_y1, roi_y2 = calibrator.select_roi()

    if roi_y1 is None or roi_y2 is None:
        print("ROI calibration cancelled or failed")
        return None

    print("\nStep 2: Pixel-to-Meter Calibration")
    print("-" * 40)
    print("Enter the known distance in meters (default: 10):")
    try:
        known_distance = float(input("Distance (m): ") or "10")
    except ValueError:
        known_distance = 10
        print(f"Using default: {known_distance} meters")

    pixel_to_meter_ratio = calibrator.calibrate_pixel_to_meter(known_distance)

    if pixel_to_meter_ratio is None:
        print("Calibration cancelled or failed")
        return None

    # Get display width preference
    print("\nStep 3: Display Settings")
    print("-" * 40)
    if width:
        print(f"Video width: {width} pixels")
        print(f"Recommended display width: {recommended_display} pixels")
        display_input = input(f"Enter display width (default: {recommended_display}): ").strip()
        try:
            display_width = int(display_input) if display_input else recommended_display
        except ValueError:
            display_width = recommended_display
    else:
        display_width = 1280

    # Create configuration
    config = {
        'video_path': video_path,
        'pixel_to_meter_ratio': pixel_to_meter_ratio,
        'roi_y1': roi_y1,
        'roi_y2': roi_y2,
        'display_width': display_width,
        'speed_limit_kmh': 60,
        'min_contour_area': 500,
        'max_contour_area': 50000,
        'tracking_distance_threshold': 100,
        'vehicle_timeout_frames': 30
    }

    # Save configuration
    ConfigManager.save_config(config, 'config.json')

    print("\n" + "="*60)
    print("CALIBRATION COMPLETE!")
    print("="*60)
    print(f"ROI Top: {roi_y1}")
    print(f"ROI Bottom: {roi_y2}")
    print(f"Pixel-to-Meter Ratio: {pixel_to_meter_ratio:.6f}")
    print(f"Display Width: {display_width}")
    print("Configuration saved to 'config.json'")
    print("="*60 + "\n")

    return config


def run_detection_with_config(config, show_display=True):
    """
    Run vehicle detection using configuration
    """
    print("\n" + "="*60)
    print("STARTING VEHICLE DETECTION")
    print("="*60)

    # Get display width from config or use default
    display_width = config.get('display_width', 1280)

    # Create detector
    detector = VehicleSpeedDetector(
        video_path=config['video_path'],
        pixel_to_meter_ratio=config['pixel_to_meter_ratio'],
        roi_y1=config['roi_y1'],
        roi_y2=config['roi_y2'],
        display_width=display_width  # NEW: Pass display width
    )

    # Run detection
    print("\nProcessing video...")
    if show_display:
        print("Press 'q' to stop processing early")
    detector.run(display=show_display, save_output=True)

    return detector.speed_records


def generate_analysis(speed_records):
    """
    Generate analysis and reports
    """
    if not speed_records:
        print("\nNo vehicles detected. Cannot generate analysis.")
        return

    print("\n" + "="*60)
    print("GENERATING ANALYSIS")
    print("="*60)

    analyzer = SpeedAnalyzer(speed_records)

    # Generate text report
    print("\nGenerating text report...")
    analyzer.generate_report('output/speed_report.txt')

    # Generate visualizations
    print("Generating speed distribution plot...")
    analyzer.plot_speed_distribution('output/speed_distribution.png')

    print("Generating speed timeline plot...")
    analyzer.plot_speed_timeline('output/speed_timeline.png')

    # Export to JSON
    print("Exporting data to JSON...")
    analyzer.export_to_json('output/speed_data.json')

    print("\n" + "="*60)
    print("ANALYSIS COMPLETE!")
    print("="*60)
    print("Check the 'output' folder for:")
    print("  - speed_report.txt")
    print("  - speed_distribution.png")
    print("  - speed_timeline.png")
    print("  - speed_data.json")
    print("  - output_video.mp4")
    print("="*60 + "\n")


def main():
    """
    Main execution flow
    """
    print("\n" + "="*70)
    print(" REAL-TIME VEHICLE DETECTION AND SPEED ESTIMATION SYSTEM")
    print(" Based on Background Subtraction and Image Processing")
    print("="*70)

    # Menu
    print("\nSelect an option:")
    print("1. New setup (calibrate and run)")
    print("2. Use existing configuration")
    print("3. Calibrate only (save config)")
    print("4. Quick test with default settings")

    choice = input("\nEnter choice (1-4): ").strip()

    # Get video path
    video_path = input("Enter video file path (default: speed_source.mp4): ").strip()
    if not video_path:
        video_path = "speed-source_new.mp4"

    config = None

    if choice == '1':
        # New setup - calibrate and run
        config = setup_and_calibrate(video_path)
        if config:
            speed_records = run_detection_with_config(config)
            generate_analysis(speed_records)

    elif choice == '2':
        # Use existing configuration
        config = ConfigManager.load_config('config.json')
        if config:
            config['video_path'] = video_path  # Update video path

            # Show current settings
            print("\nCurrent Configuration:")
            print(f"  ROI: Y={config['roi_y1']} to Y={config['roi_y2']}")
            print(f"  Pixel-to-Meter Ratio: {config['pixel_to_meter_ratio']}")
            print(f"  Display Width: {config.get('display_width', 1280)}")

            # Option to adjust display width
            width, height = get_video_resolution(video_path)
            if width:
                print(f"\nNew video resolution: {width}×{height}")
                adjust = input("Adjust display width? (y/n, default: n): ").strip().lower()
                if adjust == 'y':
                    recommended = recommend_display_width(width)
                    new_display = input(f"Enter display width (recommended: {recommended}): ").strip()
                    try:
                        config['display_width'] = int(new_display) if new_display else recommended
                    except ValueError:
                        config['display_width'] = recommended

            speed_records = run_detection_with_config(config)
            generate_analysis(speed_records)
        else:
            print("No configuration found. Please run calibration first.")

    elif choice == '3':
        # Calibrate only
        config = setup_and_calibrate(video_path)
        if config:
            print("Calibration complete. Configuration saved.")

    elif choice == '4':
        # Quick test with defaults
        print("\nUsing default settings...")
        config = create_default_config()
        config['video_path'] = video_path

        # Add display width based on video
        width, height = get_video_resolution(video_path)
        if width:
            config['display_width'] = recommend_display_width(width)
            print(f"Video Resolution: {width}×{height}")
            print(f"Display Width: {config['display_width']}")
        else:
            config['display_width'] = 1280

        speed_records = run_detection_with_config(config)
        generate_analysis(speed_records)

    else:
        print("Invalid choice. Exiting.")
        return

    print("\nProgram completed successfully!")


def batch_process_videos(video_list, config_file='config.json'):
    """
    Process multiple videos using the same configuration
    """
    print("\n" + "="*60)
    print("BATCH PROCESSING MODE")
    print("="*60)

    config = ConfigManager.load_config(config_file)
    if not config:
        print("Error: Configuration file not found!")
        return

    all_results = []

    for i, video_path in enumerate(video_list, 1):
        print(f"\n[{i}/{len(video_list)}] Processing: {video_path}")
        print("-" * 60)

        if not Path(video_path).exists():
            print(f"Warning: Video not found, skipping...")
            continue

        config['video_path'] = video_path

        # Adjust display width for each video
        width, height = get_video_resolution(video_path)
        if width:
            config['display_width'] = recommend_display_width(width)
            print(f"Video Resolution: {width}×{height}")
            print(f"Display Width: {config['display_width']}")

        try:
            detector = VehicleSpeedDetector(
                video_path=config['video_path'],
                pixel_to_meter_ratio=config['pixel_to_meter_ratio'],
                roi_y1=config['roi_y1'],
                roi_y2=config['roi_y2'],
                display_width=config.get('display_width', 1280)  # NEW: Add display width
            )

            # Process without display in batch mode
            detector.run(display=False, save_output=True)

            all_results.append({
                'video': video_path,
                'records': detector.speed_records
            })

            # Generate analysis for this video
            video_name = Path(video_path).stem
            analyzer = SpeedAnalyzer(detector.speed_records)
            analyzer.generate_report(f'output/{video_name}_report.txt')
            analyzer.export_to_json(f'output/{video_name}_data.json')

        except Exception as e:
            print(f"Error processing {video_path}: {e}")
            continue

    print("\n" + "="*60)
    print("BATCH PROCESSING COMPLETE")
    print("="*60)
    print(f"Processed {len(all_results)} videos successfully")


def interactive_video_check():
    """
    Interactive tool to check video properties before processing
    """
    print("\n" + "="*60)
    print("VIDEO INFORMATION CHECKER")
    print("="*60)

    video_path = input("\nEnter video file path: ").strip()

    if not Path(video_path).exists():
        print(f"Error: Video file '{video_path}' not found!")
        return

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print("Error: Cannot open video file!")
        return

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = frame_count / fps if fps > 0 else 0

    # Read first frame
    ret, frame = cap.read()
    cap.release()

    if ret:
        cv2.imwrite('video_preview.jpg', frame)

    print("\nVideo Information:")
    print("-" * 60)
    print(f"Resolution: {width}×{height}")
    print(f"FPS: {fps}")
    print(f"Duration: {duration:.1f} seconds ({duration/60:.1f} minutes)")
    print(f"Total Frames: {frame_count:,}")

    # Recommendations
    recommended_display = recommend_display_width(width)
    print("\nRecommendations:")
    print("-" * 60)
    print(f"Display Width: {recommended_display} pixels")
    print(f"ROI Top (suggested): {int(height * 0.35)}")
    print(f"ROI Bottom (suggested): {int(height * 0.65)}")

    if ret:
        print("\nFirst frame saved as 'video_preview.jpg'")

    print("="*60 + "\n")


if __name__ == "__main__":
    import sys

    # Check for command line arguments
    if len(sys.argv) > 1:
        if sys.argv[1] == '--check':
            # Video check mode
            interactive_video_check()
        elif sys.argv[1] == '--batch':
            # Batch processing mode
            if len(sys.argv) > 2:
                video_list = sys.argv[2:]
                batch_process_videos(video_list)
            else:
                print("Usage: python main.py --batch video1.mp4 video2.mp4 ...")
        else:
            print("Unknown argument. Use:")
            print("  python main.py              # Interactive mode")
            print("  python main.py --check      # Check video info")
            print("  python main.py --batch <videos...>  # Batch processing")
    else:
        # Single video processing (interactive mode)
        main()

    # Examples:
    # python main.py
    # python main.py --check
    # python main.py --batch video1.mp4 video2.mp4 video3.mp4