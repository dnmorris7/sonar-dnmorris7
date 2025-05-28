import pytest
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from sonar_lib.sonar_lib import (
    analyze, generate_data, contact_type_to_string,
    Contact, CONTACT_TYPE_ROCK, CONTACT_TYPE_VESSEL, CONTACT_TYPE_MARINE_LIFE, CONTACT_TYPE_UNKNOWN
)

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
    assert contact_type_to_string(CONTACT_TYPE_ROCK) == "Rock/Structure"
    assert contact_type_to_string(CONTACT_TYPE_VESSEL) == "Vessel"
    assert contact_type_to_string(CONTACT_TYPE_MARINE_LIFE) == "Marine Life"
    assert contact_type_to_string(CONTACT_TYPE_UNKNOWN) == "Unknown"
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