"""Quick SMTP test - bypass all caching"""

import os
from dotenv import load_dotenv

# Force reload .env
load_dotenv(override=True)

print("="*60)
print("Environment Variables Check")
print("="*60)

# Check raw environment variable
smtp_enabled_env = os.getenv("SMTP_ENABLED")
print(f"Raw SMTP_ENABLED from env: '{smtp_enabled_env}' (type: {type(smtp_enabled_env)})")

# Check other SMTP settings
print(f"SMTP_HOST: {os.getenv('SMTP_HOST')}")
print(f"SMTP_PORT: {os.getenv('SMTP_PORT')}")
print(f"SMTP_USER: {os.getenv('SMTP_USER')}")
print(f"SMTP_PASSWORD: {'***' + os.getenv('SMTP_PASSWORD', '')[-4:] if os.getenv('SMTP_PASSWORD') else 'None'}")

print("="*60)

# Now load config
from app.config import settings

print("\nParsed Configuration:")
print("="*60)
print(f"SMTP_ENABLED: {settings.SMTP_ENABLED} (type: {type(settings.SMTP_ENABLED)})")
print(f"SMTP_HOST: {settings.SMTP_HOST}")
print(f"SMTP_USER: {settings.SMTP_USER}")
print("="*60)

if smtp_enabled_env == "True":
    print("\n✅ .env file has SMTP_ENABLED=True")
else:
    print(f"\n❌ .env file has SMTP_ENABLED={smtp_enabled_env}")

if settings.SMTP_ENABLED:
    print("✅ Config loaded SMTP_ENABLED as True")
    print("\n🎉 Should send real emails!")
else:
    print("❌ Config loaded SMTP_ENABLED as False")
    print("\n⚠️  Configuration parsing issue!")

