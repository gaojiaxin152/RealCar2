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


#ifndef PROJECT_MAP_POINT_TYPE_H
#define PROJECT_MAP_POINT_TYPE_H
 
#include <pcl_conversions/pcl_conversions.h>

namespace robosense
{
using Pxy = pcl::PointXY;
using Pxyz = pcl::PointXYZ;
using PxyzI = pcl::PointXYZI;
using PxyzRGB = pcl::PointXYZRGB;

using CloudPxy = pcl::PointCloud<pcl::PointXY>;
using CloudPxyz = pcl::PointCloud<Pxyz>;
using CloudPxyzI = pcl::PointCloud<pcl::PointXYZI>;
using CloudPxyzRGB = pcl::PointCloud<pcl::PointXYZRGB>; 

using CloudPxyPtr = pcl::PointCloud<pcl::PointXY>::Ptr;
using CloudPxyzPtr = pcl::PointCloud<Pxyz>::Ptr;
using CloudPxyzIPtr = pcl::PointCloud<pcl::PointXYZI>::Ptr;
using CloudPxyzRGBPtr = pcl::PointCloud<pcl::PointXYZRGB>::Ptr; 


}  // namespace robosense

#endif  // PROJECT_MAP_POINT_TYPE_H
