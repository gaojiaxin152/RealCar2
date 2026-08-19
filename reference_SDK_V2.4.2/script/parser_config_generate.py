import copy
import sys
import yaml

parser_config_path = "/home/sti/workspace/rosbag_parser/config/usr_config_bak.yaml"
parser_save_path = "/home/sti/workspace/rosbag_parser/config/usr_config.yaml"

color_config_path = "/home/sti/workspace/color_map/config/colormap_bak.yaml"
color_config_path_mapqr = "/home/sti/workspace/color_map/config/colormap_mapqr.yaml"
color_save_path = "/home/sti/workspace/color_map/config/colormap.yaml"

post_config_path = "/home/sti/workspace/parking_postprocess/config/colormap_bak.yaml"
post_save_path = "/home/sti/workspace/parking_postprocess/config/colormap.yaml"

laneimage_config_path = "/home/sti/workspace/parking_postprocess/config/colormap_bak.yaml"
laneimage_save_path = "/home/sti/workspace/parking_postprocess/config/laneimage.yaml"

# 获取task_yaml路径
if 4 > len(sys.argv) > 2:
    task_yaml_path = sys.argv[2]
else:
    print(f"\033[1;31mParameter doesn't equal one!!!!!\033[0m")
    exit(1)

# 获取标定文件路径
try:
    with open(task_yaml_path, 'r') as file:
        info_yaml_content = yaml.safe_load(file)
    calibration_file = info_yaml_content.get('calibration_file', '')
except FileNotFoundError:
    calibration_file = ''
    print(f"\033[1;31mopen {task_yaml_path} failed!!!!!\033[0m")
    exit(1)

# 读取标定文件参数
try:
    with open(calibration_file, 'r') as file:
        sensors = yaml.safe_load(file)
except FileNotFoundError:
    sensors = ''
    print(f"\033[1;31mopen {calibration_file} failed!!!!!\033[0m")
    exit(1)

# 读取config文件参数
try:
    with open(parser_config_path, 'r') as file:
        parser_config = yaml.safe_load(file)
except FileNotFoundError:
    sensors = ''
    print(f"\033[1;31mopen {parser_config_path} failed!!!!!\033[0m")
    exit(1)

if sys.argv[1] == "normal":
    color_config_path = color_config_path
elif sys.argv[1] == "mapqr":
    color_config_path = color_config_path_mapqr
try:
    with open(color_config_path, 'r') as file:
        color_config = yaml.safe_load(file)
except FileNotFoundError:
    sensors = ''
    print(f"\033[1;31mopen {color_config_path} failed!!!!!\033[0m")
    exit(1)

try:
    with open(post_config_path, 'r') as file:
        post_config = yaml.safe_load(file)
except FileNotFoundError:
    sensors = ''
    print(f"\033[1;31mopen {post_config_path} failed!!!!!\033[0m")
    exit(1)

parser_config['parser']['save_lists'] = []
laneimage_config = copy.deepcopy(post_config)

# 修改相机解析list
parser_config['parser']['sensors']['images'] = []
if "camera_cfg_for_SDK" not in sensors:
    if "camera" in sensors['sensors'] and "NoneType" not in str(type(sensors['sensors']['camera'])):
        direction = []
        for item in sensors['sensors']['camera']:
            if item['parse']:
                parser_config['parser']['sensors']['images'].append({'topic': item['topic']})
                parser_config['parser']['save_lists'].append({'topic': item['topic']})
                if "colormap_direction" in item:
                    if item["colormap_direction"] == "front":
                        if item["colormap_direction"] not in direction:
                            color_config["cam_frontwide_topic"] = str.split(item["topic"], "/")[1]
                            post_config["file_sync"]["cam_frontwide_topic"] = str.split(item["topic"], "/")[1]
                            direction.append("front")
                            continue
                        else:
                            print(f"\033[1;31mRedundant colormap_direction detected, check the calibration file\033[0m")
                            exit(1)
                    if item["colormap_direction"] == "right":
                        if item["colormap_direction"] not in direction:
                            color_config["cam_right_topic"] = str.split(item["topic"], "/")[1]
                            post_config["file_sync"]["cam_right_topic"] = str.split(item["topic"], "/")[1]
                            direction.append("right")
                            continue
                        else:
                            print(f"\033[1;31mRedundant colormap_direction detected, check the calibration file\033[0m")
                            exit(1)
                    if item["colormap_direction"] == "back":
                        if item["colormap_direction"] not in direction:
                            color_config["cam_back_topic"] = str.split(item["topic"], "/")[1]
                            post_config["file_sync"]["cam_back_topic"] = str.split(item["topic"], "/")[1]
                            direction.append("back")
                            continue
                        else:
                            print(f"\033[1;31mRedundant colormap_direction detected, check the calibration file\033[0m")
                            exit(1)
                    if item["colormap_direction"] == "left":
                        if item["colormap_direction"] not in direction:
                            color_config["cam_left_topic"] = str.split(item["topic"], "/")[1]
                            post_config["file_sync"]["cam_left_topic"] = str.split(item["topic"], "/")[1]
                            direction.append("left")
                            continue
                        else:
                            print(f"\033[1;31mRedundant colormap_direction detected, check the calibration file\033[0m")
                            exit(1)
