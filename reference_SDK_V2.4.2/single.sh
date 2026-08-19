#!/bin/bash

# 修改日期： 2024年4月17日
set -e
source /opt/ros/noetic/setup.bash
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/usr/local/lib:/usr/lib
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/usr/local/cuda-11.8/lib64
export PATH=$PATH:/usr/local/cuda-11.8/bin
export CUDA_HOME=$CUDA_HOME:/usr/local/cuda-11.8
colormap_3dgs=False
mapqr_laneline=False
radar_parser=False

if [ "$#" -eq 4 ] && (($(printf "%.0f" "$4") >= 2)); then
  if (($(printf "%.0f" "$4") > 2)); then
    colormap_3dgs_required=True
  fi
  use_conda=True
elif [ "$#" -eq 3 ] && (($(printf "%.0f" "$3") >= 2)); then
  if (($(printf "%.0f" "$3") > 2)); then
    colormap_3dgs_required=True
  fi
  use_conda=True
else
  colormap_3dgs_required=False
  use_conda=False
fi

if [ -z "$(rosnode list)" ]; then
  roscore &
fi
sleep 2.0

#conda环境控制
# 当前可用环境： reference_postprocess, mapqr, colormap_new
function conda_activate() {
  if [ $use_conda == "True" ]; then
    source activate $1
  fi
}
function conda_deactivate() {
  if [ $use_conda == "True" ]; then
    conda deactivate
  fi
}

function data_check() {
  export LD_LIBRARY_PATH=$work_path/data_check/lib:$LD_LIBRARY_PATH
  cd $work_path/data_check/bin
  ./main $1 $2
}

function parser() {
  # radar
  if [ $radar_parser == "True" ]; then
    export LD_LIBRARY_PATH=$work_path/radar_parser/lib:$LD_LIBRARY_PATH
    cd $work_path/radar_parser/rs_proto
    ./protoc.sh
    cd $work_path/radar_parser/bin
    ./radar_parser_node  $1;
  fi # radar

  # parser
  export LD_LIBRARY_PATH=$work_path/rosbag_parser/lib:$LD_LIBRARY_PATH
  cd $work_path/rosbag_parser/bin
  ./parser_demo $1
}

function slam() {
  # SLAM
  export LD_LIBRARY_PATH=$work_path/slam/lib:$LD_LIBRARY_PATH
  cd $work_path/slam/bin
  ./run_argo_worker "$1"
}

function relocation() {
  # SLAM
  export LD_LIBRARY_PATH=$work_path/relocation/lib:$LD_LIBRARY_PATH
  cd $work_path/relocation/bin
  ./k8s_pipeline_demo "$1" "$2"
}

function parking_postprocess() {
  # parking_postprocess
  export LD_LIBRARY_PATH=$work_path/parking_postprocess/lib:$LD_LIBRARY_PATH
  cd $work_path/parking_postprocess/bin
  case $1 in
  "data_preprocess")
    ./data_preprocess "$2"
    ;;
  "slot_relocation")
    ./slot_relocation --task_file "$2" --gt_path "$3" --range 20
    ;;
  "slot_occupy_detection")
    ./slot_occupy_detection --task_file "$2"
    ;;
  esac
}

function ai_detection() {
  # object detection
  export LD_LIBRARY_PATH=$work_path/reference_ai/build/lib:$LD_LIBRARY_PATH
  export LD_LIBRARY_PATH=$work_path/reference_ai/third_party/tensorrt/x86/TensorRT8.5.2.2/lib:$LD_LIBRARY_PATH
  cd $work_path/reference_ai/bin
  ./ai_detection_offline "$1"
}

function reference_preprocess() {
  # reference_preprocess
  export LD_LIBRARY_PATH=$work_path/reference_preprocess/lib:$LD_LIBRARY_PATH
  cd $work_path/reference_preprocess/bin
  ./reference_preprocess_node $1
}

function reference_postprocess() {
  # reference_postprocess
  export LD_LIBRARY_PATH=$work_path/reference_postprocess/lib:$LD_LIBRARY_PATH
  export LD_LIBRARY_PATH=$work_path/reference_postprocess/postprocess/lib/lib:$LD_LIBRARY_PATH
  cd $work_path/reference_postprocess/rs_proto
  ./protoc.sh
  cd $work_path/reference_postprocess
  python3 sdk_main.py $1
}

