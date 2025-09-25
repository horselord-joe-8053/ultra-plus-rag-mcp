# How-To Guide: Generic RAG System

This guide provides step-by-step instructions for running tests, setting up profiles, and deploying the Generic RAG System.

## 🧪 Testing Guide

### Overview

The Generic RAG System uses a **profile-aware testing architecture** that allows you to run tests specific to different data profiles. The system is designed to be **profile-agnostic**, meaning the core RAG components work with any profile configuration.

### Profile-Aware Testing Architecture

```mermaid
graph TB
    subgraph "Test Execution Flow"
        A[run_pytest.sh] --> B[Detect Active Profile]
        B --> C[Load Profile Configuration]
        C --> D[Set Test Paths]
        D --> E[Run Profile-Specific Tests]
    end
    
    subgraph "Profile Test Structure"
        F[config/profiles/] --> G[default_profile/tests/]
        F --> H[custom_profile/tests/]
        G --> I[test_api_integration.py]
        G --> J[test_generic_langchain_rag.py]
        H --> K[test_api_integration.py]
        H --> L[test_generic_langchain_rag.py]
    end
    
    subgraph "Shared Test Utilities"
        M[common_test_utils/] --> N[mock_utils.py]
        M --> O[test_constants.py]
        M --> P[base_test_classes.py]
        M --> Q[test_helpers.py]
    end
    
    E --> F
    I --> M
    J --> M
    K --> M
    L --> M
```

### Running Tests

#### 1. Basic Test Execution

```bash
# Run all tests for the currently active profile
./run_pytest.sh

# The script will:
# - Detect the active profile from config/settings.py
# - Set up the appropriate test paths
# - Run profile-specific tests
# - Show results with profile context
```

#### 2. Profile-Specific Testing

```bash
# Switch to default_profile and run tests
# Edit config/settings.py: PROFILE = "default_profile"
./run_pytest.sh

# Switch to custom_profile and run tests  
# Edit config/settings.py: PROFILE = "custom_profile"
./run_pytest.sh
```

#### 3. Test Categories

```bash
# Run fast tests only (skip slow and external tests)
./run_pytest.sh -m "not slow and not external"

# Run external API tests (requires valid API keys)
RUN_EXTERNAL=1 ./run_pytest.sh -m "external"

# Run slow tests (long-running tests)
./run_pytest.sh -m "slow"

# Skip external tests (default behavior)
./run_pytest.sh -m "not external"
```

#### 4. Test Output Example

```
==============================================================================
Profile-Aware Test Runner
==============================================================================
ℹ️  Detecting active profile...
✅ Active profile: default_profile
ℹ️  Test directory: config/profiles/default_profile/tests
ℹ️  Running command: python -m pytest

========================== test session starts ==========================
collected 39 items

config/profiles/default_profile/tests/test_api_integration.py ... [  7%]
....................                                              [ 58%]
config/profiles/default_profile/tests/test_generic_langchain_rag.py . [ 61%]
...........ssss                                                   [100%]

=============== 35 passed, 4 skipped, 3 warnings in 1.53s ===============
✅ All tests passed for default_profile profile!
```

### Understanding Test Structure

#### Profile Test Organization

```
config/profiles/
├── default_profile/
│   ├── tests/
│   │   ├── test_api_integration.py      # API endpoint tests
│   │   └── test_generic_langchain_rag.py # RAG pipeline tests
│   ├── test_data/                       # Profile-specific test data
│   └── profile_config.py               # Profile configuration
├── custom_profile/                      # Additional profiles
│   ├── tests/
│   ├── test_data/
│   └── profile_config.py
└── common_test_utils/                   # Shared test utilities
    ├── mock_utils.py                    # Mock creation helpers
    ├── test_constants.py               # Test constants
    ├── base_test_classes.py            # Base test classes
    └── test_helpers.py                 # Test helper functions
```

#### Test Types

1. **Unit Tests**: Test individual components in isolation
2. **Integration Tests**: Test API endpoints and component interactions
3. **External Tests**: Test with real LLM providers (marked with `@pytest.mark.external`)
4. **Slow Tests**: Long-running tests (marked with `@pytest.mark.slow`)

### Creating Profile-Specific Tests

#### 1. Test File Structure

