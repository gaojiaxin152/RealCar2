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


#ifndef PROJECT_PARAMS_LOADER_H
#define PROJECT_PARAMS_LOADER_H

#include <iostream>
#include <string>
#include <pcl/io/pcd_io.h>
#include "yaml-cpp/yaml.h"

namespace robosense
{
class DParamsLoader
{
public:
  DParamsLoader(std::string &config_path);

  ~DParamsLoader();

  inline std::string getTotalPath()
  {
    return total_path_;
  }

  inline bool getSensorIsOn()
  {
    return sensor_is_on_;
  }

  inline bool getGpsIsOn()
  {
    return gps_is_on_;
  }

  inline std::string getLidarTopicPre()
  {
    return lidar_topic_pre_;
  }

  inline std::string getImuTopic()
  {
    return imu_topic_;
  }

  inline double getImuUnitNormalization()
  {
    return imu_angular_vel_unit_normalization_;
  }

  inline int getImuZup()
  {
    return imu_z_up_;
  }

  inline std::string getObdTopic()
  {
    return obd_topic_;
  }

  inline float getObdUnitNormalization()
  {
    return obd_unit_normalization_;
  }

  inline std::string getGpsTopic()
  {
    return gps_topic_;
  }

  inline bool getUseRtkSensor()
  {
    return use_rtk_sensor_;
  }

private:
  std::string config_path_;

  std::string total_path_;

  std::string lidar_topic_pre_;
  std::string imu_topic_;
  std::string obd_topic_;
  std::string gps_topic_;

  bool sensor_is_on_;
  bool gps_is_on_;
  bool use_rtk_sensor_;

  int imu_z_up_;
  double imu_angular_vel_unit_normalization_;
  double obd_unit_normalization_;

  std::string checkPath(std::string ori_path);
};
} // namespace robosense
#endif // PROJECT_PARAMS_LOADER_H
