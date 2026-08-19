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

#ifndef PARSER_BAG_BASE_H
#define PARSER_BAG_BASE_H
#include <thread>
#include <tuple>
#include <stdio.h>
#include <sys/io.h>
// #include "parser_lidar_package.h"
#include <mutex>
#include <sys/types.h>
#include <sys/stat.h>
#include <fcntl.h>
#include <deque>
#include <atomic>

#include "perception/rs_perception_app.h"
#include "perception/rs_pointcloud_sort.h"

#include "rs_map/rs_frontend_offline.h"
#include "rs_map/rs_mapping.h"
#include "rs_map/data_capturer/data_saver.h"
#include "rs_map/data_capturer/data_capturer.h"
#include "rs_map/rs_map_generate.h"
#include "rs_map/common/params_loader.h"

#include "utils/utils.h"
#include "utils/ros_utils.h"
#include "rs_map/common_variable/prompt.h"
#include "rs_map/gps.h"
#include "connection/rs_socket.h"
#include "parser_bag.h"
#include "crop_box_rm_groud.h"
#include "rs_rosparam/rs_rosparam.h"
#include "global_param/global_paramter.h"
#include "sensor_parser/parser_bag_msg.h"
#include "algorithm/feature/feature_extraction.h"
#include "data_check.h"
#include "rs_map/gps/gps_process.h" // 仅为固定gps原点用
// #include "utils/rs_locker.h"

#define foreach BOOST_FOREACH
using namespace std;

using namespace robosense::reference;
using namespace robosense::reference::drivers;
namespace robosense
{
  class ParserBagBase
  {
  public:
    /**
     * @brief Construct a new Parser Bag Base object
     * @param[in]  node: 节点信息
     * @param[in]  private_nh: 参数节点
     */
    ParserBagBase(ros::NodeHandle &node, ros::NodeHandle &private_nh);
    /**
     * @brief Destroy the Parser Bag Base object
     */
    ~ParserBagBase();

  private:
    /**
     * @brief 初始化全局参数解析
     * @param[in]  node: 节点信息
     * @param[in]  private_nh: 参数节点
     */
    void initGlobalParam(ros::NodeHandle &node, ros::NodeHandle &private_nh);
    /**
     * @brief 初始化感知模块
     */
    void initPerception();
    /**
     * @brief 初始化RadarProto
     */
    void initRadarProto();
    /**
     * @brief 初始化LiDAR驱动
     */
    void initLidarDrivers();
    /**
     * @brief 初始化车道线模块
     */
    void initLane();
    /**
     * @brief 初始化特征提取模块
     */
    void initFeatureExtraction();
    /**
     * @brief 初始化解析bag模块
     */
    void initParserBagMsg();
    /**
     * @brief 初始化Socket通信模块
     */
    void initSocket();
    /**
     * @brief 运行预处理主程序
     */
    void runPreprocess();
    /**
     * @brief 运行解析bag
     */
    void runParserBagMsg();
    /**
     * @brief 运行建图
     */
    void runMapping();
    /**
     * @brief 运行感知
     */
    void runPerception();
    /**
     * @brief 运行全局转换
     */
    void runGlobalTransform();
    /**
     * @brief 读取建图pose文件
     */
    void readPoseFile();
    /**
     * @brief 读取建图输出本车速度文件
     */
    void readSpeedFile();
    /**
     * @brief 读取LiDAR信息文件获取时间戳
     */
    void readLaserInfoFile();
    /**
   * @brief  保存Radar Proto Msg
   * @return true 保存成功
   */
    bool saveRadarMsg();
    /**
     * @brief 保存感知结果
     * @return true 保存成功
     */
    bool savePerceptionBin();
    /**
     * @brief 全局转换
     */
    void globalTransfrom();
    /**
     * @brief 感知线程函数
     */
    void perceptionThread();
    /**
     * @brief 全局转换线程函数
     * @deprecated
     */
    void globalTFThread();
    /**
     * @brief 加载local pcd线程函数
     */
    void loadLocalPcdbinThread();
    /**
     * @brief  单帧全局转换
     * @param[in]  local_raw_cloud: 局部点云
     * @param[in]  local_motion_cloud: 局部点云
     * @param[in]  current_idx: 当前处理的帧号
     * @param[in]  label_vec: 存放标记的容器 std::vector<int>
     * @param[in]  pub_pose: 建图位姿
     * @param[in]  stamp: 数据时间戳
     */
    void oneFrameGlobalTransform(pcl::PointCloud<pcl::PointXYZI>::Ptr &local_raw_cloud,
                                 pcl::PointCloud<pcl::PointXYZI>::Ptr &local_motion_cloud,
                                 int current_idx,
                                 std::vector<int> label_vec,
                                 nav_msgs::Odometry pub_pose,
                                 double stamp);
    /**
     * @brief Get the Ohter Lidar object
     * @param[in]  frame_num        
     * @param[in]  stamp            
     * @return std::vector<pcl::PointCloud<pcl::PointXYZI>::Ptr> 
     */
    std::vector<pcl::PointCloud<pcl::PointXYZI>::Ptr> getOtherLidar(int frame_num, double stamp);
    void initMapYAMLNode();

    std::thread perception_thread_;  ///< 感知线程变量
    std::thread global_tf_thread_;   ///< 全局转换线程变量
    std::thread load_pcdbin_thread_; ///< 加载local pcd线程变量

