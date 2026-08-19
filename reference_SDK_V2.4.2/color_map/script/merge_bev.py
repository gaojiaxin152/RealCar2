import json
import cv2
import numpy as np
from collections import defaultdict
import os
import argparse
import yaml
from tqdm import tqdm
import open3d as o3d


def read_pcd_with_intensity(filename):
    # 读取PCD文件头部信息
    with open(filename, 'r') as f:
        header = []
        for i in range(11):  # 通常PCD头部有11行
            header.append(f.readline().strip())
        
        # 获取点云数量
        n_points = int(header[9].split()[-1])
        
        # 读取数据部分
        data = np.loadtxt(f, dtype=np.float32)
        
    # 假设数据格式为 x y z intensity
    points = data[:, :3]  # 前三列是xyz坐标
    intensities = data[:, 3]  # 第四列是强度值
    
    # 创建Open3D点云对象
    pcd = o3d.geometry.PointCloud()
    pcd.points = o3d.utility.Vector3dVector(points)
    
    # 将强度值转换为颜色
    colors = np.zeros((len(intensities), 3))
    colors[:, 0] = intensities / 255
    colors[:, 1] = intensities / 255
    colors[:, 2] = intensities / 255
    pcd.colors = o3d.utility.Vector3dVector(colors)
    
    return pcd, intensities

def load_label(label_path):
    with open(label_path, 'r') as file:
        label = json.load(file)
    return {
        'resolution': label['global2bev']['resolution'],
        'offset_x': round(label['global2bev']['offset_x'], 3),
        'offset_y': round(label['global2bev']['offset_y'], 3),
        'range_x': round(label['global2bev']['range_x'], 3),
        'range_y': round(label['global2bev']['range_y'], 3)   
    }


def inverse_transform_coordinates(u, v, resolution, offset_x, offset_y):
    x = np.round(-v * resolution + offset_x, 2)
    y = np.round(-u * resolution + offset_y, 2)
    return x, y


def transform_uv_coordinates(x, y, resolution, offset_x, offset_y):
    u = -(y - offset_y) / resolution
    v = -(x - offset_x) / resolution
    return u, v


def load_image(image_path):
    return cv2.imread(image_path, cv2.IMREAD_COLOR)


def save_image(image, path):
    cv2.imwrite(path, image)

def save_npy(image, path):
    """
    Save image array as a compressed numpy file (.npz)
    
    Args:
        image (numpy.ndarray): Input image as numpy array
        path (str): Path where to save the file. Should end with .npz
    """
    # Ensure the path ends with .npz (compressed numpy format)
    if not path.endswith('.npz'):
        path = path + '.npz'
    
    # Save the numpy array with compression
    np.savez_compressed(path, img=image)


def save_label(label, path):
    with open(path, 'w') as file:
        json.dump(label, file, indent=4)

