#include <iostream>

#include <cstdlib>

#include <rosbag/bag.h>
#include <rosbag/view.h>
#include <std_msgs/Int32.h>
#include <std_msgs/String.h>

#include <boost/foreach.hpp>
#include <nav_msgs/Odometry.h>
#include <string>
#include <sys/socket.h>

#include "sensor_parser/parser_bag.h"
#include "connection/rs_socket.h"
#define foreach BOOST_FOREACH


int main(int argc, char *argv[])
{
    ros::init(argc, argv, "parser_bag_node");
    ros::NodeHandle node;
    ros::NodeHandle priv_nh("~");
    
    robosense::ParserBag parser_bag(node, priv_nh);
    // parser_bag.initPerception();
    parser_bag.parser();
    return 0;
}
