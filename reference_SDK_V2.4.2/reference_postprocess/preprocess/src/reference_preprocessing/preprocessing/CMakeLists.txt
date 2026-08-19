cmake_minimum_required(VERSION 2.8.3)
project(reference_preprocess)
SET(CMAKE_BUILD_TYPE "Release")
add_compile_options(-std=c++11 -Wno-deprecated)
set(CMAKE_CXX_STANDARD 11)
link_directories(lib)
link_directories(${PROJECT_SOURCE_DIR}/lib) 
link_directories(${PROJECT_SOURCE_DIR}/lib/map) 
link_directories(${PROJECT_SOURCE_DIR}/lib/map/third_party) 
link_directories(${PROJECT_SOURCE_DIR}/lib/map/third_party/g2o) 
link_directories(${PROJECT_SOURCE_DIR}/lib/rs_perception) 
link_directories(${PROJECT_SOURCE_DIR}/lib/driver) 
link_directories(${PROJECT_SOURCE_DIR}/lib/parser_bag) 
link_directories(${PROJECT_SOURCE_DIR}/lib/http) 
link_directories(${PROJECT_SOURCE_DIR}/lib/pcl) 
link_directories(${PROJECT_SOURCE_DIR}/lib/perception) 
link_directories(${PROJECT_SOURCE_DIR}/lib/data_check) 
## 添加感知依赖
# add_subdirectory(rs_reference_perception_release)

find_package(catkin REQUIRED  COMPONENTS 
                    std_msgs
                    roslib
                    roscpp
                    nav_msgs
                    rosbag
                    sensor_msgs
                    # pcl_conversions
                    # pcl_ros
                    tf

                    )

catkin_package(
    INCLUDE_DIRS include
)

## find PCL
find_package(VTK REQUIRED)
include_directories(${PCL_INCLUDE_DIRS})
link_directories(${PCL_LIBRARY_DIRS})
add_definitions(${PCL_DEFINITIONS})

find_package(OpenCV REQUIRED)
include_directories(${OpenCV_INCLUDE_DIRS})
link_directories(${OpenCV_LIBRARY_DIRS})

# find_package(Protobuf REQUIRED)
# include_directories(${PROTOBUF_INCLUDE_DIRS})
# link_directories(${PROTOBUF_LIBRARY})

find_package(Boost REQUIRED)

find_package(yaml-cpp REQUIRED)



# list(APPEND CMAKE_PREFIX_PATH "/usr/local/robosense_sdk")
# find_package(rs_common REQUIRED)
# include_directories(${RS_COMMON_INCLUDE_DIRS})
# message("RS_COMMON_LIBRARIES  ${RS_COMMON_LIBRARIES}")

# find_package(rs_lidar REQUIRED)
# include_directories(${RS_LIDAR_INCLUDE_DIRS})
# message("RS_LIDAR_LIBRARIES  ${RS_LIDAR_LIBRARIES}")

# find_package(rs_sensor REQUIRED)
# include_directories(${RS_SENSOR_INCLUDE_DIRS})
# message("RS_SENSOR_LIBRARIES  ${RS_SENSOR_LIBRARIES}")

include_directories(
    include
    # include/map
    # include/rs_perception
    # include/driver
    include/parser_bag
    ${catkin_INCLUDE_DIRS}
    ${Boost_INCLUDE_DIRS}
    # ${rslidar_pointcloud_INCLUDE_DIRS}
    # ${rs_map_INCLUDE_DIRS}
    # dependency/ndt_omp/include
    # proto
)
# message("-----------------")
# message(${catkin_LIBRARIES})
# message("-----------------")
# add_library(rs_parser_lidar_package src/parser_lidar_package.cpp)
# target_link_libraries(rs_parser_lidar_package ${Boost_LIBRARIES} ${catkin_LIBRARIES})
# perception
set(RS_PERCEPTION_LIB ${CMAKE_CURRENT_SOURCE_DIR}/lib/rs_perception)
find_library(RS_COMMON librs_perception_common.so ${RS_PERCEPTION_LIB} NO_DEFAULT_PATH)
# find_library(RS_PREPROCESSING librs_perception_preprocessing.so ${RS_PERCEPTION_LIB} NO_DEFAULT_PATH)
find_library(RS_CNN_DETECTION librs_perception_cnn_detection.so ${RS_PERCEPTION_LIB} NO_DEFAULT_PATH)
find_library(RS_DETECTION librs_perception_detection.so ${RS_PERCEPTION_LIB} NO_DEFAULT_PATH)
# find_library(RS_DYNAMIC_DETECTION librs_perception_dynamic_detection.so ${RS_PERCEPTION_LIB} NO_DEFAULT_PATH)
find_library(RS_TRACKING librs_perception_tracking.so ${RS_PERCEPTION_LIB} NO_DEFAULT_PATH)
find_library(RS_POSTPROCESSING librs_perception_postprocessing.so ${RS_PERCEPTION_LIB} NO_DEFAULT_PATH)
find_library(RS_PERCEPTION librs_perception_perception.so ${RS_PERCEPTION_LIB} NO_DEFAULT_PATH)
find_library(RS_FREESPACE_DETECTION librs_perception_freespace_detection.so ${RS_PERCEPTION_LIB} NO_DEFAULT_PATH)
# map
find_library(RS_D_COMMON_FUNCTION libd_common_function.so ${CMAKE_CURRENT_SOURCE_DIR}/lib/parser_bag NO_DEFAULT_PATH)
find_library(RS_D_DATA_CAPTURER libdata_capturer.so ${CMAKE_CURRENT_SOURCE_DIR}/lib/parser_bag NO_DEFAULT_PATH)
find_library(RS_D_DATA_SAVER libdata_saver.so ${CMAKE_CURRENT_SOURCE_DIR}/lib/parser_bag NO_DEFAULT_PATH)
find_library(RS_D_SENSOR_PROCESSOR libd_sensor_processor.so ${CMAKE_CURRENT_SOURCE_DIR}/lib/parser_bag NO_DEFAULT_PATH)

