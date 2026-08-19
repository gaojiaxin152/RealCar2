# -*- coding: utf-8 -*-

import yaml
import json
import pandas as pd
import os
import argparse


# Define all the file paths at the beginning
calibration_yaml_file_name = "tmp"   #标定参数文件, 指定标定参数
txt_file_name = "traj_vehicle.txt"  #轨迹文件


# 创建命令行参数解析器
parser = argparse.ArgumentParser(description='Process a YAML file.')
parser.add_argument('--task_file', type=str, required=True, help='Path to the YAML file.')
# 解析命令行参数
args = parser.parse_args()
# 读取YAML文件
with open(args.task_file, 'r') as file:
    yaml_data = yaml.load(file, Loader=yaml.FullLoader)
    

parser_path = yaml_data["parser_path"]  
save_path = yaml_data["save_path"]  
clip_name_content = [clip["clip_name"] for clip in yaml_data["clips"] ]
calibration_yaml_file_name = yaml_data["calibration_file"]


# Load the calibration yaml file
with open(calibration_yaml_file_name) as yaml_file:
    calibration_yaml_data = yaml.safe_load(yaml_file)

# Get the calibration data from the yaml file
for lidar in calibration_yaml_data["sensors"]["lidar"]:
    # MARK 需要修改适配最新版本
    if "middle" in lidar.get("topic", ""):
        calibration_data = [
            lidar["calibration"]["x"],
            lidar["calibration"]["y"],
            lidar["calibration"]["z"],
            lidar["calibration"]["roll"],
            lidar["calibration"]["pitch"],
            lidar["calibration"]["yaw"]
        ]
        break

# Load the new txt file, skipping the first row (header)
traj_data = pd.read_csv(os.path.join(yaml_data["save_path"], txt_file_name), sep=" ", header=None, skiprows=1)

# Convert the data to float
traj_data = traj_data.apply(pd.to_numeric, errors='coerce')

# Convert the first column (timestamp) to string
traj_data[0] = traj_data[0].astype(str)

# Get the trajectory data from the txt file, keeping only the columns for "timestamp", "x", "y", "z", "q_x", "q_y", "q_z", "q_w"
traj_data_values = traj_data.iloc[:, :8].values.tolist()

# Convert the first column (timestamp) back to integer
for row in traj_data_values:
    row[0] = int(row[0])

# Create a new json data structure
new_json_data = {
    "statistics": {
        "00": {
            "capsuleCalibration": calibration_data,
            "GTCloudPath" : [os.path.join(save_path, "gt_cloud_data")],
            "GTClipPath": [os.path.join(parser_path, clip_name) for clip_name in clip_name_content],
            "trajData": traj_data_values
        }
    }
}

# Save the updated json data to a new file
with open(os.path.join(yaml_data["save_path"], "gt_info.json"), "w") as json_file:
    json.dump(new_json_data, json_file, ensure_ascii=False) 

print("Done! " + os.path.join(yaml_data["save_path"], "gt_info.json"))