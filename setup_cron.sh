#!/bin/bash
# 配置科研通每日签到定时任务
# 使用方法: bash setup_cron.sh

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_PYTHON="${SCRIPT_DIR}/venv/bin/python"
CRON_ENTRY="0 8 * * * cd ${SCRIPT_DIR} && ${VENV_PYTHON} ${SCRIPT_DIR}/daka.py >> ${SCRIPT_DIR}/logs/cron.log 2>&1"

echo "========================================"
echo "  科研通每日签到 - 定时任务配置"
echo "========================================"
echo ""

# 检查 .env 文件
if [ ! -f "${SCRIPT_DIR}/.env" ]; then
    echo "错误: .env 文件不存在"
    echo "请先创建 .env 文件:"
    echo "  cp ${SCRIPT_DIR}/.env.example ${SCRIPT_DIR}/.env"
    echo "  然后编辑填入你的账号密码"
    exit 1
fi

# 安装依赖
echo "安装 Python 依赖..."
cd "${SCRIPT_DIR}"
if [ ! -d "${SCRIPT_DIR}/venv" ]; then
    python3 -m venv venv
fi
${VENV_PYTHON} -m pip install -r requirements.txt -q

# 创建日志目录
mkdir -p "${SCRIPT_DIR}/logs"

# 测试运行
echo ""
echo "测试运行签到脚本..."
${VENV_PYTHON} "${SCRIPT_DIR}/daka.py" || echo "注意: 测试运行未成功，请检查日志 ${SCRIPT_DIR}/logs/daka.log"
echo ""

# 添加 cron 任务
if crontab -l 2>/dev/null | grep -q "daka.py"; then
    echo "检测到已有 daka.py 的 cron 任务，已跳过添加。"
else
    (crontab -l 2>/dev/null; echo "$CRON_ENTRY") | crontab -
    echo "已添加 cron 定时任务 (每天 8:00 执行)"
fi

echo ""
echo "当前 crontab 中的相关任务:"
crontab -l 2>/dev/null | grep "daka.py" || echo "  (无)"
echo ""
echo "日志文件: ${SCRIPT_DIR}/logs/daka.log"
echo "Cron 日志: ${SCRIPT_DIR}/logs/cron.log"
echo ""
echo "配置完成!"
