cmake_minimum_required(VERSION 3.10)
project(test_key)

set(CMAKE_CXX_STANDARD 11)
set(CMAKE_CXX_STANDARD_REQUIRED True)


add_executable(${PROJECT_NAME} demo_test_key.cpp)


target_link_directories(${PROJECT_NAME}
    PRIVATE
    ${PROJECT_SOURCE_DIR}/../../lib
)
target_include_directories(${PROJECT_NAME}
        PRIVATE
        ${PROJECT_SOURCE_DIR}/../../include
)

target_link_libraries(${PROJECT_NAME} PRIVATE rs_key_platform pthread)