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

#ifndef RSPERCEPTIONUTILS_H_
#define RSPERCEPTIONUTILS_H_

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
#include "rs_perception/perception_interface/perception_interface.h"
#include "rs_perception/perception_interface/reference_interface.h"
#include "rs_perception/algorithm/robo/point_shelter_detection.h"
#include "rs_perception/common/basic_type/object.h"
#include "rs_perception/common/basic_type/basic_types.h"
#include "rs_perception/pcl_aux/util.h"
#include "rs_perception/fusion_aux/point_fusion.h"

using namespace robosense::reference;
using namespace robosense::perception;
namespace robosense
{
    namespace reference
    {
        // cloud
        pcl::PointCloud<pcl::PointXYZI>::Ptr getGroundCloud(const PerceptionMsg::Ptr &msg_ptr,
                                                            pcl::PointCloud<pcl::PointXYZI>::Ptr &oriCloud);
        pcl::PointCloud<pcl::PointXYZI>::Ptr getOriginCloud(const PerceptionMsg::Ptr &msg_ptr);

    } // namespace reference
} // namespace robosense

#endif // RSPERCEPTIONUTILS_H_
