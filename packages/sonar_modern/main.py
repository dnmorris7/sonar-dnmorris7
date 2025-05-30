import logging
import os
from sonar_lib.sonar_lib import (
    MAX_SIGNALS, MAX_CONTACTS, g_noise_threshold,g_min_contact_size, g_last_max_confidence,g_distance_factor,
    generate_data, analyze, contact_type_to_string
)

def main():
    os.makedirs("logs", exist_ok=True)  # Ensure the logs directory exists

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        filename="logs/sonar.log",  # Log file path
        filemode="w",           # Overwrite log file each run; use "a" to append
        force=True,  # Ensure the log file is created even if it already exists
        encoding="utf-8"  # Ensure proper encoding for log file
    
    )

    
    # ASCII Art Banner
    ascii_art = r"""
   _____  ____  _   _    _    ____  
  / ____|/ __ \| \ | |  / \  |  _ \ 
 | (___ | |  | |  \| | / _ \ | |_) |
  \___ \| |  | | . ` |/ ___ \|  _ < 
  ____) | |__| | |\  /_/   \_\ |_) |
 |_____/ \____/|_| \_(_)     (_)____/ 
    SONAR Library
    """
    print(ascii_art)
    print("Configuration:")
    print(f"  MAX_SIGNALS      = {MAX_SIGNALS}")
    print(f"  MAX_CONTACTS     = {MAX_CONTACTS}")
    print(f"  NOISE_THRESHOLD  = {g_noise_threshold}")
    print(f"  MIN_CONTACT_SIZE = {g_min_contact_size}")
    print(f"  DISTANCE_FACTOR  = {g_distance_factor}")
    print("-" * 40)
    num_data_points = 360  # One per degree
    data, bearing_angles = generate_data(num_data_points, 200)
    contacts = analyze(data, bearing_angles, MAX_CONTACTS)

    #in our original code, we were calling the global variable of g_max confidence. 
    # This was creating false returns. We want, out of our list of contacts, to return the highest confidence,
    # so we'll need a local variable for that.
    max_confidence = max((c.confidence for c in contacts), default=0.0)
  

    logging.info(f"Detected {len(contacts)} contacts:")
    logging.info("--------------------------------------------")
    logging.info("  Distance (m) | Bearing | Size (m) | Type")
    logging.info("--------------------------------------------")
    for idx, contact in enumerate(contacts, 1):
        logging.info(
            f"{idx:3d}: {contact.distance:7.1f} m | {contact.bearing:7.1f}° | "
            f"{contact.size:7.1f} m | {contact_type_to_string(contact.type)} "
            f"({contact.confidence * 100:.0f}%))"      
        )
    logging.info(f"Highest confidence detection: {max_confidence * 100:.0f}%")

if __name__ == "__main__":
    main()