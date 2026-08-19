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


#ifndef PROJECT_CONFIG_INFO_H
#define PROJECT_CONFIG_INFO_H

#include <vector>
#include <iostream>

namespace robosense
{
struct ConfigPath
{
  std::string config_path;
  std::string key_path;
  std::string netmask;
};

struct DataPath
{
  std::string total_path;
  std::string mapping_path;
  std::string local_laser_path;
  std::string sensor_data_path;
};

struct DataSavePath
{
  std::string folder_path;
  std::string relative_pose_path;
  std::string global_pose_path;
  std::string global_trajectory_path;
  std::string hessian_path;

  std::ofstream relative_pose_txt;
  std::ofstream global_pose_txt;
  std::ofstream hessian_txt;
};

struct SensorConfig
{
  std::string lidar_topic;
  std::string lidar_packets_topic;
  std::string imu_topic;
  std::string obd_topic;
  std::string gps_topic;

  double lidar_type;
  double lidar_height;
  double lidar_pitch_rad;
  double imu_z_up;
  double imu_anglular_vel_unit;
  double obd_unit_normalization;

  SensorConfig()
  {
    lidar_type = 0;
    lidar_height = 0;
    lidar_pitch_rad = 0;
    imu_z_up = 1;
    imu_anglular_vel_unit = 0;
    obd_unit_normalization = 1;
  }
};

struct MappingMode
{
  bool visual_is_on;
  bool sensor_is_on;
  bool lidar_loop_is_on;
  bool odometry_is_on;
  bool rtk_is_on; // high quality gps data for constraint
  bool gps_is_on; // gps for loop search
  bool gpu_is_on;
  bool omp_is_on;
  bool use_rtk_sensor;

  MappingMode()
  {
    visual_is_on = false;
    sensor_is_on = false;
    lidar_loop_is_on = false;
    odometry_is_on = false;
    rtk_is_on = false;
    gps_is_on = false;
    gpu_is_on = false;
    omp_is_on = false;
    use_rtk_sensor = false;
  }
};

struct ConfigInfo
{
  ConfigPath config_path;
  DataPath path;
  SensorConfig sensor;
  MappingMode mode;
};

} // namespace robosense

#endif // PROJECT_CONFIG_INFO_H
