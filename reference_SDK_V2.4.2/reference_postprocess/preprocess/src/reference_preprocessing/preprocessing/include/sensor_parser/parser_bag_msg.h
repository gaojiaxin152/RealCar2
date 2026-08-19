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

#ifndef PARSERBAGMSG_H_
#define PARSERBAGMSG_H_
#include "utils/utils.h"
#include "utils/ros_utils.h"

#include <opencv2/highgui/highgui.hpp>
#include <opencv2/opencv.hpp>
#include <cv_bridge/cv_bridge.h>
#include <thread>
#include <tuple>
#include <stdio.h>
#include <sys/io.h>
// #include "parser_lidar_package.h"
#include <mutex>
#include <sys/types.h>
#include <sys/stat.h>
#include <fcntl.h>
#include <iostream>
#include <algorithm>
#include <vector>
#include <sstream>
#include <utility> // std::pair, std::make_pair

#include "perception/rs_perception_app.h"
#include "rs_map/rs_frontend_offline.h"
#include "rs_map/rs_mapping.h"
#include "rs_map/data_capturer/data_saver.h"
#include "rs_map/data_capturer/data_capturer.h"

// #include "common/params_loader.h"
#include "utils/utils.h"
#include "utils/ros_utils.h"
// #include "common_variable/prompt.h"
#include "rs_map/gps.h"
#include "connection/rs_socket.h"
#include "parser_bag.h"
#include "crop_box_rm_groud.h"
#include "rs_rosparam/rs_rosparam.h"
#include "global_param/global_paramter.h"
#include "sensor_parser/parser_bag_msg.h"
#include "algorithm/kdtree/kdtree.h"

#define foreach BOOST_FOREACH
struct RawMsgs
{
  /* data */
  std::vector<rosbag::MessageInstance> imu_raw_msgs;
  std::vector<rosbag::MessageInstance> rtkRawMsgs;
  std::vector<rosbag::MessageInstance> gpsRawMsgs;
  // std::vector<rosbag::MessageInstance> gpsRawMsgs;
  std::vector<rosbag::MessageInstance> lidarRawMsgs;
  std::vector<std::vector<rosbag::MessageInstance>> radar_raw_msgs;
  std::vector<std::vector<rosbag::MessageInstance>> cameraRawMsgs;
  std::vector<std::vector<rosbag::MessageInstance>> other_lidar_raw_msgs;
  std::vector<std::vector<rosbag::MessageInstance>> other_lidar_difop_raw_msgs;

  std::vector<std::vector<double>> radar_stamps;
  std::vector<std::vector<double>> cameraStamps;
  std::vector<std::vector<double>> other_lidar_difop_stamps;
  std::vector<std::vector<double>> other_lidar_stamps;
  std::vector<double> lidar_stamps;

  // std::vector<std::vector<rosbag::MessageInstance>> clientradar_raw_msgs;

  // std::vector<rosbag::MessageInstance> imu_raw_msgs;
};

namespace robosense
{

  class ParserBagMsg
  {
  public:
    //
    ParserBagMsg(const std::string &bagPath, const std::string &bagName);
    ~ParserBagMsg();
    void parserMsg();
    void regRTKMsgCallBack(const std::function<void(const nav_msgs::Odometry::Ptr &)> &cb)
    {
      RTK_msg_callback_ = cb;
    };
    // void regIMUMsgCallBack();
    void regGPSMsgCallBack(const std::function<void(const sensor_msgs::NavSatFix::Ptr &)> &cb)
    {
      GPS_msg_callback_ = cb;
    };
    void regLidarMsgCallBack(const std::function<void(rslidar_msgs::rslidarScan::ConstPtr &,
                                                      rslidar_msgs::rslidarPacket::ConstPtr &,
                                                      int lidarIdx)> &cb)
    {
      Lidar_callback_ = cb;
    };
    void regRadarMsgCallBack(const std::function<void(miliwave_msg::miliwave_list::Ptr &, int radarIdx)> &cb)
    {
      radar_callback_ = cb;
    };
    void regParserDoneCallBack(const std::function<void()> &cb)
    {
      parser_done_callback_ = cb;
    };

    void inputLidarStamp(double stamp);
    std::vector<sensor_msgs::CompressedImage::Ptr> findCameraMsg(int index, double stamp);

    std::vector<std::pair<rslidar_msgs::rslidarScan::ConstPtr,
                         rslidar_msgs::rslidarPacket::ConstPtr>>
    findLidarMsg(int index, double stamp);

  private:
    // std::unique_ptr<robosense::ParserBagMsgBase> parserBasePtr_;
    //
    rosbag::Bag *bag_ptr_;
    std::unique_ptr<rosbag::View> view_ptr_;
    std::vector<std::vector<int>> camera_idx_vecs_;
    std::vector<std::vector<int>> ohter_lidar_idx_vecs_;
    std::vector<std::string> m_topics;
    SyncMessage sync_msg_;
    RawMsgs raw_msgs_;

    std::function<void(const nav_msgs::Odometry::Ptr &)> RTK_msg_callback_;
    std::function<void(const sensor_msgs::NavSatFix::Ptr &)> GPS_msg_callback_;
    std::function<void(rslidar_msgs::rslidarScan::ConstPtr &,
                       rslidar_msgs::rslidarPacket::ConstPtr &,
                       int lidarIdx)>
        Lidar_callback_;
    std::function<void(miliwave_msg::miliwave_list::Ptr &, int radarIdx)> radar_callback_;
    std::function<void()> parser_done_callback_;
    std::thread search_radar_thread_;
    bool first_ready_ = false;
    void initBag(const std::string &bagPath);
    void initParserSensors();
    bool checkLidarMsg();

    bool checkTopics();
    bool checkBaseLidarMsg();
    void msgSplit();
    void searchCameraMsg();
    void searchRadarMsg(); // 使用kdtree寻找最近的Radar Msg
    void searchOtherLidarMsg();

    template <typename PointT>
    void parserOneMsg(const std::string &inputTopic,
                      const rosbag::MessageInstance &m,
                      PointT &outPutMsg)
    {
      if (m.getTopic() == inputTopic)
      {
        // outPutMsg = *m.instantiate<PointT>();
        // if(inputTopic == "")
      }
    }
    void inputOneMsg(const std::string &inputTopic,
                     const rosbag::MessageInstance &m,
                     std::vector<rosbag::MessageInstance> &msgs)
    {
      if (m.getTopic() == inputTopic)
      {
        msgs.emplace_back(m);
      }
    }
    template <typename PointT>
    void inputOneMsgTime(const std::string &inputTopic,
                         const rosbag::MessageInstance &m,
                         std::vector<double> &msgs)
    {
      if (m.getTopic() == inputTopic)
      {
        msgs.emplace_back(m.instantiate<PointT>()->header.stamp.toSec());
      }
    }
  };

} // namespace robosense
#endif
