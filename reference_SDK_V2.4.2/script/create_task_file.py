import os
import yaml
import argparse
import shutil

# 创建命令行参数解析器
parser = argparse.ArgumentParser(description='Generate YAML file.')
parser.add_argument('--mode', choices=['mapping', 'evaluation', 'test'], help='Mode to run the script.')
parser.add_argument('--data_path', help='Need data_path input')

# 解析命令行参数
args = parser.parse_args()
mode = args.mode
data_path = args.data_path
# 根据模式设置 parser_path 和 save_path
if mode == 'mapping':
    parser_path = "/home/sti/map"
    save_path = "/home/sti/map/result"
    yaml_name = "task_mapping.yaml"
elif mode == 'evaluation':
    parser_path = data_path
    save_path = os.path.join(data_path, "result")
    yaml_name = "task_evaluation.yaml"
elif mode == 'test':
    parser_path = data_path
    save_path = os.path.join(data_path, "result")
    yaml_name = "task_file.yaml"
else:
    raise ValueError("Invalid mode.")

# 其他可修改字段
bag_path = data_path
workspace_calibration_path = "/home/sti/workspace/config"
yaml_save_path = data_path

# ------------------------------------------------------------------------------
# 从 info.yaml 中提取 car_label
try:
    with open(os.path.join(bag_path, "info.yaml"), 'r') as file:
        info_yaml_content = yaml.safe_load(file)
    car_label = info_yaml_content.get('car_label', '') + ".yaml"
except FileNotFoundError:
    car_label = ''

calibration_file = ''
# 如果数据路径下有calibrate_file

if car_label:
    calibration_files = [f for f in os.listdir(data_path) if f.startswith(car_label)]
    if calibration_files:
        calibration_file = sorted(calibration_files)[-1]
        calibration_file_path = os.path.join(data_path, calibration_file)
    else:
        calibration_file = ''
# 初始化 calibration_file 为空字符串


# 当 car_label 存在时
if car_label and not calibration_files:
    calibration_files = [f for f in os.listdir(workspace_calibration_path) if f.startswith(car_label)]
    if calibration_files:
        calibration_file = sorted(calibration_files)[-1]
        calibration_file_path = os.path.join(workspace_calibration_path, calibration_file)
        shutil.copyfile(calibration_file_path, data_path)
        calibration_file_path = os.path.join(data_path, calibration_file)
    else:
        calibration_file = ''


# 当 calibration_file 仍为空时（包括 car_label 为空或没有找到匹配文件）
if not calibration_file:
    try:
        with open(os.path.join(workspace_calibration_path, "sensors.yaml"), 'r') as file:
            pass
        # 从 sensors.yaml 中提取信息
        calibration_file = "sensors.yaml"
        calibration_file_path = os.path.join(workspace_calibration_path, calibration_file)
        if calibration_file:
            shutil.copyfile(calibration_file_path, data_path)
            calibration_file_path = os.path.join(data_path, calibration_file)
    except FileNotFoundError:
        raise ValueError("sensors.yaml not found.")

# 最后，检查 calibration_file 是否仍然为空，如果是，则报错
if not calibration_file:
    raise ValueError("No suitable calibration file found.")
else:
    print(f"\033[1;34mCalibration: {calibration_file_path}\033[0m")

# ------------------------------------------------------------------------------
# 扫描 bag_path 目录，找到所有以 .bag 结尾的文件（这里假设只有一个）
bag_files = [f for f in os.listdir(bag_path) if f.endswith('.bag')]
bag_file = os.path.splitext(bag_files[0])[0] if bag_files else ''

# ------------------------------------------------------------------------------
# 创建一个有序的字典来存储所有字段
fields = {
    "task_type": "mapping",
    "scene": "urban",
    "bag_file": os.path.join(bag_path, bag_files[0]) if bag_files else '',
    "parser_path": parser_path,
    "save_path": save_path,
    "calibration_file": calibration_file_path,
    "clips": [{"idx": 1, "clip_name": "raw"}]
}

# 将新生成的 yaml 文件保存，覆盖原文件
yaml_path = os.path.join(yaml_save_path, yaml_name)
with open(yaml_path, 'w') as file:
    yaml.safe_dump(fields, file, sort_keys=False)

# 打印成功信息和保存地址
print(f"Done! {yaml_path}")

# 根据标定文件生成parser配置文件
