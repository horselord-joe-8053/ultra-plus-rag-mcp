# RAG System With MCP with LangChain for Structured Data

A **profile-agnostic** Retrieval-Augmented Generation (RAG) system that seamlessly integrates **LangChain's powerful RAG capabilities** with **Model Context Protocol (MCP)** for enterprise-grade AI applications. This system dynamically adapts to different data schemas and use cases without code modifications, featuring **dynamic profile discovery**, **provider-agnostic AI integration**, and **automatic data sensitization**.

## 🔗 LangChain + RAG + MCP Integration

### **Seamless LangChain Integration**
The system leverages **LangChain's comprehensive RAG framework** including:
- **LangChain RAG Pipeline**: Built on `GenericRAGAgent` using LangChain's document processing, vector stores, and retrieval chains
- **LangChain Document Processing**: Automatic document creation, chunking, and metadata extraction using LangChain's `Document` class
- **LangChain Vector Stores**: ChromaDB integration through LangChain's vector store abstractions
- **LangChain LLM Integration**: Support for multiple LLM providers through LangChain's provider ecosystem

### **Model Context Protocol (MCP) Support**
The system includes a **dedicated MCP server** (`generic_mcp_server.py`) that enables:
- **Tool Integration**: Expose RAG capabilities as MCP tools for external AI systems
- **Standardized Interface**: Follow MCP protocol for seamless integration with AI applications
- **Cross-Platform Compatibility**: Enable RAG functionality across different AI platforms and tools

### **Unified RAG Architecture**
Combines the best of both worlds:
- **LangChain's Maturity**: Leverages proven RAG patterns, document processing, and LLM integrations
- **MCP's Flexibility**: Provides standardized tool interface for broader AI ecosystem integration
- **Profile-Agnostic Design**: Works with any data schema while maintaining LangChain compatibility

## 🚀 Unique Core Features

### **Dynamic Profile Discovery**
The system automatically discovers and registers available data profiles at runtime, eliminating the need for hardcoded profile configurations. Simply add a new profile directory and the system will detect and integrate it seamlessly.

### **Provider-Agnostic AI Integration**
Switch between different LLM providers (Google Gemini, OpenAI, etc.) and embedding models through configuration files without touching core RAG code. The system abstracts AI provider complexity through a factory pattern.

### **Automatic Data Sensitization**
Built-in sensitive data detection and anonymization that works across different data schemas. The system automatically identifies and protects sensitive columns (IDs, personal information) while maintaining data utility for RAG operations.

### **Profile-Aware Testing Architecture**
Comprehensive test suite that runs profile-specific tests based on the active configuration. Each profile can have its own test data, validation rules, and test cases while sharing common testing utilities.

### **Zero-Code Profile Addition**
Add new data profiles by creating a directory structure and configuration files. No code changes required in core RAG components - the system dynamically adapts to new schemas and data types.

## 🏗️ Architecture Overview

The Generic RAG System employs a **modular, profile-aware architecture** that completely separates data schema concerns from core RAG logic. This design enables the system to handle diverse data types (sales data, customer feedback, technical documentation) through configuration rather than code changes.

### Core Components

```mermaid
graph TB
    subgraph "API Layer"
        A[FastAPI App] --> B[REST Endpoints]
        B --> C[ask, search, stats, rebuild, health]
    end
    
    subgraph "MCP Integration"
        MCP[MCP Server] --> MCP_TOOLS[RAG Tools]
        MCP_TOOLS --> MCP_PROTOCOL[MCP Protocol]
    end
    
    subgraph "LangChain RAG Pipeline"
        LC_DOCS[LangChain Documents] --> LC_VECTOR[LangChain VectorStore]
        LC_VECTOR --> LC_AGENT[LangChain RAG Agent]
        LC_AGENT --> LC_LLM[LangChain LLM]
    end
    
    subgraph "Profile System"
        D[Profile Factory] --> E[Profile Discovery]
        E --> F[Default Profile]
        E --> G[Custom Profiles]
        F --> H[Profile Config]
        G --> H
    end
    
    subgraph "Provider System"
        M[Provider Registry] --> N[LLM Factory]
        M --> O[Embeddings Factory]
        N --> P[Google Gemini]
        N --> Q[OpenAI]
        O --> R[Google Embeddings]
        O --> S[OpenAI Embeddings]
    end
    
    A --> D
    A --> LC_AGENT
    MCP --> LC_AGENT
    LC_AGENT --> M
    LC_VECTOR --> M
```

### System Architecture Flow

