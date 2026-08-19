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

#ifndef LIDAR_DRIVER_APP_H_
#define LIDAR_DRIVER_APP_H_

#include <pcl/point_cloud.h>
#include <pcl/point_types.h>
#include <pcl/common/common.h>
#include <sensor_msgs/PointCloud2.h>
#include <sensor_msgs/PointCloud2.h>
#include "msg/ros/rslidarPacket.h"
#include "msg/ros/rslidarScan.h"
#include "rs_driver/api/lidar_driver.h"

using namespace robosense::lidar;
namespace robosense
{
  struct PointXYZI ///< user defined point type
  {
    double x;
    double y;
    double z;
    double intensity;
  };
  class ParserLidarPackage
  {
  public:
    ParserLidarPackage(std::string lidarType);

    ~ParserLidarPackage()
    {
    }
    pcl::PointCloud<pcl::PointXYZI>::Ptr inputRosMsg(rslidar_msgs::rslidarScan::ConstPtr &msopMsg,
                     rslidar_msgs::rslidarPacket::ConstPtr &difopMsg);

  private:
    void initLidarDriver(std::string lidarType);
    void checkPointCloud(pcl::PointCloud<pcl::PointXYZI>::Ptr &cloud);

    inline PacketMsg toRsMsg(const rslidar_msgs::rslidarPacket &ros_msg)
    {
      int len = ros_msg.data.size();
      PacketMsg rs_msg(len);
      // rs_msg.timestamp = ros_msg.stamp.toSec();
      for (size_t i = 0; i < len; i++)
      {
        rs_msg.packet[i] = std::move(ros_msg.data[i]);
      }
      return rs_msg;
    }
    inline ScanMsg toRsMsg(const rslidar_msgs::rslidarScan &ros_msg)
    {
      ScanMsg rs_msg;
      rs_msg.seq = ros_msg.header.seq;
      rs_msg.timestamp = ros_msg.header.stamp.toSec();

      // rs_msg.parent_frame_id = ros_msg.header.frame_id;
      rs_msg.frame_id = "/lidar_scan";

      for (uint32_t i = 0; i < ros_msg.packets.size(); i++)
      {
        PacketMsg tmp = toRsMsg(ros_msg.packets[i]);
        rs_msg.packets.emplace_back(std::move(tmp));
      }
      return rs_msg;
    }
    robosense::lidar::LidarDriver<pcl::PointXYZI> *driver;
    bool m_init = false;
    std::string model_ = "RS128";

  };

} // namespace robosense

#endif // LIDAR_DRIVER_APP_H_
