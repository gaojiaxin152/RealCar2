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

#ifndef PROJECT_DATA_CAPTURER_H
#define PROJECT_DATA_CAPTURER_H

#include <ros/ros.h>
#include <sensor_msgs/PointCloud2.h>
#include <sensor_msgs/NavSatFix.h>
#include <sensor_msgs/Imu.h>
#include <nav_msgs/Odometry.h>

#include <message_filters/subscriber.h>
#include <message_filters/time_synchronizer.h>
#include <message_filters/sync_policies/approximate_time.h>
#include <message_filters/synchronizer.h>

#include <tf/transform_datatypes.h>

#include "rs_map/gps/gps_process.h"

#include "rs_map/common/params_loader.h"
#include "rs_map/common/data_publisher.h"
#include "rs_map/common/common_function.h"
#include "rs_map/common_variable/prompt.h"
#include "rs_map/common_variable/map_point_type.h"
#include "rs_map/common_variable/config_info.h"
#include "rs_map/common_variable/sensor_info.h"
// #include "reference-pre/perceptron.pb.h"
// #include "reference-pre/preprocessing/conti_radar.pb.h"
// #include "reference-pre/preprocessing/rs_imu.pb.h"
// #include "reference-pre/preprocessing/rs_camera.pb.h"
// #include "reference-pre/preprocessing/rs_gnss.pb.h"
// #include "reference-pre/preprocessing/rs_odom.pb.h"
namespace robosense
{
  class DDataCapturer
  {
  public:
    DDataCapturer(ros::NodeHandle node,
                  ros::NodeHandle private_nh,
                  std::string config_path,
                  std::string output_path);
    DDataCapturer(ros::NodeHandle node, ros::NodeHandle private_nh, std::string config_path);
    DDataCapturer(std::string config_path, std::string output_path);
    ~DDataCapturer();
    void lidarCallback(const sensor_msgs::PointCloud2 &points_msg);

    void inputGPSMsg(const sensor_msgs::NavSatFix::Ptr &gps_msg);

    void sensorCallback(const sensor_msgs::ImuConstPtr &imu_msg, const nav_msgs::OdometryConstPtr &vel_msg);

    void inputOdomMsg(const nav_msgs::Odometry::Ptr &odom_msg);

    // void inputGPS(robosense::sensor::Gnss &gps_msg);
    // void inputRTKOdom(robosense::sensor::Odom &odom_msg);
    // void inputImu(robosense::sensor::Imu &imu_msg);
    pcl::PointCloud<pcl::PointXYZI>::Ptr pointcloudCorrection(const pcl::PointCloud<pcl::PointXYZI>::Ptr &raw_cloud, const double &pre_linear_vel,
                                                              const double &cur_linear_vel, const double &cur_angular_vel,
                                                              double &lidar_diff_time);

  private:
    std::unique_ptr<DCommonFunction> commonFunction;
    std::unique_ptr<DDataPublisher> dataPublisher;
    std::unique_ptr<DGpsProcess> gpsProcess;

    ros::Publisher pub_correct_points_;
    ros::Publisher pub_gps_trajectory_;

    ros::Subscriber sub_gps_;
    ros::Subscriber sub_rslidar_;

    ConfigInfo configInfo_;

    SensorVar sensorVar_;

    GpsDataInfo gpsDataInfo_;

    std::string save_ori_sensor_data_path_;
    std::string output_path_;
    std::ofstream save_sensor_data_txt_;

    std::string data_info_path_;
    std::ofstream data_info_txt_;

    typedef message_filters::sync_policies::ApproximateTime<sensor_msgs::Imu, nav_msgs::Odometry> MySyncPolicy;
    typedef message_filters::Synchronizer<MySyncPolicy> Sync;
    boost::shared_ptr<Sync> sync_;
    message_filters::Subscriber<sensor_msgs::Imu> sub_imu_;
    message_filters::Subscriber<nav_msgs::Odometry> sub_obd_;

    double pre_pose_x;
    double pre_pose_y;
    double cur_pose_x;
    double cur_pose_y;
    double cur_speed_x;
    double cur_speed_y;
    double cur_odom_time;
    double pre_odom_time;
    bool is_first_odom_msg;
    //////////////////////////////////////////////////////////////////////////

    void loadParams();
    void recordDataInfo();

    double getMotionDirection(const double &vector_pre_to_cur_x, const double &vector_pre_to_cur_y, const double &cur_yaw);
  };


} // namespace robosense
  Eigen::Matrix4f yawToMatrix(const double& pose_yaw);
  std::vector<double> matrixToPoseEular(Eigen::Matrix4f& cur_tf);
  double calYawDiffFromSecondToFirst(const double first_yaw, const double second_yaw);

#endif // PROJECT_DATA_CAPTURER_H
