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

#ifndef GLOBALPARAMTER_H_
#define GLOBALPARAMTER_H_
#include <iostream>
#include <cstdlib>
#include <string.h>
#include <stdlib.h>
#include <stdio.h>
#include <unistd.h>
#include <fcntl.h>
#include <errno.h>
#include <netdb.h>
#include <stdarg.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <sys/types.h>
#include <sys/socket.h>
#include <functional>
#include <yaml-cpp/yaml.h>

#include "utils/utils.h"
#include "utils/ros_utils.h"
#include "sensor_parser/sensor_ros_msgs.hpp"
// #include "rs_driver/api/lidar_driver.h"
// #include "driver/lidar_driver_app.h"
// using namespace robosense;
// using namespace robosense::reference;
namespace robosense
{
namespace reference
{
    struct alignas(16) Path
    {
        std::string data_path = "";
        std::string output_path = "";
        std::string config_path = "";
        std::string mapping_config_path = "";

        std::string perception_yaml_name = "perception/perception_config/rs_perception.yaml";
        std::string perception_calibration_yaml_name = "perception/calibration.yaml";
        std::string perception_config_path = "perception/perception_config";
        std::string map_yaml_name = "mapping.yaml";
        std::string sensors_yaml_name = "sensors.yaml";
        std::string bag_name = "";
    };

    struct alignas(16) PreProcess
    {
        std::string lidarType = "RS128"; // RS32 单个32。 RS128 单个128。 DoubleRS32 双32。 RBB 128+双BP
        bool isUseRtkSensor = true;
        bool isParserSensorData = true;
        bool isUseGps = true;
        
        bool is_remove_historical_file = true;
        bool isSaveProtoBin = true;
        bool isSavePointCloudProtoBin = true;
        bool isSaveRadarProtoBin = true;
        bool isSaveLocalLidarProtoBin = true; // 感知结果
        bool isSaveGlobalLidarProtoBin = true;
        bool is_run_sensor_parser = true;
        bool is_run_mapping = true;
        bool is_run_perception = true;
        bool is_run_global_transform = true;
        bool isSaveGlobalPointCloud = true;
        bool isSaveGlobalMotionPointCloud = true;
        bool isSaveLocalMotionPointCloud  = false;

        int lidar_num = 0;

        // test
        bool test_sort = false;

        // fixed ori gps point
        bool is_run_fixed_gps = false; // 是否运行
        double lon = 121.634982;       // 经度（东经）
        double lat = 31.263415;        // 纬度（北纬）
        double alt = 0;                // 海拔高度
    };

    class GlobalParamter
    {
    private:
        GlobalParamter() = default;
        void readPreprocessParam(const std::string path);
        void parserPreprocessParam(const std::string path);

    public:
        GlobalParamter(const GlobalParamter &) = delete;
        ~GlobalParamter(){};
        GlobalParamter &operator=(const GlobalParamter &) = delete;
        static GlobalParamter &getInstance()
        {
            static GlobalParamter _instance;
            return _instance;
        }
        void parser(const std::string configPath);

        Path path;
        robosense::reference::SyncMessage sensors;
        PreProcess preprocess;
    };
} // namespace reference
} // namespace robosense

#endif // GLOBALPARAMTER_H_
