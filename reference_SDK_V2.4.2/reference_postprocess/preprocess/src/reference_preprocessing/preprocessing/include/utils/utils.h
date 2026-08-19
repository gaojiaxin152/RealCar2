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

#ifndef UTILS_H
#define UTILS_H

#define RS_STD_THREAD_SLEEP(MS) std::this_thread::sleep_for(std::chrono::milliseconds(MS))

#include <iostream>

#include <cstdlib>
#include <pcl/filters/statistical_outlier_removal.h>
#include <pcl/filters/conditional_removal.h>
#include <pcl/filters/crop_box.h>
#include <pcl/filters/extract_indices.h>
#include <string>
#include <vector>
#include <unistd.h>
#include <yaml-cpp/yaml.h>
#include <chrono>
#include <math.h>
#include <stdlib.h>
#include <thread>
#include <stdio.h>
#include <map>
#include <boost/filesystem.hpp>
#include "google/protobuf/io/coded_stream.h"
#include "google/protobuf/io/zero_copy_stream_impl.h"
#include "rs_map/common_variable/prompt.h"
#include "localization.pb.h"
#include "perceptron.pb.h"
#include "conti_radar.pb.h"
#include "rs_map/common/params_loader.h"
#include "conti_radar.pb.h"
#include "pointcloud.pb.h"
#include "utils/transform.h"

#include "rs_driver/api/lidar_driver.h"

namespace robosense
{
    namespace reference
    {

        void tfPerceptionWithGlobal(robosense::reference::PerceptronSet *lidar_set,
                                    robosense::reference::localization::Pose *pose,
                                    bool is_global);
        void tfRadarWithGlobal(robosense::reference::drivers::ContiRadar *radar_objs,
                               bool is_global);
        void tfRadarWithCalibration(robosense::reference::drivers::ContiRadar *radar_objs, float x, float y, float yaw);

        void setLidarResultSourceType(robosense::reference::PerceptronSet *lidar_set, int lidar_type);

        void statisticalOutlierFilter(const pcl::PointCloud<pcl::PointXYZI>::Ptr in_cloud_ptr,
                                      pcl::PointCloud<pcl::PointXYZI>::Ptr out_cloud_ptr,
                                      const int &nearby_point_num);
        // 科学计数法字符串转double
        double parseNumber(const char *s);

        std::string filterSpace(std::string &src);

        void split(const std::string &src, const std::string &separator, std::vector<std::string> &dest);

        bool readTxt(std::string &txt_path, std::vector<std::vector<double>> &results);

        std::vector<std::string> getFiles(std::string path,
                                          std::string exd);

        Eigen::Matrix4f poseToMatrix(const float &pose_x, const float &pose_y, const float &pose_z,
                                     const float &pose_roll, const float &pose_pitch, const float &pose_yaw);
        bool saveRadarMsgWithMsg(std::string path,
                                 robosense::reference::drivers::AllRadarInfos radar_msg);
        void BLHToXYZ(double latitude, double longitude, double height,
                      double &x, double &y, double &z);
        void savePCD(std::string save_path,
                     pcl::PointCloud<pcl::PointXYZI>::Ptr &in_cloud_ptr, bool is_save = true);
        pcl::PointCloud<pcl::PointXYZI>::Ptr loadPCD(std::string path);
        std::vector<std::string> loadPCDFiles(std::string pcd_path);
        robosense::reference::AllPerceptronSets *loadPerceptResult(std::string path);
        std::vector<int> markNaNCloud(pcl::PointCloud<pcl::PointXYZI>::Ptr in_cloud_ptr,
                                      float yaw, float l, float w, float h, float x, float y, float z,
                                      pcl::PointCloud<pcl::PointXYZI>::Ptr out_cloud_ptr, bool is_negative);
        // pcl::PointCloud<pcl::PointXYZI>::Ptr getGroundCloud(pcl::PointCloud<pcl::PointXYZI>::Ptr &input);

