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

#pragma once
#include <pcl_conversions/pcl_conversions.h>
#include <pcl/filters/filter.h>
#include <pcl/console/time.h>
#include <pcl/kdtree/kdtree_flann.h>
#include <pcl/search/impl/search.hpp>
#include <ros/ros.h>
#include <sensor_msgs/PointCloud2.h>
#include <thread>
// #include "rs_map/common_function.h"

#include "perceptron.pb.h"
#include <stdio.h>
#include <sys/time.h>
#include <fstream>
#include <iostream>
#include <time.h>
#include <Eigen/Dense>

#include <map>
#include <string>
#include <vector>
#include <pcl/io/pcd_io.h>
#include <pcl/filters/conditional_removal.h>
#include <pcl/filters/statistical_outlier_removal.h>
#include <pcl/filters/crop_box.h>
#include <pcl/filters/extract_indices.h>
#include <math.h>

#include "perceptron.pb.h"
#include "google/protobuf/io/coded_stream.h"
#include "google/protobuf/io/zero_copy_stream_impl.h"

using namespace robosense::reference;



class LaneDetect
{
public:
    LaneDetect(std::string outputPath);
    ~LaneDetect();
    void init();

    typedef pcl::PointCloud<pcl::PointXYZI>::Ptr pclPtr;

    enum Lidartype {
        RS32 = 0,
        RS128
    };

    struct CmpByValue {
        typedef std::pair<int, double> PAIR;
        bool operator()(const PAIR& lhs, const PAIR& rhs) {
            return lhs.second < rhs.second;
        }
    };

    struct CmpByWeight{
        typedef std::pair<std::string, int> PAIR;
        bool operator()(const PAIR& lhs, const PAIR& rhs){
            return lhs.second > rhs.second;
        }
    };

    int getStdIndex(pcl::PointCloud<pcl::PointXYZI>::Ptr input_pc, double std_y);

    void getMinmaxInfo(int &max_intensity, int &min_intensity, float &max_height, float &min_height, int &centre_index,
                       int sta_index,int end_index, pcl::PointCloud<pcl::PointXYZI>::Ptr all_points);

    void reSortPts(pcl::PointCloud<pcl::PointXYZI>::Ptr input_pts,pcl::PointCloud<pcl::PointXYZI>::Ptr &output_pts, std::string save_path);

    void sortPts(pcl::PointCloud<pcl::PointXYZI>::Ptr input_pts, pcl::PointCloud<pcl::PointXYZI>::Ptr &output_pts);

    void reSortPts_32(pcl::PointCloud<pcl::PointXYZI>::Ptr input_pts,pcl::PointCloud<pcl::PointXYZI>::Ptr &output_pts);

    void filRoadEdge_128(pcl::PointCloud<pcl::PointXYZI>::Ptr motion_cloud,
                         pcl::PointCloud<pcl::PointXYZI>::Ptr raw_cloud, 
                         pcl::PointCloud<pcl::PointXYZI>::Ptr &fil_motion_cloud, 
                         pcl::PointCloud<pcl::PointXYZI>::Ptr &fil_raw_cloud, 
                         int &edge_index, double std_y);

    void findRoadEdge(pcl::PointCloud<pcl::PointXYZI>::Ptr input_pts,
                      int &p_index, int &n_index_1, int std_index, int mode);

    void sortbyYaw(pcl::PointCloud<pcl::PointXYZI>::Ptr input_pts, pcl::PointCloud<pcl::PointXYZI>::Ptr &sort_pts);

    void sortbyYaw_32(pcl::PointCloud<pcl::PointXYZI>::Ptr input_pts,pcl::PointCloud<pcl::PointXYZI>::Ptr &sort_pts);

    void getLiserDis_32(std::vector<pcl::PointCloud<pcl::PointXYZI>::Ptr> liser_num2fil_pc, int mode, int frame);
    
    void getLiserDis_128(std::map<int, pcl::PointCloud<pcl::PointXYZI>::Ptr> lisernum_pc_map, int mode, int frame, std::list<int> sort_lisernums);

