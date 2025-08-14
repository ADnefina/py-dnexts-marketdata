pkill -f "python -u -O src/main_price.py"
ps aux | grep "python -u -O src/main_price.py"
ps aux | grep "python -u -O src/main_price.py" | grep -v grep | awk '{print $2}' | xargs -r kill -9

# 找到父进程 PID
PPID=$(ps -ef | grep "main_price.py" | grep -v grep | awk '{print $2}')

# 杀掉整个进程组
for pid in $PPID; do
    kill -9 -$pid
done