        void removeFolder(std::string path);
        void saveMarkToFile(std::string path, std::map<int, int> mark_map, bool is_close);
        void loadMarkWithFile(std::string path, std::map<int, int> &mark_map);
        void lineToStdMap(std::string line, std::map<int, int> &res_map);
        bool readSensorTxt(std::string &txt_path, std::vector<std::vector<double>> &results);
        void saveProtoPCD(pcl::PointCloud<pcl::PointXYZI>::Ptr &cloud,
                          robosense::reference::sensors::AllPointCloud &allCloud,
                          int frame,
                          double timeSec);
        template <typename T>
        void saveProto(std::string path, T &proto);
        void saveProto(std::string path, robosense::reference::sensors::AllPointCloud &proto);
        std::vector<int> toOriCloudIndices(std::vector<int> &oriCloudIndices,
                                           std::vector<int> &cloudIndices);
        bool checkCloudSize(pcl::PointCloud<pcl::PointXYZI>::Ptr &cloud, std::string type);
        void cloudMark(pcl::PointCloud<pcl::PointXYZI>::Ptr &cloud);
        void cloudReSetSize(pcl::PointCloud<pcl::PointXYZI>::Ptr &cloud, std::string model);
        void createFolder(std::vector<std::string> paths);
        void removeFolder(std::vector<std::string> paths);
        void radarProtoSort(robosense::reference::drivers::AllRadarInfos &allRadars);

        inline double getCurrentTime(void)
        {
            const auto t = std::chrono::system_clock::now();
            const auto t_sec = std::chrono::duration_cast<std::chrono::duration<double>>(t.time_since_epoch());
            return t_sec.count();
        };
        template <typename PointT>
        bool save2bin(std::string path, bool is_txt, PointT &allSets)
        {
            std::fstream output(path.c_str(), std::ios::out | std::ios::binary | std::ios::trunc);
            if (!output.is_open())
            {
                std::cerr << "Failed to open file " << path << std::endl;
                return false;
            }

            if (is_txt)
            {
                output << allSets.DebugString();
            }
            else
            {
                if (!allSets.SerializeToOstream(&output))
                {
                    std::cerr << "Failed to wirte " << path << std::endl;
                    return false;
                }
            }
            output.close();
            return true;
        };

        inline bool loadYAMLFile(const std::string path, YAML::Node &node)
        {
            if (!boost::filesystem::exists(path))
                return false;
            node = YAML::LoadFile(path);
            if (!node.IsDefined())
            {
                return false;
            }
            else
            {
                return true;
            }
        }

        template <typename T>
        inline void yamlReadAbort(const YAML::Node &yaml, const std::string &key, T &out_val, const std::string name = "")
        {
            if (!yaml[key] || yaml[key].Type() == YAML::NodeType::Null)
            {
                std::cout << name << " Not set " << key << " value, Aborting!!!";
                exit(-1);
            }
            else
            {
                if (std::is_same<T, int>::value)
                {
                    std::string tmp_str = yaml[key].as<std::string>();
                    out_val = std::atoi(tmp_str.c_str());
                }
                else if (std::is_same<T, float>::value)
                {
                    std::string tmp_str = yaml[key].as<std::string>();
                    out_val = std::atof(tmp_str.c_str());
                }
                else
                {
                    out_val = yaml[key].as<T>();
                }
            }
        }

        template <typename T>
        inline bool yamlRead(const YAML::Node &yaml, const std::string &key, T &out_val, const std::string name = "", const bool silence = true)
        {
            if (!yaml[key] || yaml[key].Type() == YAML::NodeType::Null)
            {
                if (!silence)
                {
                    std::cout << name << " Not set " << key << ", Use default value " << out_val;
                }
                return false;
            }
            else
            {
                if (std::is_same<T, int>::value)
                {
                    std::string tmp_str = yaml[key].as<std::string>();
                    out_val = std::atoi(tmp_str.c_str());
                }
                else if (std::is_same<T, float>::value)
                {
                    std::string tmp_str = yaml[key].as<std::string>();
                    out_val = std::atof(tmp_str.c_str());
                }
                else
                {
                    out_val = yaml[key].as<T>();
                }

                return true;
            }
        }

        inline YAML::Node yamlSubNodeAbort(const YAML::Node &yaml, const std::string &node, const std::string name = "")
        {
            YAML::Node ret = yaml[node.c_str()];
            if (!ret)
            {
                std::cout << name << " Cannot find subnode " << node << ". Aborting!!!";
                exit(-1);
            }
            return std::move(ret);
        }

        inline bool yamlSubNode(const YAML::Node &yaml, const std::string &node, YAML::Node &ret, const std::string name = "", const bool silence = true)
        {
            YAML::Node tmp_ret = yaml[node.c_str()];
            if (!tmp_ret)
            {
                if (!silence)
                {
                    std::cout << name << " Cannot find subnode " << node;
                }
                return false;
            }
            ret = tmp_ret;
            return true;
        }

    } // namespace reference
} // namespace robosense

#endif // UTILS_H
