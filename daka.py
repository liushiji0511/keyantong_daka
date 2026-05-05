#!/usr/bin/env python3
"""科研通 (ablesci.com) 每日自动签到"""

import logging
import sys
import time
from datetime import datetime, timezone, timedelta

import requests
from bs4 import BeautifulSoup

from config import BASE_URL, LOGIN_URL, SIGN_URL, EMAIL, PASSWORD, LOG_DIR, LOG_FILE, MAX_RETRIES, REQUEST_TIMEOUT

BJ_TZ = timezone(timedelta(hours=8))

LOG_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger(__name__)

SESSION = requests.Session()
SESSION.headers.update({
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
})


def do_request(method, url, **kwargs):
    """带重试的请求封装"""
    kwargs.setdefault("timeout", REQUEST_TIMEOUT)
    last_error = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = SESSION.request(method, url, **kwargs)
            resp.raise_for_status()
            return resp
        except requests.RequestException as e:
            last_error = e
            logger.warning(f"请求失败 (第 {attempt}/{MAX_RETRIES} 次): {url} - {e}")
            if attempt < MAX_RETRIES:
                time.sleep(2 * attempt)
    raise last_error


def get_csrf_token():
    """获取登录页面的 CSRF token"""
    resp = do_request("GET", LOGIN_URL)
    soup = BeautifulSoup(resp.text, "html.parser")
    csrf_input = soup.find("input", attrs={"name": "_csrf"})
    if not csrf_input:
        raise RuntimeError("无法获取 CSRF token")
    return csrf_input["value"]


def login():
    """登录科研通"""
    logger.info("开始登录...")
    csrf_token = get_csrf_token()

    ajax_headers = {
        "Referer": LOGIN_URL,
        "Origin": BASE_URL,
        "X-Requested-With": "XMLHttpRequest",
        "Accept": "application/json, text/javascript, */*; q=0.01",
    }

    resp = do_request("POST", LOGIN_URL, data={
        "_csrf": csrf_token,
        "email": EMAIL,
        "password": PASSWORD,
        "remember": "1",
    }, headers=ajax_headers)

    result = resp.json()
    if result.get("code") != 0:
        raise RuntimeError(f"登录失败: {result.get('msg', '未知错误')}")

    logger.info("登录成功")


def sign():
    """执行签到"""
    logger.info("开始签到...")

    ajax_headers = {
        "Referer": BASE_URL + "/",
        "Origin": BASE_URL,
        "X-Requested-With": "XMLHttpRequest",
        "Accept": "application/json, text/javascript, */*; q=0.01",
    }

    resp = do_request("GET", SIGN_URL, headers=ajax_headers)

    result = resp.json()
    code = result.get("code")
    msg = result.get("msg", "")

    if code == 0:
        data = result.get("data", {})
        count = data.get("signcount", "?")
        point = data.get("signpoint", "?")
        logger.info(f"签到成功: {msg} (连续{count}天, +{point}积分)")
    elif code == 1 and ("已签到" in msg or "已于" in msg):
        logger.info(f"今日已签到: {msg}")
        return
    else:
        raise RuntimeError(f"签到异常: {msg}")


def main():
    now = datetime.now(BJ_TZ)
    logger.info(f"===== 科研通签到 {now.strftime('%Y-%m-%d %H:%M:%S')} =====")

    if not EMAIL or not PASSWORD:
        logger.error("未配置账号密码，请在 .env 文件中设置 ABLESCI_EMAIL 和 ABLESCI_PASSWORD")
        sys.exit(1)

    try:
        login()
        sign()
        logger.info("===== 签到流程完成 =====")
        sys.exit(0)
    except Exception as e:
        logger.error(f"签到失败: {e}")
        sys.exit(1)
    finally:
        SESSION.close()


if __name__ == "__main__":
    main()