```mermaid
sequenceDiagram
    participant Client
    participant API as FastAPI App
    participant MCP as MCP Server
    participant Profile as Profile Factory
    participant LC_RAG as LangChain RAG Agent
    participant LC_DOCS as LangChain Documents
    participant LC_VECTOR as LangChain VectorStore
    participant LC_LLM as LangChain LLM
    
    Client->>API: POST /ask {"question": "..."}
    Client->>MCP: MCP Tool Call
    API->>Profile: get_profile()
    MCP->>Profile: get_profile()
    Profile-->>API: Active Profile Config
    Profile-->>MCP: Active Profile Config
    
    API->>LC_RAG: answer_question(question)
    MCP->>LC_RAG: answer_question(question)
    LC_RAG->>LC_DOCS: process_documents()
    LC_DOCS-->>LC_RAG: LangChain Documents
    
    LC_RAG->>LC_VECTOR: similarity_search(query)
    LC_VECTOR-->>LC_RAG: Relevant Chunks
    
    LC_RAG->>LC_LLM: generate_answer(context, question)
    LC_LLM-->>LC_RAG: Generated Answer
    
    LC_RAG-->>API: Answer + Sources
    LC_RAG-->>MCP: Answer + Sources
    API-->>Client: JSON Response
    MCP-->>Client: MCP Response
```

## 🔄 Data Flow Architecture

### 1. Profile-Aware Data Processing
The system processes CSV data through a **schema-agnostic pipeline** that automatically adapts to different data structures based on the active profile configuration.

```mermaid
flowchart TD
    A[CSV Data Input] --> B[Profile Detection]
    B --> C{Profile Type}
    
    C -->|Default Profile| D[Fridge Sales Schema]
    C -->|Custom Profile| E[Custom Schema]
    
    D --> F[Data Validation]
    E --> F
    
    F --> G[Sensitive Data Detection]
    G --> H[Data Sensitization]
    H --> I[Document Creation]
    I --> J[Vector Embeddings]
    J --> K[ChromaDB Storage]
```

**Key Features:**
- **Automatic Schema Detection**: The system identifies the appropriate data schema based on the active profile
- **Dynamic Sensitization**: Sensitive columns are automatically detected and anonymized according to profile-specific rules
- **Profile-Specific Document Creation**: Each profile can define custom document templates and metadata extraction rules

### 2. Query Processing Flow
The query processing system uses **profile-specific context** to provide accurate, schema-aware responses without hardcoded data knowledge.

```mermaid
sequenceDiagram
    participant User
    participant API
    participant Profile
    participant RAG
    participant Vector
    participant LLM
    
    User->>API: Ask Question
    API->>Profile: Get Active Profile
    Profile-->>API: Profile Config & Schema
    
    API->>RAG: Process Query
    RAG->>Vector: Search Similar Documents
    Vector-->>RAG: Relevant Chunks
    
    RAG->>LLM: Generate Answer
    Note over LLM: Uses profile-specific<br/>prompt template
    LLM-->>RAG: Generated Response
    
    RAG-->>API: Answer + Sources
    API-->>User: Formatted Response
```

**Key Features:**
- **Context-Aware Responses**: Each profile provides domain-specific prompt templates and context
- **Schema-Aware Search**: Vector search considers profile-specific metadata and field mappings
- **Dynamic Prompt Generation**: LLM prompts are generated based on the active profile's configuration

## 🧩 Component Architecture

### Profile System
The profile system enables **zero-code profile addition** through dynamic discovery and inheritance-based configuration.

```mermaid
classDiagram
    class BaseProfile {
        +profile_name: str
        +get_data_schema() DataSchema
        +get_prompt_template() str
        +get_provider_config() ProviderConfig
    }
    
    class ProfileFactory {
        +get_available_profiles() List[str]
        +create_profile(name: str) BaseProfile
        +_discover_profiles() Dict
    }
    
    BaseProfile <|-- DefaultProfile
    ProfileFactory --> BaseProfile
```

### RAG Pipeline Components
Core RAG components are **completely profile-agnostic**, working with any data schema through the profile configuration system.

```mermaid
classDiagram
    class GenericDataProcessor {
        +process_csv(file_path: str) List[Document]
        +sensitize_data(df: DataFrame) DataFrame
    }
    
    class GenericRAGAgent {
        +answer_question(question: str) Dict
        +search_relevant_chunks(query: str) List[Document]
    }
    
    GenericRAGAgent --> GenericDataProcessor
```

