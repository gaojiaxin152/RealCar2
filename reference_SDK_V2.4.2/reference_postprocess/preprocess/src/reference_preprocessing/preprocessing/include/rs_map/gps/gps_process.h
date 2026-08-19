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

#ifndef PROJECT_GPS_PROCESS_H
#define PROJECT_GPS_PROCESS_H

#include <pcl/io/pcd_io.h>
#include <cmath>
#include <Eigen/Geometry>

#include "rs_map/common/common_function.h" 
#include "rs_map/common_variable/prompt.h"
#include "rs_map/common_variable/map_point_type.h"

namespace robosense
{
class DGpsProcess
{
public:
  DGpsProcess();

  DGpsProcess(std::string& sensor_data_path, const bool is_first = true);
 
  DGpsProcess(const double& first_gps_longitude, const double& first_gps_latitude, const double first_gps_altitude = 0);

  ~DGpsProcess();

  //////////////////////////////////////////////////////////////////////////
  /** @brief set original gps data
      @param[in] time, longitude, latitude, altitude, yaw, hessian, status
   */
  void gpsSetInputData(const double& gps_time, const double& gps_longitude, const double& gps_latitude,
                       const double& gps_altitude, const double& gps_yaw, const double& gps_x_hessian,
                       const double& gps_y_hessian, const double& gps_z_hessian, const int& gps_status);

  //////////////////////////////////////////////////////////////////////////
  /** @brief  transform gps data from WGS84toENU
      @param[in] longitude, latitude, altitude
      @return    x y z
   */
  std::vector<double> gpsGetENUxyz(const double& gps_longitude, const double& gps_latitude,
                                   const double gps_altitude = 0);

  CloudPxyz getGPStrajectory();

  Pxyz getCurrentGPSxyz();
 
private:
  std::unique_ptr<DCommonFunction> commonFunction;

  /// record gps original point gps ENU pose and trajectory
  std::string sensor_data_path_;
  std::string gps_ori_p_txt_path_;
  std::string gps_pose_txt_path_;
  std::string gps_trajectory_pcd_path_;

  std::ofstream gps_txt_;
  std::ofstream gps_ori_txt_;

  struct GpsData
  {
    double gps_time;
    double gps_longitude;
    double gps_latitude;
    double gps_altitude;
    double gps_yaw;
    double gps_x_hessian;
    double gps_y_hessian;
    double gps_z_hessian;
    double gps_status;
  };

  GpsData cur_gps_data_;

  Eigen::Vector3d gps_ori_xyz_;
  Eigen::Matrix3d gps_refer_R_;
  Eigen::Vector3d enu_;

  double ori_gps_ati_;

  Pxyz gps_point_, gps_to_lidar_point_;
  CloudPxyz gps_trajectory_;

  bool gps_init_;

  //////////////////////////////////////////////////////////////////////////

  /** @brief gps coordinate transform function
      @param[in] gps the gps data(lon,lat,ati)
      @return ret (x,y,z) in ECEF cordinate
   */
  Eigen::Vector3d WGS84toECEF();

  /** @brief gps coordinate transform function
      @param[in] gps the gps data(lon,lat,ati)
      @return ret (x,y,z) in ENU cordinate
   */
  void WGS84toENU();

  /** @brief process gps original(lon,lat)
   */
  void gpsOriginalWGS84toECEF();

  /** @brief save gps original(lon,lat) info
   */
  void saveOriGpsInfo();
};
}  // namespace robosense
#endif  // PROJECT_GPS_PROCESS_H
