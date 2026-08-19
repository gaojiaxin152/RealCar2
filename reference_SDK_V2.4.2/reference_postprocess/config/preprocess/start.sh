lidar_type: "RBB" # RS32 单个32。 RS128 单个128。 DoubleRS32 双32。 RBB 128+双BP

gps:
  topic: /navsat/fix
  calibration:
    x: -1.27
    y: 0
    z: 0
    roll: 0
    pitch: 0
    yaw: 0

imu:
  topic: /imu/data

rtk_odom: 
  topic: /navsat/fix/odom

lidar:
  - lidar_config:
      is_base: true
      model: "RS128"
      frame_id: "/middle_lidar"
      packet_topic: /left/rslidar_packets
      difop_packet_topic: /left/rslidar_packets_difop
      calibration:
        x: 0.865
        y: 0
        z: 1.627682
        roll: 0.0038885855002140602
        pitch: -0.014135058479011047
        yaw: -0.0011890982835524888

radar:
  base_radar_config:
    file_name: "ori_radar.bin"


use_rtk_mapping: false


preprocess:
  file: 
    remove_historical_file: true
    save_pointcloud_proto_bin: false # 点云proto bin文件
    save_radar_proto_bin: true # radar检测结果
    save_local_lidar_proto_bin: true # 局部坐标系感知结果
    save_global_lidar_proto_bin: true # 全局坐标系感知结果
  
  run:  
    sensor_parser:
      run: true
    mapping:
      run: true
    perception:
      run: true
    global_transform:
      run: true
