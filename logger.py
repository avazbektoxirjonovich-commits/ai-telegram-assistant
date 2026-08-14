import sys
from pathlib import Path
from loguru import logger

LOG_DIR = Path(__file__).parent / "logs"
LOG_DIR.mkdir(exist_ok=True)
log = logger
log.remove()
log.add(sys.stdout, level="INFO")
def log_user_action(user_id, username, action):
    log.info(f"USER {user_id} {action}")
def log_error(error, context=""):
    log.error(f"ERROR {context} {error}")
def log_ai_request(user_id, module, input_len):
    log.debug(f"AI {user_id}")
