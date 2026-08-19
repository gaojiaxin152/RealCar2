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

#pragma once
#include <deque>
#include <thread>
#include <mutex>
#include <pcl/io/io.h>
#include <pcl/common/transforms.h>
#include <eigen3/Eigen/Core>
namespace robosense
{
namespace motion_compensation
{
typedef Eigen::Matrix<double, 6, 1> mcVector6d;

enum class LidarType
{
  Mechnical = 0,
  Mems
};

enum class CompensationType
{
  BackCompensation = 0,
  FrontCompensation
};

typedef struct mcLidarMsg
{
public:
  mcLidarMsg()
  {
    timeStamp = 0.0;
    lidarPointer.reset(new pcl::PointCloud<pcl::PointXYZI>);
    lidarType = LidarType::Mechnical;
    compensationType = CompensationType::BackCompensation;
    is_order_set_ = false;
  }

  mcLidarMsg(const double& time_stamp, const pcl::PointCloud<pcl::PointXYZI>::ConstPtr& lidar_pointer,
             const LidarType& lidar_type, const CompensationType& compensation_type)
  {
    timeStamp = time_stamp;
    lidarPointer = lidar_pointer;
    lidarType = lidar_type;
    compensationType = compensation_type;
    is_order_set_ = false;
  }

  mcLidarMsg(const double& time_stamp, const pcl::PointCloud<pcl::PointXYZI>::ConstPtr& lidar_pointer,
             const LidarType& lidar_type, const CompensationType& compensation_type, const bool& save_by_col)
  {
    timeStamp = time_stamp;
    lidarPointer = lidar_pointer;
    lidarType = lidar_type;
    compensationType = compensation_type;
    save_by_col_ = save_by_col;
    is_order_set_ = true;
  }

  bool getOrderSet() const
  {
    return is_order_set_;
  }

public:
  double timeStamp;
  pcl::PointCloud<pcl::PointXYZI>::ConstPtr lidarPointer;
  LidarType lidarType;
  CompensationType compensationType;
  bool save_by_col_;

private:
  bool is_order_set_;
} mcLidarMsg;

typedef struct mcImuMsg
{
public:
  mcImuMsg()
  {
    timeStamp = 0.0;
    angular_vel = Eigen::Vector3d(0, 0, 0);
    linear_acc = Eigen::Vector3d(0, 0, 0);
  }

  mcImuMsg(double time_stamp, Eigen::Vector3d vangular, Eigen::Vector3d alinear)
  {
    timeStamp = time_stamp;
    angular_vel = vangular;
    linear_acc = alinear;
  }

  double timeStamp;
  Eigen::Vector3d angular_vel;
  Eigen::Vector3d linear_acc;
} mcImuMsg;

typedef struct mcOdomMsg
{
public:
  mcOdomMsg()
  {
    timeStamp = 0.0;
    linear_vel = Eigen::Vector3d(0, 0, 0);
  }

  mcOdomMsg(double time_stamp, Eigen::Vector3d vlinear)
  {
    timeStamp = time_stamp;
    linear_vel = vlinear;
  }

  double timeStamp;
  Eigen::Vector3d linear_vel;
} mcOdomMsg;

class MotionCompensationImpl;
class MotionCompensation
{
public:
  /**
   * @brief this is MotionCompensation construct function
   * @param[in] t_i2l: (x y z roll pitch yaw) from imu to lidar
   * @param[in] t_c2l: (x y z roll pitch yaw) from odom to lidar
   * @return NULL
   */
  MotionCompensation(const mcVector6d& t_i2l = mcVector6d::Zero(), const mcVector6d& t_c2l = mcVector6d::Zero());
  ~MotionCompensation() = default;

public:
  /**
   * @brief this is setCalibration function for online calibration
   * @param[in] t_i2l: (x y z roll pitch yaw) from imu to lidar
   * @param[in] t_c2l: (x y z roll pitch yaw) from odom to lidar
   * @return NULL
   */
  void setCalibrationParameter(const mcVector6d& t_i2l, const mcVector6d& t_c2l);

public:
  /**
   * @brief this is getCorrectCloud function by means of Multi Imu & Odom msgs
   * @param[in] raw_cloud: origion mcLidarMsg
   * @param[in] correct_cloud: reference of correct_cloud
   * @param[in] imu_msgs: multi imu_msgs(wx,wy,wz)(rad/s) in IMU frame between last lidar frame & current lidar frame
   * @param[in] current_pose: multi Odom_msgs(vx,vy,vz)(m/s) in body frame between last lidar frame & current lidar
   * frame
   * @param[in] lidar_diff_time: (1/lidar_frequency)(s)
   * @return NULL
   */
  void getCorrectCloud(const mcLidarMsg& raw_cloud, pcl::PointCloud<pcl::PointXYZI>::Ptr& correct_cloud,
                       std::deque<mcImuMsg>& imu_msgs, std::deque<mcOdomMsg>& odom_msgs, const double lidar_diff_time);

  /**
   * @brief this is getCorrectCloud function by means of 3D pose
   * @param[in] raw_cloud: origion mcLidarMsg
   * @param[in] correct_cloud: reference of correct_cloud
   * @param[in] pre_tf: previous_pose from localization/mapping
   * @param[in] cur_tf: current_pose from localization/mapping
   * @return NULL
   */
  void getCorrectCloud(const mcLidarMsg& raw_cloud, pcl::PointCloud<pcl::PointXYZI>::Ptr& correct_cloud,
                       Eigen::Matrix4d& pre_tf, Eigen::Matrix4d& cur_tf);

  /**
   * @brief this is getCorrectCloud function by means of 3D body veloity
   * @param[in] raw_cloud: origion mcLidarMsg
   * @param[in] correct_cloud: reference of correct_cloud
   * @param[in] cur_linear_vel: cur_body_linear_vel from Odom(vx,vy,vz)(m/s)
   * @param[in] cur_angular_vel: cur_angular_vel from IMU(wx,wy,wz)(rad/s)
   * @param[in] lidar_diff_time: (1/lidar_frequency)(s)
   * @return NULL
   */
  void getCorrectCloud(const mcLidarMsg& raw_cloud, pcl::PointCloud<pcl::PointXYZI>::Ptr& correct_cloud,
                       const Eigen::Vector3d& cur_linear_vel, const Eigen::Vector3d& cur_angular_vel,
                       const double& lidar_diff_time);

  /**
   * @brief this is getCorrectCloud function by means of 3D global veloity
   * @param[in] raw_cloud: origion mcLidarMsg
   * @param[in] correct_cloud: reference of correct_cloud
   * @param[in] cur_global_linear_vel: cur_global_linear_vel from localization/mapping(vx,vy,vz)(m/s)
   * @param[in] cur_angular_vel: cur_angular_vel from IMU(wx,wy,wz)(rad/s)
   * @param[in] cur_global_angle: cur_global_angle from localization/mapping(roll,pitch,yaw)(rad)
   * @param[in] lidar_diff_time: (1/lidar_frequency)(s)
   * @return NULL
   */
  void getCorrectCloud(const mcLidarMsg& raw_cloud, pcl::PointCloud<pcl::PointXYZI>::Ptr& correct_cloud,
                       const Eigen::Vector3d& cur_global_linear_vel, const Eigen::Vector3d& cur_angular_vel,
                       const Eigen::Vector3d& cur_global_angle, double& lidar_diff_time);

private:
  std::shared_ptr<MotionCompensationImpl> pimpl_;
};
}
typedef motion_compensation::LidarType LidarType;
typedef motion_compensation::CompensationType CompensationType;
typedef motion_compensation::mcVector6d mcVector6d;
}