#ifndef DBSCAN_H
#define DBSCAN_H

#include <vector>

struct Point{
    float x;
    float y;
    float z;
    float i;
    int l_num;
    float p_angle;
    float dist;
};

int dbscan(const std::vector<Point> &input, std::vector<int> &labels, float eps, int min);

#endif /*DBSCAN_H*/
