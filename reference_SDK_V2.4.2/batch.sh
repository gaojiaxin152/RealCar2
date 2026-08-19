#!/bin/bash

# 修改日期： 2024年4月17日

# 设置调用的显卡总数
GPU_NUMS=1
# 设置最大线程数
THREAD_NUM_MAX=$(expr $GPU_NUMS \* 1)

# 定义处理 SIGINT (Ctrl+C) 的函数
function handle_sigint {
    echo "捕获到 Ctrl+C (SIGINT) 信号! 脚本退出。"
    kill 0  # 杀掉所有子进程
    exit 0  # 退出脚本
}

# 定义处理 SIGQUIT (Ctrl+\) 的函数
function handle_sigquit {
    echo "捕获到 Ctrl+\\ (SIGQUIT) 信号! 脚本退出。"
    kill 0  # 杀掉所有子进程
    exit 0  # 退出脚本
}

# 绑定 SIGINT 和 SIGQUIT 信号到相应的处理函数
trap handle_sigint SIGINT
trap handle_sigquit SIGQUIT

LIST_IDX=0
PATH_LIST=$@
map=

for i in "$@"; do
  if [[ $i == "relocation" ]]; then
    relocation=1
    continue
  fi

  if [[ $relocation == 1 ]] && [ ! $map ] && [ -e "$i" ]; then
    map=$i/result
    continue
  fi

  if [ -e "$i" ]; then
    PATH_LIST[$LIST_IDX]=$i
    LIST_IDX=$(expr $LIST_IDX + 1)
  fi
done

if [ -f "/tmp/.engineflag.txt" ];then
  rm -rf /tmp/.engineflag.txt
fi

# 获取参数个数
GPU_NUM=0
IDX=0
CURRENT_THREAD_NUM=0
PID_COUNT=0

# 创建字典，根据PID存储在跑的数据
declare -A data_in_run

while (($IDX < $LIST_IDX)); do
  if [ $CURRENT_THREAD_NUM -lt $THREAD_NUM_MAX ]; then
    IDX=$(expr $IDX + 1)
    CURRENT_THREAD_NUM=$(expr $CURRENT_THREAD_NUM + 1)
    {
      echo -e "\e[32mUsing GPU: $GPU_NUM data: ${PATH_LIST[$(expr $IDX - 1)]} \e[0m"
      if [ ! $map ]; then
        CUDA_VISIBLE_DEVICES=$GPU_NUM ./single.sh "$1" ${PATH_LIST[$(expr $IDX - 1)]} $2
      else
        CUDA_VISIBLE_DEVICES=$GPU_NUM ./single.sh "$1" ${PATH_LIST[$(expr $IDX - 1)]} $map $2
      fi
    } &

    for pid in $(jobs -p -r); do
      if [[ -n "$pid" && -z "${data_in_run[$pid]}" ]]; then
        data_in_run[$pid]=${PATH_LIST[$(expr $IDX - 1)]}
      fi
    done

    if [ $GPU_NUM -eq $(($(expr $GPU_NUMS - 1))) ]; then
      GPU_NUM=0
    else
      GPU_NUM=$(expr $GPU_NUM + 1)
    fi
    sleep 5s

  else
    for pid in $(jobs -p -r); do
      if [ -n "$pid" ]; then
        PID_COUNT=$(expr $PID_COUNT + 1)
      fi
    done
    CURRENT_THREAD_NUM=$PID_COUNT
    echo -e "\n\e[32mCurrent Threads: $PID_COUNT  DataRemaining: $(expr $LIST_IDX - $IDX) \e[0m\e[2A\r"
    PID_COUNT=0
    sleep 10s
  fi
  while (($IDX == $LIST_IDX && $CURRENT_THREAD_NUM != 0)); do
    info=""
    for pid in $(jobs -p -r); do
      if [ -n "$pid" ]; then
        PID_COUNT=$(expr $PID_COUNT + 1)
        info=$info"\e[32m${data_in_run[$pid]} in run\e[0m\n"
      fi
    done
    info=$info"\e[32mCurrent Threads: $PID_COUNT \e[0m"
    CURRENT_THREAD_NUM=$PID_COUNT
    PID_COUNT=0
    echo -e "\n"$info"\e[$(expr $CURRENT_THREAD_NUM + 2)A\r"
    sleep 5s
  done

done

rm -rf /tmp/rally.txt