```python
# config/profiles/your_profile/tests/test_api_integration.py
import pytest
from fastapi.testclient import TestClient
from config.profiles.common_test_utils import (
    create_mock_rag_agent,
    create_mock_answer_response
)

class TestAPIEndpoints:
    @pytest.fixture
    def mock_rag_agent(self):
        """Create a mock RAG agent for testing."""
        return create_mock_rag_agent(
            answer_response=create_mock_answer_response(),
            search_response=[],
            stats_response={}
        )
    
    def test_ask_endpoint_success(self, mock_rag_agent):
        """Test successful question answering."""
        # Test implementation
        pass
```

#### 2. Using Shared Test Utilities

```python
# Import shared utilities
from config.profiles.common_test_utils import (
    create_mock_llm,
    create_mock_embeddings,
    create_test_csv,
    cleanup_temp_file,
    BaseRAGAgentTest
)

class TestYourProfileRAG(BaseRAGAgentTest):
    """Test RAG agent with your profile data."""
    
    def get_data_schema(self):
        """Return your profile's data schema."""
        return DataSchema(
            required_columns=['ID', 'NAME', 'VALUE'],
            sensitive_columns=['ID'],
            # ... other schema definitions
        )
    
    def create_test_csv(self):
        """Create test data for your profile."""
        return create_test_csv(
            headers=['ID', 'NAME', 'VALUE'],
            rows=[['1', 'Test Item', '100']]
        )
```

## 🚀 Server Setup Guide

### 1. Environment Setup

#### Install Dependencies

```bash
# Install Python dependencies
pip install -r requirements.txt

# Or install with development tools
make install-dev
```

#### Configure API Keys

```bash
# Copy the template and add your API keys
cp config/profiles/default_profile/config_api_keys_template.py \
   config/profiles/default_profile/config_api_keys.py

# Edit the file and add your Google API key
# GCP_API_KEY = "your_actual_api_key_here"
```

#### Set Active Profile

```bash
# Edit config/settings.py
PROFILE = "default_profile"  # or your custom profile
```

### 2. Running the API Server

#### Development Mode

```bash
# Start the FastAPI server
python scripts/run_generic_api.py

# Or use the Makefile
make run-api

# Or run directly
python -m api.generic_fastapi_app
```

#### Production Mode

```bash
# Using uvicorn directly
uvicorn api.generic_fastapi_app:app --host 0.0.0.0 --port 8000 --workers 4

# Using the script with production settings
python scripts/run_generic_api.py --host 0.0.0.0 --port 8000 --workers 4
```

### 3. Running the MCP Server

```bash
# Start the MCP server
python scripts/run_generic_mcp_server.py

# Or use the Makefile
make run-mcp
```

### 4. Docker Deployment

#### Build and Run

```bash
# Build the Docker image
docker build -t generic-rag-system .

# Run the container
docker run -p 8000:8000 \
  -e GCP_API_KEY=your_api_key \
  -e PROFILE=default_profile \
  generic-rag-system
```

#### Using Docker Compose

```bash
# Set environment variables
export GCP_API_KEY=your_api_key
export PROFILE=default_profile

# Start services
docker-compose up -d

# Check logs
docker-compose logs -f generic-rag-api
```

### 5. Server Configuration

#### Environment Variables

```bash
# API Keys
export GCP_API_KEY=your_google_api_key
export OPENAI_API_KEY=your_openai_key  # Optional

# Profile Configuration
export PROFILE=default_profile

# Server Configuration
export HOST=0.0.0.0
export PORT=8000
export WORKERS=4

# Testing
export RUN_EXTERNAL=1  # Enable external API tests
```

#### Configuration Files

```python
# config/settings.py
PROFILE = "default_profile"  # Active profile

# System configuration
class SystemConfig:
    google_api_key: str = "PLACEHOLDER"  # Overridden by profile
    langsmith_project: str = "generic-rag-system"
    # ... other settings
```

## 🔧 Profile Management

### Creating a New Profile

#### 1. Directory Structure

```bash
# Create profile directory
mkdir -p config/profiles/my_profile/{tests,test_data}

# Create required files
touch config/profiles/my_profile/__init__.py
touch config/profiles/my_profile/profile_config.py
touch config/profiles/my_profile/provider_config.py
touch config/profiles/my_profile/config_api_keys_template.py
touch config/profiles/my_profile/tests/__init__.py
```

#### 2. Profile Configuration