    double findClosePt(pcl::PointCloud<pcl::PointXYZI>::Ptr serch_input_pc, pcl::PointXYZI tar_pt);

    void laneDetect(pcl::PointCloud<pcl::PointXYZI>::Ptr local_raw_cloud,
                    pcl::PointCloud<pcl::PointXYZI>::Ptr local_motion_cloud,
                    PerceptronSet lo_percept_set,
                    PerceptronSet gl_percept_set,
                    std::vector<int> label_vec,
                    int frame);

    void setLidartype(std::string lidar_type);

    Eigen::Matrix4f poseToMatrix(PerceptronSet percept_set);
                                     
    void lanePredetect(pcl::PointCloud<pcl::PointXYZI>::Ptr local_cloud,
                       pcl::PointCloud<pcl::PointXYZI>::Ptr local_motion_cloud,
                       std::vector<int> v_marks, int frame,
                       pcl::PointCloud<pcl::PointXYZI>::Ptr &pts_byfeature, pcl::PointCloud<pcl::PointXYZI>::Ptr &pts_withwidth,
                       pcl::PointCloud<pcl::PointXYZI>::Ptr &pts_byitensity, pcl::PointCloud<pcl::PointXYZI>::Ptr &pts_movebyX,
                       pcl::PointCloud<pcl::PointXYZI>::Ptr &motion_pc_filbyYaw, 
                       pcl::PointCloud<pcl::PointXYZI>::Ptr &raw_pc_filbyYaw,
                       std::map<int, pcl::PointCloud<pcl::PointXYZI>::Ptr> &idx2pww);
    
    void laneDetect_128(pcl::PointCloud<pcl::PointXYZI>::Ptr local_cloud,
                        pcl::PointCloud<pcl::PointXYZI>::Ptr local_motion_cloud,
                        PerceptronSet lo_percept_set,
                        PerceptronSet gl_percept_set,
                        std::vector<int> label_vec,
                        int frame);
    
    void adjustIntenThreshold(std::vector<int> v_delta_intens_range, std::vector<int> v_ground_intens);

    void getQuartile(std::vector<int> intsets, std::vector<int> &result);    
    
    void filPtsbyYaw(pcl::PointCloud<pcl::PointXYZI>::Ptr motion_pc, pcl::PointCloud<pcl::PointXYZI>::Ptr raw_pc,
                     std::list<int> idxs_byfeature, std::map<int, int> index2weight, 
                     pcl::PointCloud<pcl::PointXYZI>::Ptr &motion_pc_filbyYaw,
                     pcl::PointCloud<pcl::PointXYZI>::Ptr &raw_pc_filbyYaw);
    
    void updYawpts(pcl::PointCloud<pcl::PointXYZI>::Ptr raw_pts, int *edge_indexs, int index, int liser_num, std::map<int, int> &index2weight);

    void get_InitInfo(std::deque<int> init_intens, int &min_inten, int &max_inten);

    void findEdgeIdx(pcl::PointCloud<pcl::PointXYZI>::Ptr fil_road_edge_pts, int can_intensity,
                     int pt_num, int &p_idx, bool &not_lane_pt, int critical_index, int mode);
    
    void getLaneInfo(int sta_index,int end_index, pcl::PointCloud<pcl::PointXYZI>::Ptr all_points, 
                     int &max_intensity, int &min_intensity, float &max_height, float &min_height, int &centre_index, int mode=0);

    // void fixIdxPair(std::set<std::pair<int,int>> &s_idx_pair);
    void fixIdxPair(std::set<std::pair<int,int>> &s_idx_pair, int *edge_indexs);

    void getLaneptIdxs(pcl::PointCloud<pcl::PointXYZI>::Ptr fil_road_edge_pts,
                       std::set<std::pair<int,int>> &s_idx_pair, std::list<int> &idxs_byitensity, int *edge_indexs);

