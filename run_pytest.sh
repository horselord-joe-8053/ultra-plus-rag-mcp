#!/bin/bash

# =============================================================================
# run_pytest.sh - Profile-Aware Test Runner
# =============================================================================
#
# This script runs pytest with automatic profile detection and configuration.
# It reads the active profile from config/settings.py and runs tests from the
# corresponding profile directory.
#
# Features:
# - Automatically detects active profile (br, default, etc.)
# - Runs tests from profile-specific test directory
# - Provides clear output about which profile is being tested
# - Supports all standard pytest options and flags
# - Handles profile switching seamlessly
#
# Usage:
#   ./run_pytest.sh                    # Run all tests for active profile
#   ./run_pytest.sh -v                 # Run with verbose output
#   ./run_pytest.sh -k "test_api"      # Run specific tests
#   ./run_pytest.sh --tb=short         # Run with short traceback
#   ./run_pytest.sh -m "not slow"      # Skip slow tests
#   ./run_pytest.sh --help             # Show pytest help
#
# =============================================================================

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Function to print colored output
print_header() {
    echo -e "${PURPLE}==============================================================================${NC}"
    echo -e "${PURPLE}$1${NC}"
    echo -e "${PURPLE}==============================================================================${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Function to extract profile from settings.py
get_active_profile() {
    local settings_file="config/settings.py"
    
    if [[ ! -f "$settings_file" ]]; then
        print_error "Settings file not found: $settings_file"
        print_info "Make sure you're running this script from the project root directory"
        exit 1
    fi
    
    # Extract PROFILE value from settings.py (handles comments after the value)
    local profile=$(grep '^PROFILE = ' "$settings_file" | sed 's/.*PROFILE = "\([^"]*\)".*/\1/')
    
    if [[ -z "$profile" ]]; then
        print_warning "Could not detect profile from settings.py, using 'br' as default"
        profile="br"
    fi
    
    echo "$profile"
}

# Function to check if profile test directory exists
check_profile_tests() {
    local profile="$1"
    local test_dir="config/profiles/${profile}_profile/tests"
    
    if [[ ! -d "$test_dir" ]]; then
        print_error "Test directory not found: $test_dir"
        print_info "Available profiles:"
        for dir in config/profiles/*_profile/; do
            if [[ -d "$dir/tests" ]]; then
                local profile_name=$(basename "$dir")
                echo "  - $profile_name"
            fi
        done
        exit 1
    fi
    
    # Count test files
    local test_count=$(find "$test_dir" -name "test_*.py" | wc -l)
    echo "$test_count"
}

# Function to show help
show_help() {
    print_header "Profile-Aware Test Runner Help"
    echo
    echo "This script runs pytest with automatic profile detection."
    echo
    echo "Current Profile: $(get_active_profile)"
    echo "Test Directory: config/profiles/$(get_active_profile)_profile/tests"
    echo
    echo "Usage:"
    echo "  $0 [pytest_options]"
    echo
    echo "Examples:"
    echo "  $0                    # Run all tests for active profile"
    echo "  $0 -v                 # Run with verbose output"
    echo "  $0 -k 'test_api'      # Run tests matching 'test_api'"
    echo "  $0 --tb=short         # Run with short traceback format"
    echo "  $0 -m 'not slow'      # Skip tests marked as 'slow'"
    echo "  $0 --lf               # Run only last failed tests"
    echo "  $0 --ff               # Run failed tests first"
    echo "  $0 --help             # Show pytest help"
    echo
    echo "Profile Management:"
    echo "  To change the active profile, edit config/settings.py:"
    echo "    PROFILE = \"default_profile\"   # For default profile"
    echo
    echo "Available Profiles:"
    for dir in config/profiles/*_profile/; do
        if [[ -d "$dir/tests" ]]; then
            local profile_name=$(basename "$dir")
            local test_count=$(find "$dir/tests" -name "test_*.py" | wc -l)
            echo "  - $profile_name ($test_count test files)"
        fi
    done
    echo
}

# Main execution
main() {
    # Check if help is requested
    if [[ "$1" == "--help" ]] || [[ "$1" == "-h" ]]; then
        show_help
        exit 0
    fi
    
    print_header "Profile-Aware Test Runner"
    
    # Get active profile
    print_info "Detecting active profile..."
    local active_profile=$(get_active_profile)
    print_success "Active profile: $active_profile"
    
    # Check if profile test directory exists
    print_info "Checking test directory..."
    local test_count=$(check_profile_tests "$active_profile")
    print_success "Found $test_count test files in config/profiles/${active_profile}_profile/tests"
    
    # Display test directory
    local test_dir="config/profiles/${active_profile}_profile/tests"
    print_info "Test directory: $test_dir"
    
    # Check if pytest is available
    if ! command -v python &> /dev/null; then
        print_error "Python not found. Please ensure Python is installed and in PATH."
        exit 1
    fi
    
    if ! python -m pytest --version &> /dev/null; then
        print_error "pytest not found. Please install pytest: pip install pytest"
        exit 1
    fi
    
    # Show pytest version
    local pytest_version=$(python -m pytest --version | cut -d' ' -f2)
    print_info "Using pytest version: $pytest_version"
    
    # Prepare pytest command
    local pytest_cmd="python -m pytest"
    
    # Add any additional arguments passed to the script
    if [[ $# -gt 0 ]]; then
        pytest_cmd="$pytest_cmd $*"
    fi
    
    print_info "Running command: $pytest_cmd"
    echo
    
    # Run pytest
    print_header "Running Tests"
    
    # Execute pytest with all passed arguments
    if eval "$pytest_cmd"; then
        echo
        print_success "All tests passed for $active_profile profile!"
        print_info "Test directory: $test_dir"
    else
        echo
        print_error "Some tests failed for $active_profile profile"
        print_info "Test directory: $test_dir"
        print_info "Use '$0 --lf' to run only the last failed tests"
        print_info "Use '$0 --ff' to run failed tests first"
        exit 1
    fi
}

# Run main function with all arguments
main "$@"
