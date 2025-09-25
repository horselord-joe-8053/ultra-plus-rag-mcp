#!/usr/bin/env python3
"""
Dynamic pytest configuration that automatically detects and uses the active profile.

This conftest.py file replaces the static pytest.ini configuration and provides
dynamic test discovery based on the active profile set in config/settings.py.

Features:
- Automatically detects active profile from config/settings.py
- Sets test directory based on active profile
- Adds profile-specific markers to all tests
- Provides profile information to test fixtures
- Handles import path configuration for profile-based tests
"""

import pytest
import sys
from pathlib import Path
from typing import Dict, Any

# Add config directory to Python path for imports
config_path = Path(__file__).parent / "config"
sys.path.insert(0, str(config_path))

def pytest_configure(config):
    """
    Configure pytest based on the active profile.
    
    This function is called by pytest during initialization and:
    1. Reads the active profile from config/settings.py
    2. Sets the test directory to the profile's test directory
    3. Adds profile-specific markers
    4. Configures test discovery paths
    """
    try:
        # Ensure app startup doesn't hit external providers during tests
        import os
        os.environ["SKIP_STARTUP_INIT"] = "1"

        # Import profile configuration
        from config.settings import PROFILE
        from config.profiles.profile_factory import ProfileFactory
        
        print(f"\n🔧 Pytest Configuration")
        print(f"📋 Active Profile: {PROFILE}")
        
        # Get profile instance
        profile = ProfileFactory.create_profile(PROFILE)
        
        # Get test directory from profile
        test_dir = profile.get_test_directory()
        test_data_path = profile.get_test_data_path()
        
        # Set test directory for pytest
        config.option.testpaths = [test_dir]
        
        # Add profile-specific markers
        config.addinivalue_line(
            "markers", f"{PROFILE}_profile: marks tests for {PROFILE.upper()} profile"
        )
        
        # Add general profile markers
        config.addinivalue_line(
            "markers", "profile_test: marks tests that use profile-specific data"
        )
        # Register optional markers used to gate slow/external smoke tests
        config.addinivalue_line(
            "markers", "slow: marks tests as slow (not run by default)"
        )
        config.addinivalue_line(
            "markers", "external: marks tests that hit external services/APIs"
        )
        
        print(f"📁 Test Directory: {test_dir}")
        print(f"📊 Test Data Path: {test_data_path}")
        print(f"🏷️  Profile Marker: {PROFILE}_profile")
        
        # Store profile info in config for use in fixtures
        config._profile_info = {
            'name': PROFILE,
            'test_directory': test_dir,
            'test_data_path': test_data_path,
            'profile_instance': profile
        }
        
        print(f"✅ Pytest configured successfully for {PROFILE} profile\n")
        
    except ImportError as e:
        print(f"⚠️  Warning: Could not load profile configuration: {e}")
        print("📁 Using default test directory: tests/")
        print("🔧 Make sure config/settings.py exists and PROFILE is set correctly\n")
        
        # Fallback to default configuration
        config.option.testpaths = ["tests"]
        config._profile_info = {
            'name': 'default',
            'test_directory': 'tests',
            'test_data_path': 'tests/data',
            'profile_instance': None
        }
    except Exception as e:
        print(f"❌ Error configuring pytest: {e}")
        print("📁 Falling back to default test directory: tests/\n")
        config.option.testpaths = ["tests"]


def pytest_collection_modifyitems(config, items):
    """
    Modify collected test items to add profile-specific markers and filter by profile.
    
    This function is called after test collection and adds the appropriate
    profile marker to all collected tests, and filters out tests not in the active profile.
    """
    if hasattr(config, '_profile_info'):
        profile_name = config._profile_info['name']
        expected_test_dir = config._profile_info['test_directory']
        
        # Filter items to only include tests from the active profile's test directory
        filtered_items = []
        for item in items:
            # Check if the test is in the expected test directory
            test_path = str(Path(item.fspath))
            if expected_test_dir in test_path:
                item.add_marker(pytest.mark.profile_test)
                item.add_marker(getattr(pytest.mark, f"{profile_name}_profile"))
                filtered_items.append(item)
        
        # Replace the items list with filtered items
        items[:] = filtered_items


@pytest.fixture(scope="session")
def profile_info(config) -> Dict[str, Any]:
    """
    Provide profile information to tests.
    
    This fixture makes profile configuration available to all tests,
    allowing them to access profile-specific settings and data paths.
    
    Returns:
        Dict containing profile information including:
        - name: Profile name (e.g., 'br', 'default')
        - test_directory: Path to profile's test directory
        - test_data_path: Path to profile's test data
        - profile_instance: The profile instance for advanced usage
    """
    if hasattr(config, '_profile_info'):
        return config._profile_info
    else:
        return {
            'name': 'default',
            'test_directory': 'tests',
            'test_data_path': 'tests/data',
            'profile_instance': None
        }


@pytest.fixture(scope="session")
def active_profile(config):
    """
    Provide the active profile instance to tests.
    
    This fixture gives tests direct access to the profile instance,
    allowing them to use profile-specific methods and configurations.
    """
    if hasattr(config, '_profile_info'):
        return config._profile_info.get('profile_instance')
    return None


@pytest.fixture(scope="session")
def test_data_path(profile_info) -> str:
    """
    Provide the test data path for the active profile.
    
    This fixture gives tests easy access to the profile's test data directory.
    """
    return profile_info['test_data_path']


def pytest_report_header(config):
    """
    Add profile information to pytest report header.
    
    This function adds profile information to the pytest output,
    making it clear which profile is being used for testing.
    """
    if hasattr(config, '_profile_info'):
        profile_name = config._profile_info['name']
        test_dir = config._profile_info['test_directory']
        return [
            f"Profile: {profile_name.upper()}",
            f"Test Directory: {test_dir}",
            f"Profile-based testing enabled"
        ]
    return ["Profile: DEFAULT", "Profile-based testing disabled"]


# Configure logging for tests
import logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
