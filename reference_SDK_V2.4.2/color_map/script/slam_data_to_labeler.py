# -*- coding: utf-8 -*-

import os
import shutil
import glob
import json
from scipy.spatial.transform import Rotation as R
import numpy as np
import argparse
import yaml

# 输入给labeler的相机图像列表
image_dirs = []

parser_path = 'tmp'   
save_path = 'tmp'
clip_path = 'tmp'

traj_file_name = 'traj_vehicle.txt'  #轨迹文件名---不变
bev_image_file_name = 'BEV.jpeg'
ibev_image_file_name = 'IBEV.jpeg'
merge_image_file_name = 'Merge.jpeg'

distance_threshold = 0.5  # meters
# global2bev  
offset_x = 0
offset_y = 0
resolution = 0


def generate_label_json(output_file_path):
    # 定义文件内容
    content = {
        'boundaries': {},
        'clipinfo': {},
        'crosswalk_nodes': {},
        'crosswalks': {},
        'global2bev': {},
        'groundmark_nodes': {},
        'groundmarks': {},
        'ignore_area_nodes': {},
        'ignore_areas': {},
        'inter_section_nodes': {},
        'inter_sections': {},
        'intersection_nodes': {},
        'intersections': {},
        'labellog': {},
        'lanelines': {},
        'lanes': {},
        'nodes': {},
        'road_divability_layer': {},
        'roi_areas': {},
        'skeletons': {},
        'stopline_nodes': {},
        'stoplines': {},
        'unstructured_area_nodes': {},
        'unstructured_areas': {},
        'version': '0.1'
    }

    # 将内容写入新文件
    with open(output_file_path, 'w') as file:
        json.dump(content, file, indent=4)    
    


def transform_coordinates(position, rotation):
    # Convert the position to image coordinates
    v1 = int((-position[0]+offset_x)/resolution)
    u1 = int((-position[1]+offset_y)/resolution)

    # Convert quaternion to euler angles
    r = R.from_quat(rotation)
    euler = r.as_euler('zyx', degrees=False)
    
    # Convert the yaw angle to the image coordinate system
    theta = -euler[0] + 0.5 * np.pi
    
    return [v1, u1, theta]


def copy_images_and_generate_json(clip_path, timestamp, position, rotation, base_dir, output_dir):
    # The image is named with the timestamp without the last 8 digits, plus any 8 digits
    timestamp = timestamp[:-8]  # remove last 8 digits for ambigulous mach
    json_record = {}

    # for image_dir in image_dirs:
    #     pattern = os.path.join(base_dir, clip_path, 'image', image_dir, f'{timestamp}*.jpeg')
    #     matches = glob.glob(pattern)
    #     if matches:
    #         # If there are multiple matches, just take the first one
    #         image_path = matches[0]
    #
    #         image_name = image_path.split('/')[-1].split('.')[0]
    #         # Copy the image to the output directory
    #         # dest_path = os.path.join(output_dir, f'images', image_dir, f'{image_name}.jpg')
    #         # os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    #         # shutil.copyfile(image_path, dest_path)
    #
    #         # Add the image information to the JSON record
    #         json_record[image_dir] = f'{image_name}'
    #
            # Transform the position and orientation to the image coordinate system

    #     else:
    #         print(f"No matching image for pattern: {pattern}")
    #         return None

    v1, u1, theta = transform_coordinates(position, rotation)
    json_record.update({
        'x': u1,
        'y': v1,
        'theta': theta,
        'source': 0
    })

    return json_record


def distance(p1, p2):
    return ((p1[0]-p2[0])**2 + (p1[1]-p2[1])**2 + (p1[2]-p2[2])**2)**0.5


def process_traj_file(traj_file, parser_path, out_put_file_path):
    json_records = []
    last_position = None
    with open(traj_file, 'r') as file:
        for line in file.readlines():
            if line.startswith('#'):
                continue
            data = line.split()
            timestamp = data[0]
            # timestamp, clip_path = data[0], data[-1]
            # clip_path = clip_path.split("/")[-1] #取出后面的部分
            position = [float(data[i]) for i in range(1, 4)]
            rotation = [float(data[i]) for i in range(4, 8)]
            if last_position is not None and distance(last_position, position) < distance_threshold:
                continue  # skip this row if the position hasn't moved enough
            last_position = position  # update the last position
            
            record = copy_images_and_generate_json(clip_path, timestamp, position, rotation, parser_path, out_put_file_path)
            if record is not None:
                json_records.append(record)
    return json_records



if __name__ == '__main__':
    # 创建命令行参数解析器
    parser = argparse.ArgumentParser(description='Process a YAML file.')
    parser.add_argument('--task_file', type=str, required=True, help='Path to the YAML file.')
    parser.add_argument('--bev_mask', type=str, required=True, help='bev mask')
        
    # 解析命令行参数
    args = parser.parse_args()
    # 读取YAML文件
    with open(args.task_file, 'r') as file:
        content = yaml.load(file, Loader=yaml.FullLoader)
    # 提取parser_path和save_path
    parser_path = content['parser_path']
    save_path = content['save_path']    
    clip_path = content['clips'][0]["clip_name"]
    bev_path = os.path.join(save_path, args.bev_mask)
    
    out_put_file_path = os.path.join(bev_path, 'labeler_input')
    resolution_file_path = os.path.join(bev_path, 'BEV_label.json') 
    bev_image_path = os.path.join(bev_path, bev_image_file_name) 
    ibev_image_path = os.path.join(bev_path, ibev_image_file_name)
    merge_image_path = os.path.join(bev_path, merge_image_file_name)
    output_bev_image_path = os.path.join(out_put_file_path, 'bev.jpg')
    output_ibev_image_path = os.path.join(out_put_file_path, 'ibev.jpg')
    output_merge_image_path = os.path.join(out_put_file_path, 'merge.jpg')
    output_json_path = os.path.join(out_put_file_path, 'label.json')
    traj_file_path = os.path.join(save_path, traj_file_name)
    
    # 创建输出文件夹
    os.makedirs(out_put_file_path, exist_ok=True)
    
    # 读取图像文件夹
    image_fold_dirs = os.path.join(parser_path, clip_path, 'image')
    image_dirs = [dir_name for dir_name in os.listdir(image_fold_dirs) if os.path.isdir(os.path.join(image_fold_dirs, dir_name))]
    
    # 读取resolution文件
    with open(resolution_file_path, 'r') as file:
        content = json.load(file)
    offset_x = content['global2bev']['offset_x']
    offset_y = content['global2bev']['offset_y']
    resolution = content['global2bev']['resolution']
    
    json_records = process_traj_file(traj_file_path, parser_path, out_put_file_path)
    
    # Save the JSON records to a file
    with open(os.path.join(out_put_file_path, 'keyframe.json'), 'w') as json_file:
        json.dump({'version': '0.4', 'keyframe': json_records}, json_file, indent=4)

    # shutil.copyfile(merge_image_path, output_merge_image_path)
    generate_label_json(output_json_path)
    try:
        shutil.copyfile(bev_image_path, output_bev_image_path)
        shutil.copyfile(ibev_image_path, output_ibev_image_path)
    except:
        print("Not found image file")

    print('Done!  ', out_put_file_path)