```python
# config/profiles/my_profile/profile_config.py
from config.profiles.base_profile import BaseProfile
from rag.generic_data_processor import DataSchema, ColumnDefinition

class MyProfile(BaseProfile):
    def __init__(self):
        super().__init__()
        self.profile_name = "my_profile"
        self.language = "en-US"
        
        # Define your data schema
        self.required_columns = ['ID', 'NAME', 'VALUE']
        self.column_definitions = {
            'ID': ColumnDefinition('ID', 'string', True, "Unique identifier", sensitive=True),
            'NAME': ColumnDefinition('NAME', 'string', True, "Item name"),
            'VALUE': ColumnDefinition('VALUE', 'float', True, "Numeric value")
        }
        
        self.sensitive_columns = ['ID']
        self.sensitization_rules = {
            'ID': SensitizationRule('ID', 'ID', 4)
        }
    
    def get_data_schema(self) -> DataSchema:
        """Return the data schema for this profile."""
        return DataSchema(
            required_columns=self.required_columns,
            sensitive_columns=self.sensitive_columns,
            date_columns=[],
            text_columns=['NAME'],
            metadata_columns=['ID', 'VALUE'],
            id_column='ID',
            score_column='VALUE'
        )
    
    def get_prompt_template(self) -> str:
        """Return the prompt template for this profile."""
        return """
        You are a helpful assistant analyzing {profile_name} data.
        Answer questions based on the provided context.
        """
```

#### 3. Provider Configuration

```python
# config/profiles/my_profile/provider_config.py
from config.providers.registry import ProviderConfig

def get_provider_config() -> ProviderConfig:
    """Return the provider configuration for this profile."""
    return ProviderConfig(
        llm_provider="google",
        llm_model="gemini-pro",
        embedding_provider="google",
        embedding_model="embedding-001",
        credentials={"api_key": "your_api_key"}
    )
```

#### 4. API Keys Configuration

```python
# config/profiles/my_profile/config_api_keys.py
import os

# Google API Key
GCP_API_KEY = os.getenv("GCP_API_KEY", "your_google_api_key_here")

# OpenAI API Key (optional)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "your_openai_api_key_here")
```

#### 5. Test Data

```csv
# config/profiles/my_profile/test_data/sample_data.csv
ID,NAME,VALUE
1,Item A,100.50
2,Item B,200.75
3,Item C,150.25
```

#### 6. Profile Tests

```python
# config/profiles/my_profile/tests/test_api_integration.py
import pytest
from fastapi.testclient import TestClient
from config.profiles.common_test_utils import create_mock_rag_agent

class TestMyProfileAPI:
    def test_ask_endpoint(self):
        """Test the ask endpoint with my profile data."""
        # Test implementation
        pass
```

### Switching Between Profiles

```bash
# Edit config/settings.py
PROFILE = "default_profile"  # Switch to default profile
# or
PROFILE = "my_profile"       # Switch to custom profile

# Restart the server
python scripts/run_generic_api.py
```

## 🐛 Troubleshooting

### Common Issues

#### 1. Profile Not Found

```bash
# Error: Unknown profile: my_profile
# Solution: Check profile directory structure and __init__.py files
ls -la config/profiles/my_profile/
```

#### 2. API Key Issues

```bash
# Error: Google provider requires 'api_key' in ProviderConfig.credentials
# Solution: Ensure API key is properly configured
cat config/profiles/default_profile/config_api_keys.py
```

#### 3. Test Failures

```bash
# Run tests with verbose output
./run_pytest.sh -v

# Run specific test file
./run_pytest.sh config/profiles/default_profile/tests/test_api_integration.py
```

#### 4. Import Errors

```bash
# Check Python path
python -c "import sys; print(sys.path)"

# Ensure project root is in Python path
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

### Debug Mode

```bash
# Run with debug logging
LOG_LEVEL=DEBUG python scripts/run_generic_api.py

# Run tests with debug output
./run_pytest.sh -s -v
```

## 📊 Monitoring and Logs

### Viewing Logs

```bash
# Application logs
tail -f logs/app.log

# Docker logs
docker-compose logs -f generic-rag-api

# Test logs
./run_pytest.sh --log-cli-level=INFO
```

### Health Checks

```bash
# Check API health
curl http://localhost:8000/health

# Check system stats
curl http://localhost:8000/stats
```

This guide provides comprehensive instructions for testing and deploying the Generic RAG System with its profile-aware architecture.