    void updateGrid(PerceptronSet lo_percept_set,
                    pcl::PointCloud<pcl::PointXYZI>::Ptr pts_movebyX,
                    pcl::PointCloud<pcl::PointXYZI>::Ptr pts_filbyYaw,
                    Eigen::Matrix4f l2g_mat,
                    float percept_twist,
                    int frame);
    
    std::vector<int> filterCloud(pcl::PointCloud<pcl::PointXYZI>::Ptr in_cloud_ptr,
                                 float yaw, float l, float w, float h, float x, float y, float z,
                                 pcl::PointCloud<pcl::PointXYZI>::Ptr &out_cloud_ptr, bool is_negative);
                    
    void getCoverGrid(AllPerceptronSets *p_allSets, pcl::PointCloud<pcl::PointXYZI>::Ptr gridmap_pts,
                      std::map<std::string, int> &idx2traflow_weig);

    void rangeFilCloud(PerceptronSet gl_percept_set, 
                       pcl::PointCloud<pcl::PointXYZI>::Ptr gridmap_pts,
                       pcl::PointCloud<pcl::PointXYZI>::Ptr &filled_pts);
    
    void idxTrans(std::string idx, int &fir_idx, int &sec_idx);

    void ptLocal2global(pcl::PointXYZI input_pt, Eigen::Matrix4f l2g_mat, pcl::PointXYZI &output_pt);

    void uniquePts(pcl::PointCloud<pcl::PointXYZI>::Ptr all_pts, pcl::PointCloud<pcl::PointXYZI>::Ptr &unique_pts, std::list<int> &ls_idxs);
    
    void choseHighIdx(std::list<std::string> &ls_sortidxs, pcl::PointCloud<pcl::PointXYZI>::Ptr &gridmap_pts);

    void saveTraflowFil(std::list<std::string> ls_sortidxs, std::list<std::string> ls_remove_idxs, bool is_show_cover);

    void choseHighIpt(std::map<int, pcl::PointCloud<pcl::PointXYZI>::Ptr> frame2pbi,  
                      std::map<int, pcl::PointCloud<pcl::PointXYZI>::Ptr> &frame2chose_pbi,                 
                      std::list<std::string> ls_highi_idxs);
                    
    void chosePtsbyGrid(std::map<int, pcl::PointCloud<pcl::PointXYZI>::Ptr> frame2pbf, 
                        std::map<int, pcl::PointCloud<pcl::PointXYZI>::Ptr> &frame2chose_pbf,                 
                        std::list<std::string> ls_highi_idxs);

    void uniqueIdxs(std::list<int> idxs_ref,std::list<int> &idxs_needtofix);

    void creatMovePts(pcl::PointCloud<pcl::PointXYZI>::Ptr all_pts, pcl::PointCloud<pcl::PointXYZI>::Ptr &move_pts, int mode, float move_range_ = -1);

    bool isThroughEdge(int n_idx, int last_p_idx, int *edge_indexs);

    void saveLiserInfotxt();

    void saveLanetxt();

    void saveLaneEdge();

    void laneOptimize(AllPerceptronSets *p_allSets);

    void laneOptimize_(AllPerceptronSets *p_allSets);

    void filTraflowIdx(AllPerceptronSets *p_allSets, pcl::PointCloud<pcl::PointXYZI>::Ptr hgridmap_pts,
                       std::list<std::string> &ls_sortidxs, std::list<std::string> &ls_remove_idxs);
    
    void saveFilpts(std::map<int, pcl::PointCloud<pcl::PointXYZI>::Ptr> lisernum_filpc_map, int frame);

    void if_mkdir(std::string & directory_path);

    void savePCD(std::string save_path, std::string name, int frame, int debug_frame,
                 pcl::PointCloud<pcl::PointXYZI>::Ptr in_cloud_ptr);

    std::string getLiserinfoString();

    std::string getGlobalGridIdx(float x, float y, int &row_idx, int &col_idx);

    void inputMotionlane(pcl::PointCloud<pcl::PointXYZI>::Ptr lo_input_pts, int frame); ///<车道线运动补偿点云输入

