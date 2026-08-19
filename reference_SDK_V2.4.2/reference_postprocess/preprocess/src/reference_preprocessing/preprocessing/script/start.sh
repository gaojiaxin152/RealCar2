#!/bin/bash

source devel/setup.bash
currentTimeStamp=0
function get_current_time()
{
    current=`date "+%Y-%m-%d %H:%M:%S"`
    timeStamp=`date -d "$current" +%s` 
    currentTimeStamp=$((timeStamp*1000+10#`date "+%N"`/1000000)) #将current转换为时间戳，精确到毫秒
}
BASEPATH=$(cd `dirname $0`; pwd)


get_current_time
node_name=$currentTimeStamp
roslaunch reference_preprocess preprocess.launch root_path:=$1 node_name:=$node_name
# roslaunch reference_preprocess preprocess_gdb.launch root_path:=$1 node_name:=$node_name
