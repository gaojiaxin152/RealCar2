#ifndef CROPBOXRMGROUND_H
#define CROPBOXRMGROUND_H

#include <stdio.h>
#include <iostream>
#include <sys/types.h>
#include <sys/stat.h>

#include <map>
#include <vector>
#include <list>
#include <set>
#include <string>
#include <pcl/io/pcd_io.h>
#include <pcl/filters/crop_box.h>
#include <pcl/filters/passthrough.h>
#include <pcl/common/common.h>
#include <math.h> 
#include <cmath>
#include <numeric>
#include <algorithm>

#include "perceptron.pb.h"
#include "google/protobuf/io/coded_stream.h"
#include "google/protobuf/io/zero_copy_stream_impl.h"

#define pi 3.14159

struct Pointxyz
{
    float x;
    float y;
    float z;
};

struct Point{
    float x;
    float y;
    float z;
    float i;
    int l_num;
    float p_angle;
    float dist;
};

std::map<int, int> crop_box_rm_ground(pcl::PointCloud<pcl::PointXYZI>::Ptr in_cloud_ptr,
                                    robosense::reference::PerceptronSet *pset);

// pcl::PointCloud<pcl::PointXYZI>::Ptr loadPCD(std::string path);

// bool read_all_percept_sets_from_bin(std::string file_path, robosense::reference::AllPerceptronSets *p_allSets);

// bool save2bin(std::string path, bool is_txt, robosense::reference::AllPerceptronSets &allSets);

#endif