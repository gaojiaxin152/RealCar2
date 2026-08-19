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

#ifndef SENSOR_ROS_MSGS_H
#define SENSOR_ROS_MSGS_H
#include <vector>
#include <eigen3/Eigen/Core>
#include <eigen3/Eigen/LU>
#include <eigen3/Eigen/Geometry>
// #include "parser_lidar_package.h"
#include "rs_driver/api/lidar_driver.h"
#include "driver/lidar_driver_app.h"
// #include "utils/ros_utils.h"
#include <nav_msgs/Odometry.h>
#include <sensor_msgs/PointCloud2.h>
#include <sensor_msgs/CompressedImage.h>
#include <sensor_msgs/Imu.h>
#include <sensor_msgs/NavSatFix.h>
#include <sensor_msgs/PointCloud2.h>
#include "msg/ros/miliwave_list.h"
#include "msg/ros/miliwave_msg.h"
#include "msg/ros/rslidarPacket.h"
#include "msg/ros/rslidarScan.h"
// using namespace robosense::lidar;

namespace robosense
{
    namespace reference
    {

        struct calibrationParam
        {
            float x = 0.0;
            float y = 0.0;
            float z = 0.0;
            float roll = 0.0;
            float pitch = 0.0;
            float yaw = 0.0;
            Eigen::Matrix4f matrix = Eigen::Matrix4f::Identity();
        };

        struct sensorMsgs
        {
            std::vector<std::string> topics;
            std::string topic;
            std::vector<std::string> file_names;
            std::string file_name;
            bool is_get = false;
            int merge_to_index = -1;
        };
        struct lidarBaseMsg
        {
            rslidar_msgs::rslidarScan::ConstPtr packet_msg_ptr;
            rslidar_msgs::rslidarPacket::ConstPtr difop_packet_msg_ptr;
            std::string packet_topic;
            std::string difop_packet_topic;
            bool packet_is_get = false;
            bool difop_packet_is_get = false;
            bool map_packet_get = false;
            bool map_difop_get = false;
            bool is_base = false;
            std::string frame_id;
            std::string model = "RS128";
            // rslidar_pointcloud::ParserLidarPackage *driver;
            // robosense::lidar::LidarDriver<pcl::PointXYZI> *driver;
            robosense::ParserLidarPackage *driver;
            calibrationParam calibration;
        };

        struct cameraBaseMsg : sensorMsgs
        {
            sensor_msgs::CompressedImage::Ptr msg_ptr;
            std::string dir_name;
        };

        struct radarBaseMsg : sensorMsgs
        {
            miliwave_msg::miliwave_list::Ptr msg_ptr;
            calibrationParam calibration;
        };

        struct radarMsg : sensorMsgs
        {
            std::vector<radarBaseMsg> msg_ptrs;
        };
        struct lidarMsg : sensorMsgs
        {
            std::vector<lidarBaseMsg> msg_ptrs;
        };
        struct cameraMsg : sensorMsgs
        {
            std::vector<cameraBaseMsg> msg_ptrs;
        };
        struct rtkOdomMsg : sensorMsgs
        {
            nav_msgs::Odometry::Ptr msg_ptr;
        };

        struct carSpeedMsg : sensorMsgs
        {
            nav_msgs::Odometry::Ptr msg_ptr;
        };
        struct imuMsg : sensorMsgs
        {
            sensor_msgs::Imu::Ptr msg_ptr;
        };
        struct gpsMsg : sensorMsgs
        {
            sensor_msgs::NavSatFix::Ptr msg_ptr;
            calibrationParam calibration;
        };
        struct SyncMessage
        {
            radarMsg base_radar;
            lidarMsg lidar;
            cameraMsg camera;
            rtkOdomMsg rtk_odom;
            carSpeedMsg car_speed;
            imuMsg imu;
            gpsMsg gps;
            std::vector<radarMsg> client_radars;
            bool use_rtk_mapping = false;
        };

    } // namespace reference

} // namespace robosense
#endif