import pytest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from sonar_lib.sonar_lib import (
    analyze, generate_data, contact_type_to_string,
    Contact, ContactType)

@pytest.fixture
def test_generate_data_shapes():
    data, angles = generate_data(360, 5)
    assert len(data) == 360
    assert len(angles) == 360

def test_analyze_detects_contacts():
    data, angles = generate_data(360, 3)
    contacts = analyze(data, angles)
    assert isinstance(contacts, list)
    assert all(isinstance(c, Contact) for c in contacts)
    assert len(contacts) > 0

def test_contact_type_to_string():
    assert contact_type_to_string(ContactType.ROCK) == "Rock/Structure"
    assert contact_type_to_string(ContactType.VESSEL) == "Vessel"
    assert contact_type_to_string(ContactType.MARINE_LIFE) == "Marine Life"
    assert contact_type_to_string(ContactType.UNKNOWN) == "Unknown"
    assert contact_type_to_string(999) == "Invalid"

def test_analyze_no_contacts_detected():
    data = [1.0] * 360  # All values below noise threshold
    angles = [i for i in range(360)]
    contacts = analyze(data, angles)
    assert isinstance(contacts, list)
    assert len(contacts) == 0

def test_analyze_max_contacts_limit():
    data, angles = generate_data(360, 50)  # Try to generate more contacts than MAX_CONTACTS
    contacts = analyze(data, angles, max_contacts=5)
    assert len(contacts) <= 5

def test_contact_fields_types():
    data, angles = generate_data(360, 1)
    contacts = analyze(data, angles)
    for c in contacts:
        assert isinstance(c.distance, float)
        assert isinstance(c.size, float)
        assert isinstance(c.bearing, float)
        assert isinstance(c.confidence, float)
        assert isinstance(c.type, int)

def test_generate_data_contact_strength_range():
    data, angles = generate_data(360, 2)
    assert all(0.0 <= d <= 100.0 for d in data)
    assert all(0.0 <= a < 360.0 for a in angles)

def test_config_fallback_and_loading():
    from sonar_lib import sonar_lib

    # These should match your config.ini or the defaults in sonar_lib.py
    assert isinstance(sonar_lib.MAX_SIGNALS, int)
    assert isinstance(sonar_lib.MAX_CONTACTS, int)
    assert isinstance(sonar_lib.g_noise_threshold, int)
    assert isinstance(sonar_lib.g_min_contact_size, int)
    assert isinstance(sonar_lib.g_distance_factor, float)

    # Check that values are within expected ranges
    assert 1 <= sonar_lib.MAX_SIGNALS <= 10000
    assert 1 <= sonar_lib.MAX_CONTACTS <= 1000
    assert 0 <= sonar_lib.g_noise_threshold <= 100
    assert 1 <= sonar_lib.g_min_contact_size <= 100
    assert 0.1 <= sonar_lib.g_distance_factor <= 100.0

def test_analyze_invalid_data_types():
    # Non-numeric data
    with pytest.raises(ValueError):
        analyze(["a", "b", "c"], [0, 1, 2])

def test_analyze_mismatched_lengths():
    # Mismatched lengths
    with pytest.raises(ValueError):
        analyze([1.0, 2.0, 3.0], [0.0, 1.0])

def test_analyze_negative_ping_data():
    # Negative ping_data value
    with pytest.raises(ValueError):
        analyze([-1.0, 2.0, 3.0], [0.0, 1.0, 2.0])

def test_analyze_invalid_bearing_angles():
    # Out-of-range bearing angle
    with pytest.raises(ValueError):
        analyze([1.0, 2.0, 3.0], [0.0, 1.0, 400.0])