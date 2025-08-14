# 确保 logs 目录存在
mkdir -p logs

nohup python -u -O src/main.py > logs/run-$(date +%Y%m%d).run 2>&1 &
