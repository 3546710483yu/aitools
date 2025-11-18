"""
Clean start script - force reload configuration
"""

import os
import sys

# Force reload environment variables
from dotenv import load_dotenv
load_dotenv(override=True)

# Verify SMTP is enabled
smtp_enabled = os.getenv("SMTP_ENABLED")
print(f"SMTP_ENABLED from .env: {smtp_enabled}")

if smtp_enabled != "True":
    print("ERROR: SMTP_ENABLED is not True in .env file!")
    sys.exit(1)

print("✅ Configuration verified, starting server...")

# Start uvicorn
import uvicorn
from app.config import settings

print(f"✅ SMTP_ENABLED in config: {settings.SMTP_ENABLED}")

uvicorn.run(
    "app.main:app",
    host=settings.HOST,
    port=settings.PORT,
    reload=settings.RELOAD,
    log_level=settings.LOG_LEVEL.lower(),
)

