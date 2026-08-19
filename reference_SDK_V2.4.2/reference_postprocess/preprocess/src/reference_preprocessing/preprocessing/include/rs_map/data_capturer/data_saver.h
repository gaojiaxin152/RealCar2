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


#ifndef PROJECT_DATA_SAVER_H
#define PROJECT_DATA_SAVER_H

#include <ros/ros.h>
#include <sensor_msgs/PointCloud2.h>

#include "rs_map/common/params_loader.h" 
#include "rs_map/common/common_function.h"
#include "rs_map/common_variable/prompt.h"
#include "rs_map/common_variable/map_point_type.h"

namespace robosense
{
class DDataSaver
{
public:
DDataSaver(ros::NodeHandle node,
 ros::NodeHandle private_nh,
 std::string config_path, 
 std::string output_path
);
  DDataSaver(ros::NodeHandle node, ros::NodeHandle private_nh, std::string config_path);
  DDataSaver(std::string config_path, std::string output_path);
  ~DDataSaver();
  void saveLocalLaserPCD(CloudPxyzIPtr &correct_cloud,
                                      double timestamp);
  void addMarkToRslidarData(CloudPxyzIPtr& cloud);
  void saveLocalPcdbin(CloudPxyzIPtr &correct_cloud, double stamp);

private:
  std::unique_ptr<DCommonFunction> commonFunction;

  ros::Subscriber sub_correct_rslidar_;

  std::string config_path_;
  std::string output_path_;

  std::string correct_lidar_topic_;

  std::string save_total_data_path_;
  std::string save_local_laser_path_;
  std::string save_total_frame_path_;
  std::string save_ref_total_frame_path_;

  std::ofstream save_total_frame_txt_;
  std::ofstream save_ref_total_frame_txt_;

  int frame_num_;
  int total_frame_num_;
  int local_pcdbin_frame_ = 0;

  double cur_time_;

  int mark_first_p = 0;
  int mark_second_p = 0;
  float mark_first_value = 0.0;
  float mark_second_value = 0.0;
  //////////////////////////////////////////////////////////////////////////

  void loadParams();

};
}  // namespace robosense

#endif  // PROJECT_DATA_SAVER_H
