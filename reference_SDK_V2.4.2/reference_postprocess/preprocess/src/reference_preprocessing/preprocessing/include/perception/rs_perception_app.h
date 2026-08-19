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

#ifndef __RS_PERCEPTION_APP_H__
#define __RS_PERCEPTION_APP_H__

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
   class PerceptionApp
   {
   public:
      PerceptionApp(ros::NodeHandle &node, ros::NodeHandle &private_nh);
      ~PerceptionApp();
      void init(ros::NodeHandle &node, ros::NodeHandle &private_nh);
      /** 
     * @brief 保存global proto文件
     * @param[in]  path             文件路径
     * @param[in]  is_txt           是否存为txt，false时存二进制，加载快占用小
     * @return                  true 保存成功
     */
      bool save(std::string path, bool is_txt);
      /**
     * @brief Get the All Sets object
     * @param[in]  is_global        
     * @return robosense::reference::AllPerceptronSets 
     */
      robosense::reference::AllPerceptronSets getAllSets(bool is_global)
      {
         return is_global ? global_allSets_ : local_allSets_;
      };
      /**
       * @brief 输入点云和图像
       * @param[in] pcloud_in        
       * @param[in] camera_msg_vec              
       * @param[in] timestamp        
       * @return PerceptronSet* 感知proto单帧结果
       */
      PerceptronSet *inputSensorData(std::vector<pcl::PointCloud<pcl::PointXYZI>::Ptr> &pcloud_in,
                                     std::vector<sensor_msgs::CompressedImage::Ptr> &camera_msg_vec,
                                     double timestamp,
                                     std::vector<int> &marker_vec);

      /**
       * @brief Set the Current Frame object
       * @param[in]  frame            
       */
      void setCurrentFrame(int frame) { current_frame_ = frame; };

   public:
      /**
       * @brief Get the Markers object
       * @return std::vector<int> 
       */
      std::vector<int> getMarkers()
      {
         return marker_vec_;
      }
      std::vector<int> getSortIndices(int frame)
      {
         if (frame < sort_indices_.size())
            return sort_indices_[frame];
         else
            return std::vector<int>();
      }

   private:
      /**
       * @brief 处理LiDAR感知结果
       * @param[in]  perception_msg_ptr
       * @return PerceptronSet* 处理后的单帧感知proto结果
       */
      PerceptronSet *lidarProcess(const PerceptionMsg::Ptr &perception_msg_ptr,
                                  std::vector<int> &marker_vec);
      /**
       * @brief 处理Camera感知结果
       * @param[in]  camera_msg_vec   
       * @param[in]  fused_msg_vec    
       */
      void cameraProcess(std::vector<CameraPerceptionMsg::Ptr> &camera_msg_vec,
                         std::vector<MSFusionObjectMsg::Ptr> &fused_msg_vec);
      /**
       * @brief 生成感知输入的camera msg
       * @param  camera_msg_vec     
       * @return std::vector<CameraPerceptionMsg::Ptr> 
       */
      std::vector<CameraPerceptionMsg::Ptr> generatePerceptionCameraMsg(std::vector<sensor_msgs::CompressedImage::Ptr> &camera_msg_vec);
      /**
       * @brief 需要在程序启动后给感知的calibration参数赋值
       * @param[in]  node             
       */
      void updatePerceptionCalibrationNode(YAML::Node &node);
      /**
       * @brief 保存camera proto结果
       * @param  path             
       * @param  is_txt           
       */
      void saveCameraProto(std::string path, bool is_txt);

      ReferenceInterface::Ptr perception_;               ///< 单lidar检测
      PointShelterDetection::Ptr shelter_detection_ptr_; ///< 输出遮挡点标记

      robosense::reference::AllPerceptronSets global_allSets_; ///< 建图坐标系感知proto结果
      robosense::reference::AllPerceptronSets local_allSets_;  ///< LiDAR坐标系感知proto结果
      robosense::sensor::CameraObjAllSet camera_allsets_;      ///< 相机proto结果

      int current_frame_ = 0;                                   ///< 当前帧号
      std::string main_path_;                                   ///< 数据路径
      std::shared_ptr<PerceptionMarker> perception_marker_ptr_; ///< 感知标记模块指针
      std::vector<int> marker_vec_;                             ///< 单帧标记变量
      // RSPointCloudSort *cloud_sort_ptr_;                        ///< 点云排序
      RubySort::Ptr sort_ptr_ = nullptr;           ///< 点云排序
      std::vector<std::vector<int>> sort_indices_; ///< 排序后的索引列表
   };

} // namespace robosense
#endif