### Provider System
**Provider-agnostic AI integration** allows switching between LLM providers through configuration without code changes.

```mermaid
classDiagram
    class ProviderConfig {
        +llm_provider: str
        +embedding_provider: str
        +credentials: Dict[str, str]
    }
    
    class LLMFactory {
        +create(config: ProviderConfig) BaseLanguageModel
    }
    
    ProviderConfig --> LLMFactory
```

## 🔧 System Configuration Flow

```mermaid
flowchart TD
    A[System Startup] --> B[Load Settings]
    B --> C[Profile Discovery]
    C --> D[Load Active Profile]
    D --> E[Initialize Provider Config]
    E --> F[Create LLM Instance]
    E --> G[Create Embeddings Instance]
    
    F --> H[Initialize RAG Agent]
    G --> H
    H --> I[Load Vector Store]
    I --> J[System Ready]
    
    K[API Request] --> L[Get Profile Context]
    L --> M[Execute with Profile Config]
    M --> N[Return Profile-Specific Response]
```

## 📊 Data Schema Architecture

### Profile-Aware Data Processing

```mermaid
graph LR
    A[Raw CSV Data] --> B[Profile Schema Validation]
    B --> C{Schema Match?}
    
    C -->|Yes| D[Data Processing]
    C -->|No| E[Schema Error]
    
    D --> F[Sensitive Column Detection]
    F --> G[Data Sensitization]
    G --> H[Document Creation]
    H --> I[Metadata Extraction]
    I --> J[Vector Embedding]
    J --> K[Storage in ChromaDB]
    
    E --> L[Error Response]
```

## 🚀 Deployment Architecture

```mermaid
graph TB
    subgraph "Development Environment"
        A[Local Development] --> B[Python Virtual Environment]
        B --> C[Profile Configuration]
        C --> D[Local Testing]
    end
    
    subgraph "Production Environment"
        E[Docker Container] --> F[FastAPI Server]
        F --> G[Profile-Aware RAG System]
        G --> H[External LLM APIs]
    end
    
    subgraph "Data Flow"
        I[CSV Data] --> J[Profile Processing]
        J --> K[Vector Store]
        K --> L[Query Processing]
        L --> M[Response Generation]
    end
    
    A --> E
    I --> J
```

## 🔍 Key Architectural Principles

### 1. **True Profile Agnosticism**
Unlike traditional RAG systems that hardcode data schemas, this system's core components are **completely independent** of specific data structures. The RAG agent, data processor, and vector store work with any schema through profile configuration, enabling **zero-code adaptation** to new data types.

### 2. **Dynamic Provider Abstraction**
The system employs a **factory pattern** that abstracts AI provider complexity, allowing seamless switching between Google Gemini, OpenAI, and other providers through configuration files. This eliminates vendor lock-in and enables **runtime provider switching**.

### 3. **Automatic Component Discovery**
The system features **runtime discovery** of profiles and providers, eliminating the need for manual registration. Simply add a new profile directory or provider configuration, and the system automatically detects and integrates it.

### 4. **Schema-Agnostic Data Processing**
The data processing pipeline automatically adapts to different CSV structures, column names, and data types based on profile configuration. This enables the same RAG system to handle **sales data, customer feedback, technical documentation, and any other structured data** without code modifications.

### 5. **Profile-Aware Testing Architecture**
The testing system runs **profile-specific test suites** based on the active configuration, ensuring each data profile is thoroughly validated while sharing common testing utilities. This enables comprehensive testing across different data schemas without test duplication.

## 📁 Directory Structure

```
├── api/                          # FastAPI application layer
├── config/                       # Configuration management
│   ├── profiles/                 # Profile-specific configurations
│   │   ├── default_profile/      # Default profile implementation
│   │   ├── common_test_utils/    # Shared testing utilities
│   │   ├── base_profile.py       # Base profile class
│   │   └── profile_factory.py    # Profile discovery and creation
│   ├── providers/                # LLM/Embeddings provider system
│   └── settings.py               # System-wide settings
├── rag/                          # Core RAG pipeline components
├── reports/                      # Report generation utilities
├── servers/                      # Server implementations
├── scripts/                      # Utility scripts
└── tests/                        # System-wide tests
```

This **profile-agnostic architecture** represents a paradigm shift from traditional RAG systems, enabling organizations to deploy a single RAG solution across multiple data domains without code modifications. The system's **dynamic discovery**, **provider abstraction**, and **schema-agnostic processing** make it uniquely suited for enterprises requiring flexible, maintainable AI solutions that can adapt to evolving data requirements.
