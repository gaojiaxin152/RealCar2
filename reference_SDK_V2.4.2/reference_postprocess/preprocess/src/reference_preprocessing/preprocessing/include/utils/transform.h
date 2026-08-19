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

#ifndef TRANSFORM_H
#define TRANSFORM_H

#include <stdio.h>
#include <iostream>
#include <string>
#include <vector>

#include <pcl_conversions/pcl_conversions.h>
#include <pcl/point_cloud.h>
#include <pcl/point_types.h>
#include <pcl/common/common.h>
#include <pcl/common/transforms.h>
// #include <pcl_ros/point_cloud.h>

#include <eigen3/Eigen/Core>
#include <eigen3/Eigen/LU>
#include <eigen3/Eigen/Geometry>

#define PI 3.1415926
namespace rs_preprocess
{
Eigen::Matrix4f poseToMatrix(const float &pose_x, const float &pose_y, const float &pose_z,
                             const float &pose_roll, const float &pose_pitch, const float &pose_yaw);
Eigen::Matrix4f poseAngleZToMatrix(const float &pose_yaw);
Eigen::Vector3d transform4AngleZ(const float &pose_yaw, float x, float y, float z);
Eigen::Vector3d transformRadarWithCalibration(float x,
                                              float y,
                                              float yaw,
                                              Eigen::Matrix4f transform_matrix);
Eigen::Vector3d transformPerpcetionObjWithMatrix(float x,
                                                 float y,
                                                 float z,
                                                 Eigen::Matrix4f transform_matrix);
pcl::PointCloud<pcl::PointXYZI>::Ptr tfPointCloudToGlobal(pcl::PointCloud<pcl::PointXYZI>::Ptr &input_cloud,
                                                          const float &pose_x, const float &pose_y, const float &pose_z,
                                                          const float &pose_roll, const float &pose_pitch, const float &pose_yaw);
Eigen::Matrix4f poseAngleToMatrix(const float &pose_roll,
                                  const float &pose_pitch,
                                  const float &pose_yaw);
Eigen::Vector3d transformVelocityFromMatrix(float vx, float vy, float vz,
                                            Eigen::Matrix4f transform_matrix, Eigen::Vector3f twist);
void toEulerAngle(const double x, const double y, const double z, const double w,
                  double &roll, double &pitch, double &yaw);

    float degrees(float angle); // 转角度
float radians(float angle); // 转弧度
} // namespace rs_preprocess
#endif // TRANSFORM_H
