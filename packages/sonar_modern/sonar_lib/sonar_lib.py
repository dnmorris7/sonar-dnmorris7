import logging
import random
from .contact_type import ContactType
from dataclasses import dataclass
from typing import List

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

# Constants
MAX_SIGNALS = 1000
MAX_CONTACTS = 20

CONTACT_TYPE_UNKNOWN = 0
CONTACT_TYPE_ROCK = 1
CONTACT_TYPE_VESSEL = 2
CONTACT_TYPE_MARINE_LIFE = 3

@dataclass
class Contact:
    distance: float      # meters
    size: float          # estimated size in meters
    bearing: float       # degrees (0-359)
    confidence: float    # 0.0 to 1.0
    type: ContactType            # 0=unknown, 1=rock, 2=vessel, 3=marine life


# Global configuration variables
g_noise_threshold = 15
g_min_contact_size = 3
g_distance_factor = 10.0
g_last_max_confidence = 0.0

def analyze(
    ping_data: List[float],
    bearing_angles: List[float],
    max_contacts: int = MAX_CONTACTS
) -> List[Contact]:
    """
    Analyze ping data and return a list of detected contacts.
    """
    global g_last_max_confidence
    data_points = len(ping_data)
    filtered_data = [0.0] * data_points
    contacts: List[Contact] = []

    logging.debug(f"Starting analysis with {data_points} data points.")

    # Simple noise filtering with 3-point moving average
    for i in range(data_points):
        if 0 < i < data_points - 1:
            filtered_data[i] = (ping_data[i - 1] + ping_data[i] + ping_data[i + 1]) / 3.0
        else:
            filtered_data[i] = ping_data[i]

    # Reset confidence tracker
    g_last_max_confidence = 0.0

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
                    contact_type = CONTACT_TYPE_ROCK
                elif signature_width > 10:
                    contact_type = CONTACT_TYPE_VESSEL
                elif peak_strength < 40.0 and signature_width < 5:
                    contact_type = CONTACT_TYPE_MARINE_LIFE
                else:
                    contact_type = CONTACT_TYPE_UNKNOWN

                logging.info(
                    f"Detected contact: type={contact_type_to_string(contact_type)}, "
                    f"distance={distance:.2f}, size={size:.2f}, bearing={bearing:.2f}, confidence={confidence:.2f}"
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

def contact_type_to_string(type_: int) -> str:
    if type_ == ContactType.CONTACT_TYPE_UNKNOWN:
        return "Unknown"
    elif type_ == ContactType.CONTACT_TYPE_ROCK:
        return "Rock/Structure"
    elif type_ == ContactType.CONTACT_TYPE_VESSEL:
        return "Vessel"
    elif type_ == ContactType.MARINE_LIFE:
        return "Marine Life"
    else:
        logging.error(f"Invalid contact type: {type_}")
        return "Invalid"