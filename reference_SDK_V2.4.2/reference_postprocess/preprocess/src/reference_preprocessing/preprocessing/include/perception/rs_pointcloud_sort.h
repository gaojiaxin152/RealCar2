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

#ifndef __RS_POINTCLOUDSORT_H__
#define __RS_POINTCLOUDSORT_H__

#include <ros/package.h>
#include <ros/ros.h>
#include <cv_bridge/cv_bridge.h>
#include <opencv2/opencv.hpp>

#include "perceptron.pb.h"
#include "rs_camera.pb.h"
#include "utils/transform.h"

#include "utils/utils.h"
#include "utils/ros_utils.h"
#include "feature_extraction.h"
#include "crop_box_rm_groud.h"
#include "order_lane_detect.h"
#include "global_param/global_paramter.h"
#include "perception/perception_marker.h"
#include "perception/rs_perception_utils.h"

using namespace robosense::reference;
using namespace robosense::perception;
namespace robosense
{
   class RSPointCloudSort
   {
   public:
      RSPointCloudSort();
      ~RSPointCloudSort();

      std::vector<int> sortPointCloud(const pcl::PointCloud<pcl::PointXYZI>::ConstPtr &in_cloud,
                          pcl::PointCloud<pcl::PointXYZI>::Ptr &output_cloud, std::vector<int> &sort_offset);

   private:
      RubySort::Ptr sort_ptr_ = nullptr;
   };

} // namespace robosense
#endif