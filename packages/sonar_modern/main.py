from sonar_lib.sonar_lib import (
    MAX_SIGNALS, MAX_CONTACTS, g_last_max_confidence,
    generate_data, analyze, contact_type_to_string
)

def main():
    num_data_points = 360  # One per degree
    data, bearing_angles = generate_data(num_data_points, 5)
    contacts = analyze(data, bearing_angles, MAX_CONTACTS)

    print(f"Detected {len(contacts)} contacts:")
    print("--------------------------------------------")
    print("  Distance (m) | Bearing | Size (m) | Type")
    print("--------------------------------------------")
    for idx, contact in enumerate(contacts, 1):
        print(f"{idx:3d}: {contact.distance:7.1f} m | {contact.bearing:7.1f}° | "
              f"{contact.size:7.1f} m | {contact_type_to_string(contact.type)} "
              f"({contact.confidence * 100:.0f}%)")
    print(f"\nHighest confidence detection: {g_last_max_confidence * 100:.0f}%")

if __name__ == "__main__":
    main()
