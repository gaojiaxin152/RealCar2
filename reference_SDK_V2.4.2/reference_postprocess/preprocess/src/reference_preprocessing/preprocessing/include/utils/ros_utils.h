/******************************************************************************
 * Copyright 2017 RoboSense All rights reserved.
 * Suteng Innovation Technology Co., Ltd. www.robosense.ai

 * This software is provided to you directly by RoboSense and might
 * only be used to access RoboSense LiDAR. Any compilation,
 * modification, exploration, reproduction and redistribution are
 * restricted without RoboSense's prior consent.

 * THIS SOFTWARE IS PROVIDED "AS IS" AND ANY EXPRESSED OR IMPLIED
 * WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES
 * OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
 * DISCLAIMED. IN NO EVENT SHALL ROBOSENSE BE LIABLE FOR ANY DIRECT,
 * INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES
 * (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
 * SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION)
 * HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT,
 * STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING
 * IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
 * POSSIBILITY OF SUCH DAMAGE.
 *****************************************************************************/

#ifndef ROS_UTILS_H
#define ROS_UTILS_H

#include <iostream>

#include <cstdlib>

#include <rosbag/bag.h>
#include <rosbag/view.h>
#include <std_msgs/Int32.h>
#include <std_msgs/String.h>

#include <boost/foreach.hpp>
#include <string>
#include <vector>

#include <nav_msgs/Odometry.h>
#include <sensor_msgs/PointCloud2.h>
#include <sensor_msgs/CompressedImage.h>
#include <sensor_msgs/Imu.h>
#include <sensor_msgs/NavSatFix.h>
#include <sensor_msgs/PointCloud2.h>
// #include <rslidar_msgs/rslidarPacket.h>
// #include <rslidar_msgs/rslidarScan.h>
// // #include "miliwave_msg/miliwave_msg.h"
// // #include "miliwave_msg/miliwave_list.h"
#include <pluginlib/class_list_macros.h>
#include "perceptron.pb.h"
#include "conti_radar.pb.h"
#include "rs_map/data_capturer/data_saver.h"
#include "rs_map/data_capturer/data_capturer.h"

#include "rs_map/common/params_loader.h"

#include <tf/transform_listener.h>
#include <tf/transform_datatypes.h>
#include <tf/transform_broadcaster.h>

#include "rs_map/common_variable/prompt.h"
#include <stdio.h>
#include <iostream>
#include "perceptron.pb.h"
#include "localization.pb.h"
#include "conti_radar.pb.h"
#include "utils/transform.h"
#include "sensor_parser/sensor_ros_msgs.hpp"

#include "rs_perception/common/basic_type/object.h"
#include "rs_perception/common/basic_type/basic_types.h"
using namespace robosense::perception;

namespace robosense
{
    namespace reference
    {
        void tfPerceptionWithGlobal(robosense::reference::PerceptronSet *lidar_set,
                                    robosense::reference::localization::Pose *pose,
                                    bool is_global);

        void genDifopMsg(rslidar_msgs::rslidarPacket::ConstPtr &difop_msg, rosbag::View &view);
        void genPoseMsg(std::vector<double> pose_vec, nav_msgs::Odometry &pub_pose);
        void reverseGenerateMiliwaveObj(miliwave_msg::miliwave_list &pre_list_msg, miliwave_msg::miliwave_list &list_msg, float angle_z);
        void generateMiliwaveObjWithPre(miliwave_msg::miliwave_list &pre_list_msg,
                                        miliwave_msg::miliwave_list &list_msg,
                                        double lidar_diff,
                                        float angle_z);
        void addSyncMiliwave(rosbag::View &view, double stamp, robosense::reference::drivers::ContiRadar *radar_objs, int curren_frame);
        void addRadarMsg(robosense::reference::drivers::ContiRadar &radar_objs,
                         miliwave_msg::miliwave_list &list_msg,
                         int &curren_frame,
                         miliwave_msg::miliwave_list &pre_miliwave_msgs);
        void addRadarMsg(robosense::reference::drivers::ContiRadar &radar_objs,
                         miliwave_msg::miliwave_list &list_msg,
                         int &curren_frame,
                         Eigen::Matrix4f tf_matrix);
        void readTopicParam(std::string path, std::string data_path, SyncMessage &sync_msg);

        void setRadarDefaultSize(miliwave_msg::miliwave_list &list_msg,
                                 int i);

        bool getParam(std::string paraName, std::vector<std::string> &param);
        bool getParam(std::string paraName, std::string &param);
        void setParam(std::string paraName, std::vector<std::string> param);
        void setParam(std::string paraName, std::string param);
        void transformRadarMsg(miliwave_msg::miliwave_list &radar_list,
                        int radar_index,
                        robosense::reference::calibrationParam calibration);
        void protoObj2perceptObj(robosense::reference::PerceptronSet &set,
                                 std::vector<Object::Ptr> &perceptions,
                                 Eigen::Matrix4f matrix);
        PerceptronSet *perceptSetTransform(nav_msgs::Odometry &pub_pose,
                                    robosense::reference::PerceptronSet *local_set,
                                    robosense::reference::PerceptronSet *global_set,
                                    float linear_x);
        PerceptronSet *
        genRosMessages(std::vector<Object::Ptr> &objects,
                       double stamp, PerceptronSet *pSet, float speed,
                       int frame_num);

    } // namespace reference
} // namespace robosense

#endif // ROS_UTILS_H
