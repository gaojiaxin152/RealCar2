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

#ifndef __RS_PERCEPTIONMARKER_H__
#define __RS_PERCEPTIONMARKER_H__

#include <ros/package.h>
#include <pcl/io/pcd_io.h>
#include <pcl/filters/conditional_removal.h>
#include <pcl/filters/statistical_outlier_removal.h>
#include <pcl/filters/crop_box.h>
#include <pcl/filters/extract_indices.h>
#include <sstream>

#include <pcl/common/transforms.h>
#include "rs_perception/perception_interface/reference_interface.h"

#include "rs_perception/common/basic_type/object.h"
#include "rs_perception/common/basic_type/basic_types.h"
#include "rs_perception/pcl_aux/util.h"

#include "utils/utils.h"
#include "utils/ros_utils.h"
#include "feature_extraction.h"
#include "crop_box_rm_groud.h"
#include "order_lane_detect.h"
#include "global_param/global_paramter.h"
#include "rs_perception/perception_interface/reference_interface.h"
#include "rs_perception/algorithm/robo/point_shelter_detection.h"
#include "rs_perception/common/basic_type/object.h"
#include "rs_perception/common/basic_type/basic_types.h"
#include "rs_perception/pcl_aux/util.h"

#include "perceptron.pb.h"
#include "utils/transform.h"
#include "object_cloud_index.pb.h"

using namespace robosense::perception;

namespace robosense
{
  class PerceptionMarker
  {
  public:
    /**
     * @brief Construct a new Perception Marker object
     */
    PerceptionMarker();
    /**
     * @brief Destroy the Perception Marker object
     */
    ~PerceptionMarker();
    /**
     * @brief Set the Model object
     * @param[in]  _model           
     */
    void setModel(std::string _model)
    {
      model_ = _model;
    };
    /**
     * @brief Set the Point Cloud object
     * @param  cloud            
     */
    void setPointCloud(pcl::PointCloud<pcl::PointXYZI>::Ptr &cloud);
    /**
     * @brief Set the Perception Msg object
     * @param[in]  perceptionMsg 
     */
    std::vector<int> setPerceptionMsg(const PerceptionMsg::Ptr &perceptionMsg);
    /**
     * @brief 保存mark.txt
     * @param[in]  path             
     */
    void save(std::string path);

  private:
    /**
     * @brief 初始化数据变量
     */
    void initData();
    /**
     * @brief Get the Point Size object
     * @return int 
     */
    int getPointSize();
    /**
     * @brief 对地面点标记
     * @param[in]  pcloud_in        
     * @param[in]  groundIndices    
     * @param[in]  oriIndices       
     */
    void groundCloudMark(pcl::PointCloud<pcl::PointXYZI>::Ptr &pcloud_in,
                         std::vector<int> &groundIndices,
                         std::vector<int> &oriIndices);
    /**
     * @brief 对障碍物标记
     * @param[in]  pcloud_in        
     * @param[in]  percept_vec_filtered
     * @param[in]  oriIndices       
     */
    void objectMark(pcl::PointCloud<pcl::PointXYZI>::Ptr &pcloud_in,
                    std::vector<Object::Ptr> &percept_vec_filtered,
                    std::vector<int> &oriIndices);
    /**
     * @brief 对遮挡点标记
     * @param[in]  perception_msg_ptr
     */
    void objectOccludeMark(const PerceptionMsg::Ptr &perception_msg_ptr);
    /**
     * @brief 将std::string 转换为std::stringstream
     */
    void toStringStream();

    void test();

    PointShelterDetection::Ptr shelter_detection_ptr_; ///< 遮挡点检测模块指针
    std::vector<int> marker_vec_;                      ///< 存放mark信息的容器
    std::string model_ = "RS128";                      ///< LiDAR类型
    std::stringstream string_stream_;                  ///< 存mark信息的std::stringstream
    pcl::PointCloud<pcl::PointXYZI>::Ptr cloud_;       ///< 处理的点云指针
  };

} // namespace robosense
#endif