else:
    if "camera" in sensors['sensors'] and "NoneType" not in str(type(sensors['sensors']['camera'])):
        # 获取配置文件中后处理需要使用的相机topic
        camera_for_SDK = []
        for item in sensors['camera_cfg_for_SDK']['color_map']:
            if sensors['camera_cfg_for_SDK']['color_map'][item] not in camera_for_SDK:
                camera_for_SDK.append(sensors['camera_cfg_for_SDK']['color_map'][item])

        for item in sensors['camera_cfg_for_SDK']['target_detection']:
            if sensors['camera_cfg_for_SDK']['target_detection'][item] not in camera_for_SDK:
                camera_for_SDK.append(sensors['camera_cfg_for_SDK']['target_detection'][item])

        # 修改解析模块配置文件内容
        for item in sensors['sensors']['camera']:
            if item['parse'] or item['topic'] in camera_for_SDK:
                parser_config['parser']['sensors']['images'].append({'topic': item['topic']})
                parser_config['parser']['save_lists'].append({'topic': item['topic']})

        # 修改colormap模块配置文件内容
        for item in ["front", "right", "back", "left"]:
            cfg_diretion = {
                "front": "cam_frontwide_topic",
                "right": "cam_right_topic",
                "back": "cam_back_topic",
                "left": "cam_left_topic"
            }
            if (item in sensors['camera_cfg_for_SDK']['color_map'] and
                    sensors['camera_cfg_for_SDK']['color_map'][item] is not None):
                color_config[cfg_diretion[item]] = (
                    str.split(sensors['camera_cfg_for_SDK']['color_map'][item], "/"))[1]
            else:
                color_config[cfg_diretion[item]] = ""

            if (item in sensors['camera_cfg_for_SDK']['color_map'] and
                    sensors['camera_cfg_for_SDK']['color_map'][item] is not None):
                post_config["file_sync"][cfg_diretion[item]] = (
                    str.split(sensors['camera_cfg_for_SDK']['color_map'][item], "/"))[1]
            else:
                post_config["file_sync"][cfg_diretion[item]] = ""

            if (item in sensors['camera_cfg_for_SDK']['target_detection'] and
                    sensors['camera_cfg_for_SDK']['target_detection'][item] is not None):
                laneimage_config["file_sync"][cfg_diretion[item]] = (
                    (str.split(sensors['camera_cfg_for_SDK']['target_detection'][item], "/"))[1]
                    if item == "front" else "")
            else:
                laneimage_config["file_sync"][cfg_diretion[item]] = ""

# 修改Lidar解析list
sensors_lidar_num = len(sensors.get('sensors', '').get('lidar', ''))
config_lidar_num = len(parser_config['parser']['sensors'].get('lidars', ''))


def config_change(parser_config, sensors, i):
    parser_config['parser']['sensors']['lidars'][i]['topic'] = sensors['sensors']['lidar'][i]['topic']
    parser_config['parser']['sensors']['lidars'][i]["driver"]['is_two_topic'] = \
        (not sensors['sensors']['lidar'][i]['is_scans_packet']) \
            if 'is_scans_packet' in sensors['sensors']['lidar'][i] \
            else False
    parser_config['parser']['sensors']['lidars'][i]['driver']['split_angle'] = (
        sensors)['sensors']['lidar'][i]['split_angle'] \
        if "split_angle" in sensors['sensors']['lidar'][i] \
        else 0
    parser_config['parser']['sensors']['lidars'][i]['driver']['max_distance'] = 240
    parser_config['parser']['sensors']['lidars'][i]['driver']['lidar_type'] = sensors['sensors']['lidar'][i][
        'lidar_type']
    parser_config['parser']['save_lists'].append({'topic': parser_config['parser']['sensors']['lidars'][i]['topic']})

    return parser_config


if sensors_lidar_num == config_lidar_num:
    for i in range(sensors_lidar_num):
        parser_config = config_change(parser_config, sensors, i)
elif sensors_lidar_num < config_lidar_num:
    index = 0
    for i in range(config_lidar_num):
        if i < sensors_lidar_num:
            parser_config = config_change(parser_config, sensors, i)
        else:
            parser_config['parser']['sensors']['lidars'].remove(parser_config['parser']['sensors']['lidars'][i - index])
            index += 1
elif sensors_lidar_num > config_lidar_num:
    for i in range(sensors_lidar_num):
        if i < config_lidar_num:
            parser_config = config_change(parser_config, sensors, i)
        else:
            lidar = parser_config['parser']['sensors']['lidars'][i - 1].copy()
            lidar['driver'] = parser_config['parser']['sensors']['lidars'][i - 1]['driver'].copy()
            parser_config['parser']['sensors']['lidars'].append(lidar)
            parser_config = config_change(parser_config, sensors, i)

# 修改RTK解析list
parser_config['parser']['sensors']['rtk']['imu_topic'] = sensors['sensors']['rtk']['imu_topic']
parser_config['parser']['sensors']['rtk']['gnss_topic'] = sensors['sensors']['rtk']['gps_topic']
parser_config['parser']['sensors']['rtk']['odom_topic'] = sensors['sensors']['rtk']['odom_topic']

with open(parser_save_path, 'w') as file:
    yaml.safe_dump(parser_config, file, sort_keys=False)
with open(color_save_path, 'w') as file:
    yaml.safe_dump(color_config, file, sort_keys=False)
with open(post_save_path, 'w') as file:
    yaml.safe_dump(post_config, file, sort_keys=False)
with open(laneimage_save_path, 'w') as file:
    yaml.safe_dump(laneimage_config, file, sort_keys=False)