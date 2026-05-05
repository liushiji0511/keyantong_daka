import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# 读取 .env 文件
def _load_env():
    env_file = BASE_DIR / ".env"
    if not env_file.exists():
        raise FileNotFoundError(
            f"配置文件 .env 不存在，请复制 .env.example 为 .env 并填入账号密码\n"
            f"  cp {BASE_DIR / '.env.example'} {env_file}"
        )
    with open(env_file) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            key, _, val = line.partition("=")
            os.environ.setdefault(key.strip(), val.strip())

_load_env()

EMAIL = os.environ.get("ABLESCI_EMAIL", "")
PASSWORD = os.environ.get("ABLESCI_PASSWORD", "")

LOG_DIR = BASE_DIR / "logs"
LOG_FILE = LOG_DIR / "daka.log"

# 签到目标时间（北京时间上午 8:00-9:00 之间有效）
BASE_URL = "https://www.ablesci.com"
LOGIN_URL = f"{BASE_URL}/site/login"
SIGN_URL = f"{BASE_URL}/user/sign"

MAX_RETRIES = 3
REQUEST_TIMEOUT = 15
