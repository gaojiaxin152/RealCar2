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


#ifndef PROJECT_COMMON_FUNCTION_H
#define PROJECT_COMMON_FUNCTION_H

#include <pcl/io/pcd_io.h>
#include <pcl_conversions/pcl_conversions.h>
#include <pcl/registration/ndt.h>
#include <pcl/filters/voxel_grid.h>
#include <pcl/filters/random_sample.h>
#include <pcl/filters/statistical_outlier_removal.h>
#include <pcl/octree/octree_pointcloud_pointvector.h>

#include <tf/transform_datatypes.h>

#include <vector>
#include "rs_map/common_variable/map_point_type.h"

namespace robosense
{
class DCommonFunction
{
public:
  DCommonFunction();
  ~DCommonFunction();

  /////////////////////////////////////////////////////////////////////////
  /**
   * @brief 6 dof pose to 4*4 transform matrix
   * @param[in] pose
   * @return  transform_matrix
   */
  Eigen::Matrix4f poseToMatrix(const double& pose_x, const double& pose_y, const double& pose_z,
                               const double& pose_roll, const double& pose_pitch, const double& pose_yaw);

  /////////////////////////////////////////////////////////////////////////
  /**
   * @brief 4*4 transform matrix to  6 dof pose
   * @param[in]  transform_matrix
   * @param[in] xyz rpy pose
   */
  void matrixToPose(Eigen::Matrix4f& transform_matrix, double& pose_x, double& pose_y, double& pose_z,
                    double& pose_roll, double& pose_pitch, double& pose_yaw);

  void matrixToPose(Eigen::Matrix4f& transform_matrix, std::vector<double>& current_pose);

  /////////////////////////////////////////////////////////////////////////
  /**
   * @brief 4*4 transform matrix to  6 dof pose
   * @param[in]  transform_matrix
   * @param[in] rpy pose
   */
  void matrixToPoseEular(Eigen::Matrix4f& transform_matrix, double& pose_roll, double& pose_pitch, double& pose_yaw);

  /////////////////////////////////////////////////////////////////////////
  /**
   * @brief euler to quaterniond
   * @param[in] rpy
   * @param[in] q
   */
  Eigen::Quaterniond eulerToQuaterniond(const double& roll, const double& pitch, const double& yaw);
  /////////////////////////////////////////////////////////////////////////
  /**
   * @brief quaterniond to eular
   * @param[in] q
   * @param[in] rpy
   */
  Eigen::Vector3d quaterniondToEular(Eigen::Quaterniond& q);

  /////////////////////////////////////////////////////////////////////////
  /**
   * @brief quaterniond to 4*4 transform matrix
   * @param[in] q
   * @param[in] 4*4 transform matrix
   */
  Eigen::Matrix4f quaterniondToMatrix(double x, double y, double z, Eigen::Quaterniond& q);
  /////////////////////////////////////////////////////////////////////////
  /**
   * @brief range filter cloudpoint data
   * @param[in] input_cloud
   * @param[in] output_cloud
   * @param[in] range_dis
   * @param[in] lidar_height
   */
  void rangeFilter(CloudPxyzIPtr& input_cloud, CloudPxyzIPtr& output_cloud, const float& range_dis,
                   const float lidar_height = 2);

  /**
   * @brief voxel filter cloudpoint data
   * @param[in] input_cloud
   * @param[in] output_cloud
   * @param[in] voxel_leaf_size
   */
  void voxelFilter(CloudPxyzIPtr& input_cloud, CloudPxyzIPtr& output_cloud, const float& voxel_leaf_size);
  /////////////////////////////////////////////////////////////////////////

  /**
   * @brief random_filter cloudpoint data
   * @param[in] input_cloud
   * @param[in] output_cloud
   * @param[in] random_keep_size
   */
  void randomFilter(CloudPxyzIPtr& input_cloud, CloudPxyzIPtr& output_cloud, const float& random_keep_size);
  /////////////////////////////////////////////////////////////////////////

  /**
   * @brief statistical outlier filter cloudpoint data
   * @param[in] input_cloud
   * @param[in] output_cloud
   * @param[in] nearby_point_num
   */
  void statisticalOutlierFilter(CloudPxyzIPtr& input_cloud, CloudPxyzIPtr& output_cloud, const int& nearby_point_num);

  /**
   * @brief octree filter cloudpoint data
   * @param[in] input_cloud
   * @param[in] output_cloud
   * @param[in] filter_leaf_size
   */
  void octreeFilter(CloudPxyzIPtr& input_cloud, CloudPxyzIPtr& output_cloud, const float& filter_leaf_size);

  int getLeafCenterPoint(CloudPxyzIPtr& input_cloud, std::vector<int>& indices);
  /////////////////////////////////////////////////////////////////////////
  /**
   * @brief create folder (if the folder does not exist)
   * @param[in] directory_path  the folder path
   */
  void ifMakeDir(std::string directory_path);

private:
};
}  // namespace robosense

#endif  // PROJECT_COMMON_FUNCTION_H
