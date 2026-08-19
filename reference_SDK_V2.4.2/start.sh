#!/bin/bash

# 修改日期： 2024年4月17日
# 判断是否使用超级管理员权限运行脚本
#if [[ $EUID -ne 0 ]]; then
#  echo 'This script must be run as root!'
#  exit 1
#fi
: '
运行命令:
start.sh ${数据地址（bag文件的上一层）}
'

# 是否通过docker执行
is_docker_run=true
: '
false: 本地执行
true: docker执行
'

# 请根据实际修改
docker_image=rs_aio_cu118:2.5

# 行泊模式配置
mode="all"
: '
"all": padking&driving
"driving_only": driving only
"parking_only": parking only
"relocation": 重定位
'

function err_print() {
  echo -e "\e[1m\e[31m$1\e[0m"
}

if $is_docker_run; then
  # 数据路径
  data_list=""
  for i in "$@"; do
    if [ $# -gt 0 ]; then
      if [ ! -e $i ]; then
        err_print "$i doesn't exit!!"
        exit 1
      fi
      data_list="$data_list -v $i:$i"
    else
      err_print "please input data as required!!!"
    fi
  done

  # 可执行文件地址
  workspace=$(pwd)

  count=0
  for container in $(docker ps --format="{{.Image}}"); do
    if [ "$container" == "$docker_image" ]; then
      count=$(expr $count + 1)
    fi
  done

  # 删除所有已停止的 Docker 容器
  containers=$(docker ps -a | grep rs_aio_cu118 | grep Exited |awk '{print $1}')
  if [ ! -z "$containers" ]; then
    docker rm $containers
  fi
  echo -e "\e[1m\e[32m----------$count Robosense_parking_docker_container(s) in run, creating a new one for current task!----------\e[0m"

  docker run -it --privileged --gpus all \
    -e NVIDIA_VISIBLE_DEVICES=all \
    -e NVIDIA_DRIVER_CAPABILITIES=all \
    -v "$workspace":/home/sti/workspace \
    -v /dev/aks/:/dev/aks/ \
    -v /tmp:/tmp \
    $data_list \
    --network=host \
    --name rs_reference"$(date +20%y%m%d-%H%M%S)" \
    $docker_image \
    /bin/bash \
    -c "cd /home/sti/workspace; \
        ulimit -c 0; \
        ./batch.sh $mode ${docker_image: -3} $*;"
else
  workspace=$(pwd)
  if [ ! -e "/home/sti/workspace" ]; then
    sudo ln -s $workspace /home/sti/workspace
  fi
  cd /home/sti/workspace
  ./batch.sh $mode ${docker_image: -3} "$@"
fi