    void inputPercept(PerceptronSet lo_percept_set, std::vector<int> label_vec);        ///<局部感知和点云标记输入

    void runLaneDetect();     ///< 创建车道线检测线程

    void lanedetectThread();  ///< 车道线检测线程函数
    
    void clearLiserInfoFile();
    void clearLaneFile();
    void clearLaneEdgeFile();

    void resetStartPt(pcl::PointCloud<pcl::PointXYZI>::Ptr motion_cloud,
                      pcl::PointCloud<pcl::PointXYZI>::Ptr raw_cloud, 
                      pcl::PointCloud<pcl::PointXYZI>::Ptr &reset_motion_cloud,
                      pcl::PointCloud<pcl::PointXYZI>::Ptr &reset_raw_cloud,
                      int turn_dir);

    std::thread lanedetect_thread_; ///< 车道线检测线程变量
    
private:
    bool is_debug;
    std::map<int, int> m_debug_frames;
    int m_minFrame;
    int m_maxFrame;
   
    float grid_width; // 栅格长宽
    int min_liser_num;
    int max_liser_num; 
    float grid_weight_th;
    Lidartype m_lidar_type;
    std::string m_savePath;
    std::string m_debugPath;
    std::string m_liserInfoPath;
    std::string m_lanetxtPath;
    std::string m_laneEdgePath;

    int m_stopStt = 0;   // 停车状态
    std::map<std::string, int> m_idx2weight; 
    std::map<int, Eigen::Matrix4f> m_frame2l2g_mat;
    std::map<int, std::vector<int>> m_frame2obj_nums;
    std::map<std::string, std::vector<std::string>> m_grid_idx2idx_pairs;    
    std::map<std::string, std::string>idx_pair2motion_grid_idx;
    std::map<int, pcl::PointCloud<pcl::PointXYZI>::Ptr> m_frame2pbf;
    std::map<int, pcl::PointCloud<pcl::PointXYZI>::Ptr> m_frame2pbw;
    std::map<int, pcl::PointCloud<pcl::PointXYZI>::Ptr> m_frame2pby_raw;    
    std::map<int, pcl::PointCloud<pcl::PointXYZI>::Ptr> m_frame2idx2pbmx;    
    std::map<int, std::map<int, pcl::PointCloud<pcl::PointXYZI>::Ptr>> m_frame2idx2pww;

    std::stringstream m_liserInfo_ss;
    std::stringstream m_lanetxt_ss; // 中心点
    std::stringstream m_laneww_ss;  // 边界点
    int res_pt_num;                 // 最终提取结果的点序

    bool lanedet_thread_run = true; ///< 车道线检测线程运行flag

    std::deque<pcl::PointCloud<pcl::PointXYZI>::Ptr> comp_points_deque_; ///< 存放输入运动补偿local pointcloud的双端队列
    std::deque<PerceptronSet> local_psets_deque_;                        ///< 存放输入的local感知结果的deque
    std::deque<std::vector<int>> labels_deque_;                          ///< 存放输入的label的deque
    std::deque<int> frames_deque_;                          ///< 存放输入的label的deque

    std::string liserinfo_string_;
    std::string lane_string_;

    int m_max_frame_ = 0;

    int m_intensity_th_           = 6;  //< 强度大于该阈值的点才进行波谷搜索
    int m_intensity_init_th       = 6;  //< 每次进行动态阈值计算前的初始阈值
    int m_max_intensity_th        = 7;  //< 每次进行动态阈值计算前的初始阈值

    int m_delta_intensity_th      = 6;  //< 强度差大于该阈值的点群, 才认为是车道线点
    int m_delta_intensity_init_th = 6;  //< 每次进行动态阈值计算前的初始阈值, 最好与m_delta_intensity_th相等

    int m_max_delta_intensity_th  = 8;  //< 强度差最大阈值
    int m_min_delta_intensity_th  = 2;  //< 强度差最小阈值

    int m_edge_inten_th           = 2;  //< 边缘波谷条件阈值
};
