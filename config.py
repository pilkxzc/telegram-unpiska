import os
from dotenv import load_dotenv

load_dotenv()

# Telegram API credentials
API_ID = os.getenv('API_ID')
API_HASH = os.getenv('API_HASH')

# Validate required environment variables
if not API_ID or not API_HASH:
    print("❌ Error: Missing required environment variables!")
    print("   Please create a .env file with your Telegram API credentials")
    print("   Get them from: https://my.telegram.org/apps")
    print("   Required variables: API_ID, API_HASH")
    exit(1)

# Bot settings
SESSIONS_DIR = 'sessions'
DEFAULT_SESSION_NAME = 'default_account'

# Створюємо папку для сесій якщо її немає
if not os.path.exists(SESSIONS_DIR):
    os.makedirs(SESSIONS_DIR) 