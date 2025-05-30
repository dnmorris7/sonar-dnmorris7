import logging
import random
from .contact_type import ContactType
from dataclasses import dataclass
from typing import List
import configparser
import os
import numpy as np

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
# Load configuration from config.ini if it exists, otherwise use defaults. 
try:
    _config = configparser.ConfigParser()
    _config_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'config.ini')
    _config.read(_config_path)
except configparser.MissingSectionHeaderError as e:
    logging.warning(f"Config file error: {e}. Using default configuration values.")
    _config['SETTING'] = {}  # Ensure we have a section to avoid further errors


def get_config_int(key, default):
    try:
        return int(_config['SETTING'].get(key, default))
    except (ValueError, KeyError):
        return default
    
def get_config_float(key, default):
    try:
        return float(_config['SETTING'].get(key, default))
    except (ValueError, KeyError):
        return default
# Constants
MAX_SIGNALS = get_config_int('MAX_SIGNALS', 1000)
MAX_CONTACTS = get_config_int('MAX_CONTACTS', 20)



@dataclass
class Contact:
    distance: float      # meters
    size: float          # estimated size in meters
    bearing: float       # degrees (0-359)
    confidence: float    # 0.0 to 1.0
    type: ContactType            # 0=unknown, 1=rock, 2=vessel, 3=marine life


# Global configuration variables
g_noise_threshold = get_config_int('NOISE_THRESHOLD', 15)
g_min_contact_size = get_config_int('MIN_CONTACT_SIZE', 3)
g_distance_factor = get_config_float('DISTANCE_FACTOR', 10.0)
g_last_max_confidence = 0.0

def analyze(
    ping_data: List[float],
    bearing_angles: List[float],
    max_contacts: int = MAX_CONTACTS
) -> List[Contact]:
    
    """
    Data Validation - Raise a ValueError if the input data is invalid.
    """

 # Data validation for numeric types and lengths
    if not isinstance(ping_data, (list, np.ndarray)):
        raise ValueError("ping_data must be a list or numpy array of floats.")
    if not isinstance(bearing_angles, (list, np.ndarray)):
        raise ValueError("bearing_angles must be a list or numpy array of floats.")
    if len(ping_data) != len(bearing_angles):
        raise ValueError("ping_data and bearing_angles must have the same length.")
    if any(not isinstance(x, (int, float)) for x in ping_data):
        raise ValueError("All elements in ping_data must be numbers.")
    if any(not isinstance(x, (int, float)) for x in bearing_angles):
        raise ValueError("All elements in bearing_angles must be numbers.")

    #Value range checks
    if any(x < 0 for x in ping_data):
        raise ValueError("ping_data values must be non-negative.")
    if any(not (0 <= x < 360) for x in bearing_angles):
        raise ValueError("bearing_angles must be in [0, 360).")



    """
    Analyze ping data and return a list of detected contacts.
    """
    global g_last_max_confidence
    data_points = len(ping_data)
    contacts: List[Contact] = []

     # Use NumPy for efficient moving average filtering
    ping_data_np = np.array(ping_data)
    # 3-point moving average, 'same' mode keeps array size
    filtered_data = np.convolve(ping_data_np, np.ones(3)/3, mode='same')



    
    logging.debug(f"Starting analysis with {data_points} data points.")

    # Simple noise filtering with 3-point moving average
    for i in range(data_points):
        if 0 < i < data_points - 1:
            filtered_data[i] = (ping_data[i - 1] + ping_data[i] + ping_data[i + 1]) / 3.0
        else:
            filtered_data[i] = ping_data[i]

    # Reset confidence tracker
    # g_last_max_confidence = 0.0

    i = 0
    while i < data_points:
        if filtered_data[i] > g_noise_threshold:
            start_idx = i
            while i < data_points and filtered_data[i] > g_noise_threshold:
                i += 1
            end_idx = i - 1
            signature_width = end_idx - start_idx + 1

            if signature_width >= g_min_contact_size and len(contacts) < max_contacts:
                peak_strength = 0.0
                peak_idx = 0
                total_strength = 0.0

                for j in range(start_idx, end_idx + 1):
                    total_strength += filtered_data[j]
                    if filtered_data[j] > peak_strength:
                        peak_strength = filtered_data[j]
                        peak_idx = j

                distance = (100.0 - peak_strength) * g_distance_factor
                size = signature_width * 2.0
                bearing = bearing_angles[peak_idx]
                confidence = peak_strength / 100.0

                if confidence > g_last_max_confidence:
                    g_last_max_confidence = confidence

                
                # Type classification
                if peak_strength > 80.0:
                    contact_type = ContactType.ROCK
                elif signature_width > 10:
                    contact_type = ContactType.VESSEL
                elif peak_strength < 40.0 and signature_width < 5:
                    contact_type = ContactType.MARINE_LIFE
                else:
                    contact_type = ContactType.UNKNOWN

                logging.info(
                    f"Detected contact: type={contact_type_to_string(contact_type)}, "
                    f"distance={distance:.2f}, size={size:.2f}, bearing={bearing:.2f}, confidence={confidence:.2f}, highest_confidence_to_point={g_last_max_confidence:.2f}"
                )

                contacts.append(Contact(
                    distance=distance,
                    size=size,
                    bearing=bearing,
                    confidence=confidence,
                    type=contact_type
                ))
        else:
            i += 1

    logging.info(f"Total contacts detected: {len(contacts)}")
    return contacts

# This function is a stub for loading real sonar data, likely left for subclasses to connect
# to a streaming API from the submarine's actual sensors. The details of which will depend on the 
# specific hardware and software environment of the submarine model in which this library is used.
def load_sonar_data(filepath: str) -> (List[float], List[float]):
    """
    Load real sonar data and bearing angles from a file or device.
    Replace this stub with actual implementation.
    """
    # Example: read from CSV, device, etc.
    raise NotImplementedError("Implement data loading from your real sonar source.")

# This is for generating synthetic sonar data for testing purposes only
def generate_data(
    data_points: int,
    num_contacts: int
) -> (List[float], List[float]):
    """
    Generate synthetic sonar data and corresponding bearing angles.
    """
    output_data = [0.0] * data_points
    output_angles = [0.0] * data_points

    # Initialize with background noise
    for i in range(data_points):
        output_data[i] = 5.0 + random.randint(0, 5)  # 5-10
        output_angles[i] = (360.0 * i) / data_points

    if num_contacts > 10:
        logging.warning(f"num_contacts ({num_contacts}) > 10, limiting to 10.")
        num_contacts = 10

    for _ in range(num_contacts):
        contact_center = random.randint(0, data_points - 1)
        contact_width = 3 + random.randint(0, 7)  # 3-10
        contact_strength = 40.0 + random.randint(0, 59)  # 40-99

        for j in range(-contact_width // 2, contact_width // 2 + 1):
            idx = (contact_center + j) % data_points
            falloff = 1.0 - (j * j) / float(contact_width * contact_width)
            output_data[idx] = contact_strength * falloff

    logging.debug(f"Generated data with {num_contacts} contacts.")
    return output_data, output_angles

def contact_type_to_string(type_: ContactType) -> str:
    if type_ == ContactType.UNKNOWN:
        return "Unknown"
    elif type_ == ContactType.ROCK:
        return "Rock/Structure"
    elif type_ == ContactType.VESSEL:
        return "Vessel"
    elif type_ == ContactType.MARINE_LIFE:
        return "Marine Life"
    else:
        logging.error(f"Invalid contact type: {type_}")
        return "Invalid"