#ifndef RS_FRONTEND_OFFLINE_H
#define RS_FRONTEND_OFFLINE_H

#include <ros/ros.h>
#include <functional>
#include "yaml-cpp/yaml.h"
#include <pcl_conversions/pcl_conversions.h>

namespace robosense
{
  class FrontEndOffline; // yingying
  class RsFrontEndOffline
  {
  public:
    RsFrontEndOffline(ros::NodeHandle nh, ros::NodeHandle private_nh, std::string config_path, std::string bag_name = "",
                      std::string total_path = "r");
    RsFrontEndOffline(ros::NodeHandle nh, ros::NodeHandle private_nh, YAML::Node& yaml_node, std::string config_path,
                      std::string bag_name = "", std::string total_path = "r");
    ~RsFrontEndOffline();
    void run();
    void setCallback(
        const std::function<void(pcl::PointCloud<pcl::PointXYZI>::Ptr&, pcl::PointCloud<pcl::PointXYZI>::Ptr&)>& cb1);

  private:
    std::unique_ptr<FrontEndOffline> frontend_offline_;
    std::function<void(pcl::PointCloud<pcl::PointXYZI>::Ptr&, pcl::PointCloud<pcl::PointXYZI>::Ptr&)>
      cloud_and_pose_callback_;
  };
} // namespace robosense
#endif // RS_FRONTEND_OFFLINE_H
