import os
import numpy as np
import json
import argparse
import yaml

def parse_args():
    # 创建命令行参数解析器
    parser = argparse.ArgumentParser(description='Process a YAML file.')
    parser.add_argument('--task_file', type=str, required=True, help='Path to the YAML file.')
    # 解析命令行参数
    args = parser.parse_args()
    # 读取YAML文件
    with open(args.task_file, 'r') as file:
        yaml_data = yaml.load(file, Loader=yaml.FullLoader)
        save_path = yaml_data["save_path"]  
    
    return save_path


def trans_pcd2dict(ascii_file):
    uv_to_z = {}
    with open(ascii_file, 'rb') as f:
        for line in f:
            lstr = line.decode('UTF-8')
            if lstr[0].isdigit() or lstr[0]=='-':
                lis = lstr.split('\n')[0].split(' ')
                z = float(lis[2])
                u = int(lis[3])
                v = int(lis[4])
                uv_key = f"{u},{v}"  # Convert the tuple to a string
                uv_to_z[uv_key] = z

    return uv_to_z


def get_z_from_uv(u, v, json_file_path):
    # Read the JSON file
    with open(json_file_path, 'r') as json_file:
        uv_to_z = json.load(json_file)
    
    # Create the key based on u and v
    uv_key = f"{u},{v}"
    
    # Retrieve the z value using the key
    z_value = uv_to_z.get(uv_key, None)
    
    if z_value is None:
        print(f"Coordinates (u: {u}, v: {v}) not found in the file.")
    
    return z_value
    

if __name__ == '__main__':
    save_path = parse_args()

    ascii_file = os.path.join(save_path, 'bev', 'HBEV.pcd')
    save_file = os.path.join(save_path, 'bev', 'HBEV.json')
    uv_to_z = trans_pcd2dict(ascii_file)

    # Save the dictionary as a JSON file
    with open(save_file, 'w') as json_file:
        json.dump(uv_to_z, json_file, indent=4)

    # Success transform data
    print("Done! ", save_file)