"""Test configuration loading"""

from app.config import settings

print("="*60)
print("Current Configuration Check")
print("="*60)
print(f"SMTP_ENABLED: {settings.SMTP_ENABLED} (type: {type(settings.SMTP_ENABLED)})")
print(f"SMTP_HOST: {settings.SMTP_HOST}")
print(f"SMTP_PORT: {settings.SMTP_PORT}")
print(f"SMTP_USER: {settings.SMTP_USER}")
print(f"SMTP_PASSWORD: {'***' + settings.SMTP_PASSWORD[-4:] if settings.SMTP_PASSWORD else 'None'}")
print(f"SMTP_FROM_NAME: {settings.SMTP_FROM_NAME}")
print(f"SMTP_USE_TLS: {settings.SMTP_USE_TLS}")
print("="*60)

if settings.SMTP_ENABLED:
    print("OK - SMTP is enabled - should send real emails")
else:
    print("ERROR - SMTP is NOT enabled - will use mock mode")
    print("WARNING - Please check SMTP_ENABLED=true in .env file")

