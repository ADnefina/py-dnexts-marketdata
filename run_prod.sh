# 确保 logs 目录存在
mkdir -p logs

nohup python -u -O src/main_price.py > logs/run-$(date +%Y%m%d).run.log 2>&1 &
