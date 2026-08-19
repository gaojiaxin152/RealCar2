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


#ifndef PROJECT_SENSOR_INFO_H
#define PROJECT_SENSOR_INFO_H

#include <vector>

namespace robosense
{
struct SensorVar
{
  double imu_angular_vel;
  double cur_linear_vel;
  double pre_linear_vel;
  double cur_yaw;
  double pre_yaw;
  double yaw_diff;
  double pre_time;
  double cur_time;
  double time_diff;

  SensorVar()
  {
    imu_angular_vel = 0;
    cur_linear_vel = 0;
    pre_linear_vel = 0;
    cur_yaw = 0;
    pre_yaw = 0;
    yaw_diff = 0;
    pre_time = 0;
    cur_time = 0;
    time_diff = 0;
  }
};

struct CaliInfo
{
  bool has_cali_info;
  double t_x;
  double t_y;
  double t_z;
  Eigen::Quaterniond q;
  Eigen::Matrix4f tf_lidar_to_rtk;

  CaliInfo()
  {
    has_cali_info = false;
    t_x = 0;
    t_y = 0;
    t_z = 0;
    q.w() = 1;
    q.x() = 0;
    q.y() = 0;
    q.z() = 0;
    tf_lidar_to_rtk = Eigen::Matrix4f::Identity();
  }
};

struct GpsData
{
  int add_gps_constraint;
  int add_gps_z_constraint;
  Eigen::Vector3d point_xyz;
  Eigen::Vector3d gps_hessian;
  Pxyz gps_point;
  GpsData()
  {
    add_gps_constraint = 0;
    add_gps_z_constraint = 0;
    point_xyz = { 0, 0, 0 };
    gps_hessian = { 0.01, 0.01, 0.005 };
    gps_point.x = 0;
    gps_point.y = 0;
    gps_point.z = 0;
  }
};

struct GpsDataInfo
{
  CloudPxyz gps_trajectory;
  Eigen::Matrix3d gps_cov;
  Eigen::Matrix3d gps_hessian;
  int gps_status;
  GpsDataInfo()
  {
    gps_cov = Eigen::Matrix3d::Identity();
    gps_hessian = Eigen::Matrix3d::Identity();
    gps_status = 0;
  }
};

}  // namespace robosense

#endif  // PROJECT_SENSOR_INFO_H
