# © 2026 TechEmpower. All rights reserved.
# No part of this material may be copied, shared, reproduced, or distributed without written permission

"""
Application Settings

Centralized configuration management using Dynaconf.
Loads environment variables and provides type-safe access to settings.
"""

from dynaconf import Dynaconf

# Initialize Dynaconf
settings = Dynaconf(
    envvar_prefix=False,  # Don't require prefix - use env vars as-is
    settings_files=[],  # Can add settings.yaml/toml files here if needed
    environments=False,  # Set to True if you want dev/prod/staging environments
    load_dotenv=True,  # Automatically load .env file
    dotenv_path=".env",  # Path to .env file
)

# Set defaults for settings that might not be in .env
# These can be overridden by environment variables

# OpenAI Configuration (defaults)
settings.setdefault("OPENAI_API_KEY", "")
settings.setdefault("OPENAI_MODEL", "gpt-4o-mini")
settings.setdefault("OPENAI_TEMPERATURE", 0.7)

# Admin / Debug Configuration (defaults)
# Used to protect debug endpoints 
settings.setdefault("RAG_ADMIN_TOKEN", "")

# Redis Configuration (defaults)
settings.setdefault("REDIS_URL", "redis://localhost:6379")
settings.setdefault("SESSION_TTL", 86400)  # 24 hours in seconds

# Application Configuration (defaults)
settings.setdefault("APP_NAME", "Apollo Instructor Chatbot API")
settings.setdefault("APP_VERSION", "1.0.0")
settings.setdefault("DEBUG", False)

# CORS Configuration (defaults)
settings.setdefault("FRONTEND_URL", "http://localhost:5173")
settings.setdefault("CORS_ALLOW_ORIGINS", ["http://localhost:5173"])
settings.setdefault("CORS_ALLOW_CREDENTIALS", True)
settings.setdefault("CORS_ALLOW_METHODS", ["*"])
settings.setdefault("CORS_ALLOW_HEADERS", ["*"])

# Server Configuration (defaults)
settings.setdefault("HOST", "0.0.0.0")
settings.setdefault("PORT", 8000)

# RAG Configuration (defaults)
settings.setdefault("DOCS_PATH", "/app/docs")
settings.setdefault("CHROMA_DB_PATH", "/app/chroma_db")
settings.setdefault("EMBEDDING_MODEL", "text-embedding-3-small")
# Rely on course filter + distance threshold; higher k so overview questions get objectives + steps.
settings.setdefault("RAG_TOP_K", 10)
settings.setdefault("SECTION_PATTERN", r'^## Section (LDB-\d{3})-(\d+): (.+)$')
settings.setdefault("COLLECTION_NAME", "course_documents")
settings.setdefault("HASH_FILE", "docs_hash.json")
settings.setdefault("DISTANCE_THRESHOLD", 1.5) # Most of the relevant documents will be within this distance
