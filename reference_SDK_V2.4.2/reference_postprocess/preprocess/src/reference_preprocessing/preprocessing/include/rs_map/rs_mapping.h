#ifndef RS_MAPPING_H
#define RS_MAPPING_H

#include <ros/ros.h>
#include "yaml-cpp/yaml.h"
namespace robosense
{
  class Mapping; // yy
  class RsMapping
  {
  public:
    RsMapping(ros::NodeHandle nh, ros::NodeHandle private_nh, std::string config_path, std::string bag_name = "",
              std::string total_path = "r");
    RsMapping(ros::NodeHandle node, ros::NodeHandle private_nh, YAML::Node& yaml_node, std::string config_path,
              std::string bag_name = "", std::string total_path = "r");
    ~RsMapping();
    void run();

  private:
    std::unique_ptr<Mapping> mapping_;
  };
} // namespace robosense
#endif // RS_MAPPING_H