def merge_images(image_paths, labels):
    # First pass: determine bounds of the final image
    min_x, max_x, min_y, max_y = float('inf'), float('-inf'), float('inf'), float('-inf')
    resolution = labels[0]['resolution']

    for image_path, label in zip(image_paths, labels):
        image = load_image(image_path)
        offset_x, offset_y = label['offset_x'], label['offset_y']
        height, width = image.shape[:2]

        # Calculate bounds using corner points only
        corners_u = np.array([0, width-1, 0, width-1])
        corners_v = np.array([0, 0, height-1, height-1])
        x_corners, y_corners = inverse_transform_coordinates(corners_u, corners_v, resolution, offset_x, offset_y)

        min_x = min(min_x, np.min(x_corners))
        max_x = max(max_x, np.max(x_corners))
        min_y = min(min_y, np.min(y_corners))
        max_y = max(max_y, np.max(y_corners))

    # Calculate new image dimensions
    new_height = int((max_x - min_x) / resolution) + 1
    new_width = int((max_y - min_y) / resolution) + 1
    new_offset_x = max_x
    new_offset_y = max_y

    print(new_height, new_width, new_offset_x, new_offset_y)

    # Create output image
    merged_image = np.zeros((new_height, new_width, 3), dtype=np.uint8)

    # Process each image in chunks
    chunk_size = 1000000  # Adjust based on available memory

    for image_path, label in tqdm(zip(image_paths, labels), total=len(image_paths), desc="Processing images"):
        image = load_image(image_path)
        offset_x, offset_y = label['offset_x'], label['offset_y']
        height, width = image.shape[:2]

        # Process image in chunks
        for start_v in range(0, height, chunk_size // width):
            end_v = min(start_v + chunk_size // width, height)
            chunk_height = end_v - start_v

            # Generate coordinates for this chunk
            v, u = np.meshgrid(
                np.arange(start_v, end_v),
                np.arange(width),
                indexing='ij'
            )

            # Get colors for this chunk
            chunk_colors = image[start_v:end_v, :].reshape(-1, 3)

            # Transform coordinates
            x, y = inverse_transform_coordinates(
                u.flatten(),
                v.flatten(),
                resolution,
                offset_x,
                offset_y
            )

            # Filter out black pixels
            valid_indices = np.any(chunk_colors >= [10, 10, 10], axis=1)
            x = x[valid_indices]
            y = y[valid_indices]
            chunk_colors = chunk_colors[valid_indices]

            # Transform to output image coordinates
            u_out, v_out = transform_uv_coordinates(
                x, y,
                resolution,
                new_offset_x,
                new_offset_y
            )

            # Round and convert to integers
            u_out = np.round(u_out).astype(np.int32)
            v_out = np.round(v_out).astype(np.int32)

            # Update output image
            merged_image[
                v_out,
                u_out
            ] = chunk_colors

            # Clear variables to free memory
            del v, u, x, y, chunk_colors, u_out, v_out

    new_label = {
        'global2bev': {
            'resolution': resolution,
            'offset_x': new_offset_x,
            'offset_y': new_offset_y,
            'height': new_height,
            'width': new_width
        }
    }

    return merged_image, new_label



def merge_pose_files(input_files, bev_tmp_path):
    merged_data = {"pose": {}}
    
    # Read and merge all input files
    for file_path in input_files:
        try:
            with open(os.path.join(bev_tmp_path, file_path), 'r') as f:
                data = json.load(f)
                
                # Check if file has the expected structure
                if "pose" in data and isinstance(data["pose"], dict):
                    merged_data["pose"].update(data["pose"])
                else:
                    print(f"Warning: File {file_path} doesn't have the expected 'pose' structure")
                    
        except FileNotFoundError:
            print(f"Error: File {file_path} not found")
            raise
        except json.JSONDecodeError:
            print(f"Error: File {file_path} contains invalid JSON")
            raise
    
    return merged_data


def merge_pcd(pcd_paths, bev_tmp_path, save_path, intensity = False):
    """
    Merge multiple point clouds and filter out dark points (R,G,B < 10)
    
    Args:
        pcd_paths (List[str]): List of paths to PCD files
        
    Returns:
        o3d.geometry.PointCloud: Merged and filtered point cloud
    """
    if not pcd_paths:
        raise ValueError("No PCD paths provided")
    
    # Lists to store all points and colors
    all_points = []
    all_colors = []
    
    # Load and collect points from all PCDs
    for pcd_path in pcd_paths:
        try:
            pcd = None
            if intensity:
                pcd, _ = read_pcd_with_intensity(os.path.join(bev_tmp_path, pcd_path))
                points = np.asarray(pcd.points)
                colors = np.asarray(pcd.colors)                
            else:
                pcd = o3d.io.read_point_cloud(os.path.join(bev_tmp_path, pcd_path))
                points = np.asarray(pcd.points)
                colors = np.asarray(pcd.colors)
                
            all_points.append(points)
            all_colors.append(colors)
        except Exception as e:
            print(f"Error loading {pcd_path}: {str(e)}")
            continue
    
    if not all_points:
        raise ValueError("No valid point clouds were loaded")
    
    # Concatenate all points and colors
    merged_points = np.vstack(all_points)
    merged_colors = np.vstack(all_colors)
    
    # Create mask for filtering dark points
    # Note: open3d colors are normalized to [0, 1], so we divide threshold by 255
    threshold = 10/255.0
    mask = np.logical_or.reduce([
        merged_colors[:, 0] >= threshold,  # R
        merged_colors[:, 1] >= threshold,  # G
        merged_colors[:, 2] >= threshold   # B
    ])
    
    # Apply filter
    filtered_points = merged_points[mask]
    filtered_colors = merged_colors[mask]
    
    # Create new point cloud with filtered data
    merged_pcd = o3d.geometry.PointCloud()
    merged_pcd.points = o3d.utility.Vector3dVector(filtered_points)
    merged_pcd.colors = o3d.utility.Vector3dVector(filtered_colors)
    
    o3d.io.write_point_cloud(save_path, merged_pcd, write_ascii=True)
    

def main():

    # 创建命令行参数解析器
    parser = argparse.ArgumentParser(description='Process a YAML file.')
    parser.add_argument('--task_file', type=str, required=True, help='Path to the YAML file.')
    parser.add_argument('--bev_mask', type=str, required=True, help='bev mask')
    
    # 解析命令行参数
    args = parser.parse_args()
    # 读取YAML文件
    with open(args.task_file, 'r') as file:
        content = yaml.load(file, Loader=yaml.FullLoader)
        
    save_path = content['save_path']    
    bev_path = os.path.join(save_path, args.bev_mask)
    bev_tmp_path = os.path.join(bev_path, 'tmp')
    print("process: ", bev_path)

    # Find all images and labels in the current directory
    image_files = [f for f in os.listdir(bev_tmp_path) if f.startswith('BEV_') and f.endswith('.jpeg')]
    label_files = [f for f in os.listdir(bev_tmp_path) if f.startswith('BEV_') and f.endswith('label.json')]
    ibev_files = [f for f in os.listdir(bev_tmp_path) if f.startswith('origin_IBEV_') and f.endswith('.jpeg')]
    pose_files = [f for f in os.listdir(bev_tmp_path) if f.startswith('BEV_') and f.endswith('pose.json')]
    pcd_files = [f for f in os.listdir(bev_tmp_path) if f.startswith('RGBBEV_') and f.endswith('.pcd')]
    ipcd_files = [f for f in os.listdir(bev_tmp_path) if f.startswith('IBEV_') and f.endswith('.pcd')]
    
    if len(image_files) <= 1:
        return

    # Match images with their corresponding labels
    images = []
    ibevs = []
    labels = []
    for label_file in label_files:
        base_name = label_file.replace('_label.json', '').replace('BEV_', '')
        if (base_name == "BEV"):
            continue
        image_file = next((img for img in image_files if img.count(base_name)), None)
        ibev_file = next((img for img in ibev_files  if img.count(base_name)), None)
        if image_file:
            images.append((os.path.join(bev_tmp_path, image_file)))
            labels.append(load_label(os.path.join(bev_tmp_path, label_file)))
            ibevs.append((os.path.join(bev_tmp_path, ibev_file)))

    # Merge images
    merged_image, new_label = merge_images(images, labels)
    # Save merged image and label
    # save_npy(merged_image, os.path.join(bev_path, 'BEV.npz') )
    save_label(new_label, os.path.join(bev_path, 'BEV_label.json') )

    # merge_ibev, _ = merge_images(ibevs, labels)
    # save_npy(merge_ibev, os.path.join(bev_path, 'origin_IBEV.npz') )

    new_pose = merge_pose_files(pose_files, bev_tmp_path)
    # save_npy(merge_ibev, os.path.join(bev_path, 'origin_IBEV.npz') )
    save_label(new_pose, os.path.join(bev_path, 'BEV_pose.json') )
    
    merge_pcd(pcd_files, bev_tmp_path,os.path.join(bev_path, 'RGBBEV.pcd'))
    merge_pcd(ipcd_files, bev_tmp_path,os.path.join(bev_path, 'IBEV.pcd'), True)
    
    print('Done!  ', bev_path)
            
if __name__ == '__main__':
    main()