    std::deque<pcl::PointCloud<pcl::PointXYZI>::Ptr> perception_points_deque_; ///< 存放输入感知的local pointcloud双端队列

    std::vector<pcl::PointCloud<pcl::PointXYZI>::Ptr> global_points_vector_; ///< 存放global pointcloud容器 用于全局转换线程
    std::vector<nav_msgs::Odometry> pose_vector_;                            ///<  建图pose容器 用于全局转换线程
    std::vector<PerceptronSet *> psets_vector_;                              ///< percept_set容器 用于全局转换线程
    std::map<std::vector<int>, std::vector<int>> gridmap;
    std::map<std::vector<int>, int> edge_map;
    std::map<std::vector<int>, std::vector<int>> deepmap;

    int max_frame_size_ = 0;                  ///< 最大处理帧数量
    bool perception_thread_run_ = true;       ///< 感知线程运行flag
    bool global_transform_thread_run_ = true; ///< 全局转换线程运行flag
    bool load_pcdbin_thread_run_ = true;      ///< 加载local pcd线程运行flag
    bool mapping_is_done_ = false;            ///< 建图运行完成flag

    RsSocket *socket_ptr_;                                        ///< socket通信指针
    std::shared_ptr<robosense::DDataSaver> data_saver_ptr_;       ///< 保存建图点云指针
    std::shared_ptr<robosense::DDataCapturer> data_capturer_ptr_; ///< 保存建图GPS信息指针
    ParserBagMsg *parser_bag_ptr_ = nullptr;                      ///< 解析bag的模块指针
    PerceptionApp *perception_app_ptr_ = nullptr;                           ///< 感知模块处理指针
    LaneDetect *lane_detect_ptr_;                                 ///< 车道线
    RSPointCloudSort *cloud_sort_ptr_;                            ///< 点云排序
    FeatureExtract *feature_extraction_ptr_;                      ///< 特征提取

    SyncMessage sensors_;        ///< 传感器配置变量
    ros::NodeHandle node_;       ///< ros node
    ros::NodeHandle private_nh_; ///< ros param node

    std::vector<robosense::reference::drivers::AllRadarInfos>
        base_radars_; ///< radar msg proto存储容器

    std::vector<std::vector<double>> pose_vec_;       ///< 存放建图pose的vector [[],[]]
    std::vector<double> speed_vec_;                   ///< 存放速度的vector
    std::vector<std::vector<double>> laser_info_vec_; ///< 存放LiDAR时间戳的vector

    int current_frame_ = 0; ///< 当前处理的帧号
    double run_time_ = 0;   ///< 程序运行总时间

    std::mutex perception_lock_;        ///< 感知线程锁
    std::mutex global_tf_lock_;         ///< 全局转换线程锁
    AllPerceptronSets *local_allsets_;  ///< 局部坐标系的感知proto
    AllPerceptronSets *global_allsets_; ///< 建图坐标系的感知proto
    Path path_param_;                   ///< 路径参数变量
    PreProcess preprocess_param;        ///< 预处理参数
    int perception_time_ = 0;           ///< 感知单帧运行时间

    std::ifstream mark_file_; ///< 感知标记文件
    std::map<int, double> lidar_stamp_map_;
    std::mutex perception_mutex_;
    Eigen::Matrix4f base_lidar_mat_;
    YAML::Node mapping_node_;
    bool test_sort_ = false;

    bool fixed_gps_ori_ = false;  // 是否固定建图原点
    double lon_ = 121.634982;     // 新建图原点的经度（东经）
    double lat_ = 31.263415;      // 新建图原点的纬度（北纬）
    double alt_ = 0;              // 新建图原点的海拔高度
    double delta_x_ = 0;          // 新建图原点的偏移量
    double delta_y_ = 0;          // 新建图原点的偏移量
    double delta_z_ = 0;          // 新建图原点的偏移量
    std::unique_ptr<DGpsProcess> gpsProcess;

    std::ofstream pc_offset_txt_; // 保存点云排序偏移量

  private:
    // void mappingPointCloudCallBack(pcl::PointCloud<pcl::PointXYZI>::Ptr &cloud);
    void mappingPointCloudCallBack(pcl::PointCloud<pcl::PointXYZI>::Ptr &cloud, pcl::PointCloud<pcl::PointXYZI>::Ptr &correct_cloud);
    //  pcl::PointCloud<pcl::PointXYZI>::Ptr &motion_cloud);
    void motionPointCloudCallBack(pcl::PointCloud<pcl::PointXYZI>::Ptr &cloud);
    void recvSocketCallBack(std::string res);
    void RTKMsgCallBack(nav_msgs::Odometry::Ptr &RTKMsg);
    void GPSMsgCallBack(sensor_msgs::NavSatFix::Ptr &GPSMsg);
    void LidarMsgCallBack(rslidar_msgs::rslidarScan::ConstPtr &msopMsg,
                          rslidar_msgs::rslidarPacket::ConstPtr &difopMsg,
                          int lidarIdx);
    void RadarMsgCallBack(miliwave_msg::miliwave_list::Ptr &radarMsg, int radarIdx);

    void parserDoneCallBack();
    void transformToGlobalCallBack(pcl::PointCloud<pcl::PointXYZI>::Ptr &raw_pc,
                                   pcl::PointCloud<pcl::PointXYZI>::Ptr &motion_pc,
                                   std::vector<double> &pose);
  };

} // namespace robosense
#endif
