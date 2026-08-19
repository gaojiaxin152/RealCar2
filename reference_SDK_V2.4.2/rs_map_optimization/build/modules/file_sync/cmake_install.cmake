# Install script for directory: /media/sti/work/Ives.zhang/workspace/reference_driving_and_parking/modules/rs_map_optimization/modules/file_sync

# Set the install prefix
if(NOT DEFINED CMAKE_INSTALL_PREFIX)
  set(CMAKE_INSTALL_PREFIX "/home/sti/workspace/rs_map_optimization")
endif()
string(REGEX REPLACE "/$" "" CMAKE_INSTALL_PREFIX "${CMAKE_INSTALL_PREFIX}")

# Set the install configuration name.
if(NOT DEFINED CMAKE_INSTALL_CONFIG_NAME)
  if(BUILD_TYPE)
    string(REGEX REPLACE "^[^A-Za-z0-9_]+" ""
           CMAKE_INSTALL_CONFIG_NAME "${BUILD_TYPE}")
  else()
    set(CMAKE_INSTALL_CONFIG_NAME "Release")
  endif()
  message(STATUS "Install configuration: \"${CMAKE_INSTALL_CONFIG_NAME}\"")
endif()

# Set the component getting installed.
if(NOT CMAKE_INSTALL_COMPONENT)
  if(COMPONENT)
    message(STATUS "Install component: \"${COMPONENT}\"")
    set(CMAKE_INSTALL_COMPONENT "${COMPONENT}")
  else()
    set(CMAKE_INSTALL_COMPONENT)
  endif()
endif()

# Install shared libraries without execute permission?
if(NOT DEFINED CMAKE_INSTALL_SO_NO_EXE)
  set(CMAKE_INSTALL_SO_NO_EXE "1")
endif()

# Is this installation the result of a crosscompile?
if(NOT DEFINED CMAKE_CROSSCOMPILING)
  set(CMAKE_CROSSCOMPILING "FALSE")
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
  if(EXISTS "$ENV{DESTDIR}/home/sti/workspace/rs_map_optimization/lib/libfile_sync.so" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}/home/sti/workspace/rs_map_optimization/lib/libfile_sync.so")
    file(RPATH_CHECK
         FILE "$ENV{DESTDIR}/home/sti/workspace/rs_map_optimization/lib/libfile_sync.so"
         RPATH "")
  endif()
  list(APPEND CMAKE_ABSOLUTE_DESTINATION_FILES
   "/home/sti/workspace/rs_map_optimization/lib/libfile_sync.so")
  if(CMAKE_WARN_ON_ABSOLUTE_INSTALL_DESTINATION)
    message(WARNING "ABSOLUTE path INSTALL DESTINATION : ${CMAKE_ABSOLUTE_DESTINATION_FILES}")
  endif()
  if(CMAKE_ERROR_ON_ABSOLUTE_INSTALL_DESTINATION)
    message(FATAL_ERROR "ABSOLUTE path INSTALL DESTINATION forbidden (by caller): ${CMAKE_ABSOLUTE_DESTINATION_FILES}")
  endif()
file(INSTALL DESTINATION "/home/sti/workspace/rs_map_optimization/lib" TYPE SHARED_LIBRARY FILES "/media/sti/work/Ives.zhang/workspace/reference_driving_and_parking/modules/rs_map_optimization/build/modules/file_sync/libfile_sync.so")
  if(EXISTS "$ENV{DESTDIR}/home/sti/workspace/rs_map_optimization/lib/libfile_sync.so" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}/home/sti/workspace/rs_map_optimization/lib/libfile_sync.so")
    file(RPATH_CHANGE
         FILE "$ENV{DESTDIR}/home/sti/workspace/rs_map_optimization/lib/libfile_sync.so"
         OLD_RPATH "/media/sti/work/Ives.zhang/workspace/reference_driving_and_parking/modules/rs_map_optimization/build/modules/rally/rally_common:/media/sti/work/Ives.zhang/workspace/reference_driving_and_parking/modules/rs_map_optimization/build/modules/rally/rally_core:/media/sti/work/Ives.zhang/workspace/reference_driving_and_parking/modules/rs_map_optimization/build/modules/rally/rally_utils:"
         NEW_RPATH "")
    if(CMAKE_INSTALL_DO_STRIP)
      execute_process(COMMAND "/usr/bin/strip" "$ENV{DESTDIR}/home/sti/workspace/rs_map_optimization/lib/libfile_sync.so")
    endif()
  endif()
endif()

if("x${CMAKE_INSTALL_COMPONENT}x" STREQUAL "xUnspecifiedx" OR NOT CMAKE_INSTALL_COMPONENT)
endif()

