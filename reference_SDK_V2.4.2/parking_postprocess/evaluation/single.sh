#!/bin/bash

# 修改日期： 2024年3月7日
set -e
source /opt/ros/noetic/setup.bash
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/usr/local/lib:/usr/lib

if [ -z "$(rosnode list)" ]; then
  roscore &
fi
sleep 2.0

work_path=$(dirname "$(dirname "$(pwd)")")

# task_file generate
python3 ./script/create_task_file.py --mode test --data_path $1
task_file="$1/task_file.yaml"
input_file="$2"

function parking_postprocess() {
  # parking_postprocess
  export LD_LIBRARY_PATH=$work_path/parking_postprocess/lib:$LD_LIBRARY_PATH
  cd $work_path/parking_postprocess/bin
  ls
  ./evaluate_demo --task_file "$1" --input_file "$2"
}

parking_postprocess $task_file $input_file

sudo chmod 777 -R "$1"
sleep 1.0
