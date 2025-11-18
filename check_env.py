"""Direct check of .env file"""
import os

print("="*60)
print("Checking .env file location and content")
print("="*60)

# Check if .env exists
env_path = ".env"
if os.path.exists(env_path):
    print(f"OK - .env file found at: {os.path.abspath(env_path)}")
    
    # Read and show SMTP settings
    with open(env_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        print("\nSMTP related lines in .env:")
        for i, line in enumerate(lines, 1):
            if 'SMTP' in line and not line.strip().startswith('#'):
                print(f"  Line {i}: {line.rstrip()}")
else:
    print(f"ERROR - .env file NOT found at: {os.path.abspath(env_path)}")

print("\n" + "="*60)
print("Loading environment variables...")
print("="*60)

from dotenv import load_dotenv
load_dotenv(override=True)

# Check environment variables
smtp_vars = ['SMTP_ENABLED', 'SMTP_HOST', 'SMTP_PORT', 'SMTP_USER', 'SMTP_PASSWORD']
for var in smtp_vars:
    value = os.getenv(var)
    if var == 'SMTP_PASSWORD':
        display = '***' + value[-4:] if value else None
    else:
        display = value
    print(f"{var}: {display}")

print("\n" + "="*60)
print("Loading app config...")
print("="*60)

from app.config import settings

print(f"settings.SMTP_ENABLED: {settings.SMTP_ENABLED} (type: {type(settings.SMTP_ENABLED)})")
print(f"settings.SMTP_HOST: {settings.SMTP_HOST}")
print(f"settings.SMTP_USER: {settings.SMTP_USER}")

if settings.SMTP_ENABLED:
    print("\nOK - Config shows SMTP is ENABLED")
else:
    print("\nERROR - Config shows SMTP is DISABLED")
    print("\nChecking for case sensitivity issue...")
    # Check if the field name might be wrong
    print(f"   Checking 'smtp_enabled' (lowercase): {getattr(settings, 'smtp_enabled', 'NOT FOUND')}")

