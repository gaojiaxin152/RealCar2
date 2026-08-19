#ifndef RS_MAP_GENERATE_H
#define RS_MAP_GENERATE_H

#include <ros/ros.h>
#include <functional>
#include "yaml-cpp/yaml.h"
#include <pcl_conversions/pcl_conversions.h>
namespace robosense
{
  class MapGenerate;
  class RsMapGenerate
  {
  public:
    RsMapGenerate(ros::NodeHandle nh, ros::NodeHandle private_nh, std::string config_path, std::string bag_name = "",
                  std::string total_path = "r");
    RsMapGenerate(ros::NodeHandle nh, ros::NodeHandle private_nh, YAML::Node& yaml_node, std::string config_path,
                  std::string bag_name = "", std::string total_path = "r");
    ~RsMapGenerate();
    void run();
    void setCallback(const std::function<void(pcl::PointCloud<pcl::PointXYZI>::Ptr &,
                                              pcl::PointCloud<pcl::PointXYZI>::Ptr &, std::vector<double> &)> &cb1);

  private:
    std::unique_ptr<MapGenerate> mapGenerate_;
    std::function<void(pcl::PointCloud<pcl::PointXYZI>::Ptr &, pcl::PointCloud<pcl::PointXYZI>::Ptr &,
                       std::vector<double> &)>
        cloud_and_pose_callback_;
  };
} // namespace robosense
#endif // RS_MAPPING_H