function color_map() {
  # color_map
  export LD_LIBRARY_PATH=$work_path/color_map/lib:$LD_LIBRARY_PATH
  cd /home/sti/workspace/color_map/bin
  if [ -n "$2" ]; then
    arg="--task_file $1 --bev_mask $2"
  else
    arg="--task_file $1"
  fi
  ./renderapp $arg
  if [ $colormap_3dgs == "True" ] && [ "$colormap_3dgs_required" == "True" ]; then
    rs_map_optimization $1
  fi
}

function rs_sdk_parking_infer() {
  # rs_sdk_parking_infer
  export LD_LIBRARY_PATH=$work_path/rs_sdk_parking_infer/lib:$LD_LIBRARY_PATH
  cd $work_path/rs_sdk_parking_infer/bin
  arg="--task_file $1"
  ./bev_parking_infer $arg
}

function rs_freespace_infer() {
  # rs_freespace_infer
  export LD_LIBRARY_PATH=$work_path/rs_freespace_infer/lib:$LD_LIBRARY_PATH
  cd $work_path/rs_freespace_infer/bin
  arg="--task_file $1"
  ./freespace_infer $arg
}

function rs_map_optimization() {
  # color_map
  conda_activate colormap_new
  export LD_LIBRARY_PATH=$work_path/rs_map_optimization/lib:$LD_LIBRARY_PATH
  cd /home/sti/workspace/rs_map_optimization/bin
  arg="--task_file $1"
  ./map_optimization $arg
  conda_deactivate colormap_new
}

function rs_road_structure() {
  conda_activate mapqr
  cd /home/sti/workspace/rs_road_structure
  python3 -B ./main.py $1 $2
  conda_deactivate mapqr
}

function err_print() {
  echo -e "\e[1m\e[31m$1\e[0m"
}

function normal_print() {
  echo -e "\e[1m\e[32m$1\e[0m"
}

function warning_print() {
  echo -e "\e[1m\e[33m$1\e[0m"
}

# 启动后处理conda环境
conda_activate reference_postprocess

work_path=$(pwd)
# task_file generate
python3 ./script/create_task_file.py --mode test --data_path $2
task_file="$2/task_file.yaml"
python3 ./script/parser_config_generate.py normal $task_file

# reference modules control
data_check $work_path/rosbag_parser/config/usr_config.yaml $task_file

if [ $? -eq 0 ]; then
  parser $task_file

  ###################模式，可手动配置需要执行或关闭的模块####################
  case "$1" in
  "relocation")
  #对应重定位模式下默认跑的模块
    relocation $task_file $3
    color_map $task_file
    parking_postprocess "slot_relocation" $task_file $3
    parking_postprocess "data_preprocess" $task_file
    parking_postprocess "slot_occupy_detection" $task_file
    ;;

  "parking_only")
  #对应泊车模式下默认跑的模块
    slam $task_file
    color_map $task_file
    rs_sdk_parking_infer $task_file
    parking_postprocess "data_preprocess" $task_file
    parking_postprocess "slot_occupy_detection" $task_file
    ;;

  "driving_only")
   #对应行车模式下默认跑的模块
    slam $task_file
    parking_postprocess "data_preprocess" $task_file
    if [ $mapqr_laneline == "True" ]; then
      python3 $work_path/script/parser_config_generate.py mapqr $task_file
      color_map $task_file mapqr_input
      rs_road_structure $task_file mapqr_input
    fi
    ai_detection $task_file
    reference_preprocess $task_file
    reference_postprocess $task_file
    ;;

  "all")
   #对应模式下默认跑的模块
    slam $task_file
    color_map $task_file
    parking_postprocess "data_preprocess" $task_file
    if [ $mapqr_laneline == "True" ]; then
      python3  $work_path/script/parser_config_generate.py mapqr $task_file
      color_map $task_file mapqr_input
      rs_road_structure $task_file mapqr_input
    fi
    rs_sdk_parking_infer $task_file
    parking_postprocess "slot_occupy_detection" $task_file
    ai_detection $task_file
    reference_preprocess $task_file
    reference_postprocess $task_file
    # rs_freespace_infer $task_file
    ;;
  esac
  #####################################################
fi

conda_deactivate

sudo chmod 777 -R "$2"
sleep 1.0
