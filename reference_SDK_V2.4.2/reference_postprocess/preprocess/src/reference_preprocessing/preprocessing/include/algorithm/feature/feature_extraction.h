/*
 * @Description: 
 * @Version: 1.0
 * @Author: Lex Wang
 * @Date: 2020-03-19 15:45:47
 * @LastEditors: Lex Wang
 * @LastEditTime: 2020-04-24 21:50:41
 */
#ifndef FEATURE_EXTRACTION_H_
#define FEATURE_EXTRACTION_H_
#include <stdio.h>
#include <sys/time.h>
#include <fstream>
#include <iostream>
#include <time.h>
#include <thread>
#include <map>
#include <string>
#include <vector>
#include <pcl/io/pcd_io.h>
#include <pcl/filters/conditional_removal.h>
#include <pcl/filters/statistical_outlier_removal.h>
#include <pcl/filters/crop_box.h>
#include <pcl/filters/extract_indices.h>
#include <math.h>
#include <mutex>
#include <iomanip>

#include "perceptron.pb.h"
#include "object_cloud_index.pb.h"
#include "google/protobuf/io/coded_stream.h"
#include "google/protobuf/io/zero_copy_stream_impl.h"
#include "utils/utils.h"

using namespace robosense::reference;

extern std::vector<int> label_vec;

void log_all_percept(AllPerceptronSets *p_allSets);

bool read_all_percept_sets_from_bin(std::string file_path, AllPerceptronSets *p_allSets);
// void savePCD(std::string save_path,
//              pcl::PointCloud<pcl::PointXYZI>::Ptr in_cloud_ptr);

int txt2vec(std::string line, std::vector<int> &label_vec);

class FeatureExtract
{
public:
    std::map<int, int> objs_map;
    std::vector<int> roi_vec;
    std::string data_path;
    std::string mark_txt_path;
    std::map<std::vector<int>, std::vector<int>> gridmap;
    std::map<std::vector<int>, std::vector<int>> deepmap;
    std::map<std::vector<int>, std::vector<float>> edgemap;
    std::map<std::vector<int>,int> obj_area_map;
    std::map<int,std::vector<float>> last_point_map;
    float car_l = 200;
    float car_w = 160;

    FeatureExtract(std::string main_path);

    ~FeatureExtract();

    void init();

    int DetectEdge(PerceptronSet percept_set, pcl::PointCloud<pcl::PointXYZI>::Ptr readPointPtr, std::vector<int> &label_vec, int index);

    int FilterObjectByVec(PerceptronSet percept_set, pcl::PointCloud<pcl::PointXYZI>::Ptr in_cloud,
                          pcl::PointCloud<pcl::PointXYZI>::Ptr &out_cloud,
                          std::vector<int> &label_vec, int index);

    int fusionAllGrid(PerceptronSet percept, pcl::PointCloud<pcl::PointXYZI>::Ptr readPointPtr,
                      std::vector<int> &label_vec, int index);

    int txt2vec(std::vector<int> &label_vec);

    int txt2vec(std::string line, std::vector<int> &label_vec);

    void coutMapSize(int index);

    void UpdateEdgemap(std::vector<int> keyvec,std::vector<float> &edge_value,float x,float y,float z,float addn);

    void feature_extract(PerceptronSet percept, pcl::PointCloud<pcl::PointXYZI>::Ptr readPointPtr,
                         pcl::PointCloud<pcl::PointXYZI>::Ptr motion_cloud,
                         std::vector<int> &label_vec, int index);

    int save(std::string grid_path, std::string deep_path,
             std::string edge_path, std::string point_path);

    void setCropxy(float xlimit,float ylimit);

    //思考和完成其中成员变量的设计
private:
    std::mutex filter_mutex_;

    std::map<std::vector<int>, std::vector<float>> feature_map;

    std::vector<int> filterCloud(pcl::PointCloud<pcl::PointXYZI>::Ptr in_cloud_ptr,
                                 float yaw, float l, float w, float h, float x, float y, float z,
                                 pcl::PointCloud<pcl::PointXYZI>::Ptr out_cloud_ptr, bool is_negative);

    std::vector<int> filterByVec(pcl::PointCloud<pcl::PointXYZI>::Ptr in_cloud_ptr,
                                 float yaw, float l, float w, float h, float x, float y, float z);

    void savePCD(std::string save_path,
                 pcl::PointCloud<pcl::PointXYZI>::Ptr in_cloud_ptr);

    int save_map(std::string save_path, std::map<std::vector<int>, std::vector<int>> gridmap);

    int save_map(std::string save_path, std::map<std::vector<int>, std::vector<float>> gridmap);

    int save_map(std::string save_path, std::map<std::vector<int>, int> edgemap);

    int save_map(std::string save_path,std::map<int,std::vector<float>> point_map);

    void saveProto(std::string path, ObjectCloudIndex &proto);

    void getlastpoint(pcl::PointCloud<pcl::PointXYZI>::Ptr in_cloud_ptr,std::vector<float> &p_v,
                     float posex,float posey,float posez);
                     
    bool read_ObjectCloudIndex_from_bin(std::string file_path, ObjectCloudIndex *p_index);
};

#endif