# parser_bag
#find_library(RS_READ_BAG librs_read_bag.so ${CMAKE_CURRENT_SOURCE_DIR}/lib/parser_bag NO_DEFAULT_PATH)
find_library(RS_PARSER_BAG librs_parser_bag.so ${CMAKE_CURRENT_SOURCE_DIR}/lib/parser_bag NO_DEFAULT_PATH)
#find_library(RS_DETECT_LANE librs_detect_lane.so ${CMAKE_CURRENT_SOURCE_DIR}/lib/parser_bag NO_DEFAULT_PATH)

# perception_app
find_library(RS_PERCEPTION_APP librs_perception_app.so ${CMAKE_CURRENT_SOURCE_DIR}/lib/parser_bag NO_DEFAULT_PATH)

# parser_lidar_package
#find_library(RS_PARSER_LIDAR_PACKAGE librs_parser_lidar_package.so ${CMAKE_CURRENT_SOURCE_DIR}/lib/parser_bag NO_DEFAULT_PATH)



# protobuf
find_library(RS_PROTOBUF librs_protobuf.so ${CMAKE_CURRENT_SOURCE_DIR}/lib/parser_bag NO_DEFAULT_PATH)

# utils
find_library(RS_UTILS librs_utils.so ${CMAKE_CURRENT_SOURCE_DIR}/lib/parser_bag NO_DEFAULT_PATH)

# gps_map
find_library(RS_GPS libgps.so ${CMAKE_CURRENT_SOURCE_DIR}/lib/parser_bag NO_DEFAULT_PATH)

# re_tracking
# find_library(RS_RE_TRACKING libre_tracking.so ${CMAKE_CURRENT_SOURCE_DIR}/lib/parser_bag NO_DEFAULT_PATH)
# find_library(RS_RE_TRACKING_BASE libre_tracking_base.so ${CMAKE_CURRENT_SOURCE_DIR}/lib/parser_bag NO_DEFAULT_PATH)

set(RS_BASE_DEPENDS ${RS_COMMON} ${RS_ROBOSENSE} ${RS_TRACKING}  ${RS_DETECTION}  ${RS_POSTPROCESSING} ${RS_COMMON}
${RS_MODULE_MANAGER} ${catkin_LIBRARIES} ${OpenCV_LIBS} ${libpcap_LIBRARIES} ${OPENSSL_LIBRARIES}) #

set(RS_CNN_DEPENDS ${RS_CNN_DETECTION} ${RS_CNN_BASE} ${CUDA_LIBRARIES} ${TENSORRT_NVPARSER_LIBRARY} ${TENSORRT_NVINFER_LIBRARY})
# add_library(rs_http_request src/http_request.cpp)

include_directories(${rs_perception_INCLUDE_DIRS})


# add_library(rs_protobuf
#   proto/perceptron.pb.h 
#   proto/perceptron.pb.cc
#   proto/localization.pb.cc
#   proto/localization.pb.h
#   proto/road_region.pb.cc
#   proto/road_region.pb.h
#   proto/conti_radar.pb.cc
#   proto/conti_radar.pb.h
#   proto/common.pb.cc
#   proto/common.pb.h
# )
# target_link_libraries(rs_protobuf ${PROTOBUF_LIBRARIES})

add_executable(${PROJECT_NAME}_node node/preprocess_node.cpp)

target_link_libraries(${PROJECT_NAME}_node
                    #${RS_READ_BAG}
                    ${RS_PERCEPTION_APP}
                    #${RS_DETECT_LANE}
                    #${RS_HTTP_REQUEST}
                    ${RS_PROTOBUF}
                    ${PROTOBUF_LIBRARIES}
                    ${RS_PARSER_BAG}
                    ${catkin_LIBRARIES} 
                    ${RS_UTILS}
                    #${RS_PARSER_LIDAR_PACKAGE}
                    ${RS_GPS}
                    ${RS_D_DATA_CAPTURER}
                    ${RS_D_DATA_SAVER}
                    # frontend_offline 
                    # mapping
                    # rs_common
                    # rs_sensor
                    # rs_lidar
		${RS_PERCEPTION_LIBS}
)

