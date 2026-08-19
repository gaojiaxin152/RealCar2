# ------------------------------------------------------------------------
# Deformable DETR
# Copyright (c) 2020 SenseTime. All Rights Reserved.
# Licensed under the Apache License, Version 2.0 [see LICENSE for details]
# ------------------------------------------------------------------------
# Modified from DETR (https://github.com/facebookresearch/detr)
# Copyright (c) Facebook, Inc. and its affiliates. All Rights Reserved
# ------------------------------------------------------------------------


import argparse
import datetime
import json
import random
import time
from pathlib import Path
import yaml
import csv
import os

import numpy as np
import torch
from torch.utils.data import DataLoader
import datasets
import util.misc as utils
import datasets.samplers as samplers
from datasets import build_dataset
from engine import train_one_epoch
from models.deformable_detr import build_model
from torchvision import transforms
from tqdm import tqdm
from PIL import Image
from util.misc import NestedTensor
import io
import cv2
import quaternion
import pcl
import math
from shapely.geometry import LineString, Point
from tensorboardX import SummaryWriter
from google.protobuf import text_format
import sys
sys.path.append('./protoc')
from perceptron_pb2 import Perceptron, PerceptronSet, AllPerceptronSets

def read_proto_from_file(path, protodata, istxt=False):
    """
    deserialize from proto file
    input: 
        path = filepath
        istxt = is txt format or bin file
        protodata = DataType
    """
    if not isinstance(path, str):
        return path
    if path.endswith('.bin'):
        istxt = False
    else:
        istxt = True
    with open(path, 'rb') as f:
        if istxt:
            text_format.Parse(f.read(), protodata)
        else:
            protodata.ParseFromString(f.read())
    return protodata

def read_old_allsets(originAllsetsPath):
    """Read the protobuf .bin file from disk.
    Parameters
    ----------
    originAllsetsPath : str
        File name to be read from disk, should end with .bin.
    Returns
    -------
    oldAllsets
        Data to be processed.
    """
    oldAllsets = AllPerceptronSets()
    oldAllsets = read_proto_from_file(originAllsetsPath, oldAllsets)
    return oldAllsets

def create_four_sided_mask(image_shape, pts):
    mask = np.zeros(image_shape[:2], dtype=np.uint8)
    pts = np.array(pts, dtype=np.int32)
    cv2.fillConvexPoly(mask, pts, 255)
    return mask

def get_args_parser():
    parser = argparse.ArgumentParser('Detector', add_help=False)
    parser.add_argument('--lr', default=2e-4, type=float)
    parser.add_argument('--lr_backbone_names', default=["backbone.0"], type=str, nargs='+')
    parser.add_argument('--lr_backbone', default=2e-4, type=float)
    parser.add_argument('--lr_linear_proj_names', default=['reference_points', 'sampling_offsets'], type=str, nargs='+')
    parser.add_argument('--lr_linear_proj_mult', default=0.1, type=float)
    parser.add_argument('--batch_size', default=1, type=int)  # 2
    parser.add_argument('--weight_decay', default=1e-4, type=float)
    parser.add_argument('--epochs', default=50, type=int)
    parser.add_argument('--lr_drop', default=40, type=int)
    parser.add_argument('--lr_drop_epochs', default=None, type=int, nargs='+')
    parser.add_argument('--clip_max_norm', default=0.1, type=float,
                        help='gradient clipping max norm')

    parser.add_argument('--sgd', action='store_true')

    # Variants of Deformable DETR
    parser.add_argument('--with_box_refine', default=True, action='store_true')
    parser.add_argument('--two_stage', default=False, action='store_true')

    # Model parameters
    parser.add_argument('--frozen_weights', type=str, default=None,
                        help="Path to the pretrained model. If set, only the mask head will be trained")

    # * Backbone
    parser.add_argument('--backbone', default='resnet18', type=str,
                        help="Name of the convolutional backbone to use")
    parser.add_argument('--dilation', action='store_true',
                        help="If true, we replace stride with dilation in the last convolutional block (DC5)")
    parser.add_argument('--position_embedding', default='sine', type=str, choices=('sine', 'learned'),
                        help="Type of positional embedding to use on top of the image features")
    parser.add_argument('--num_feature_levels', default=1, type=int, help='number of feature levels')

    # * Transformer
    parser.add_argument('--enc_layers', default=3, type=int,   # 6
                        help="Number of encoding layers in the transformer")
    parser.add_argument('--dec_layers', default=3, type=int,   # 6
                        help="Number of decoding layers in the transformer")
    parser.add_argument('--dim_feedforward', default=1024, type=int,
                        help="Intermediate size of the feedforward layers in the transformer blocks")
    parser.add_argument('--hidden_dim', default=256, type=int,
                        help="Size of the embeddings (dimension of the transformer)")
    parser.add_argument('--dropout', default=0.1, type=float,
                        help="Dropout applied in the transformer")
    parser.add_argument('--nheads', default=8, type=int,        # 8
                        help="Number of attention heads inside the transformer's attentions")
    parser.add_argument('--num_queries', default=360, type=int,
                        help="Number of query slots")
    parser.add_argument('--dec_n_points', default=4, type=int)
    parser.add_argument('--enc_n_points', default=4, type=int)

    # Loss
    parser.add_argument('--no_aux_loss', dest='aux_loss', action='store_false',
                        help="Disables auxiliary decoding losses (loss at each layer)")

    # * Loss coefficients
    parser.add_argument('--dists_loss_coef', default=5, type=float)
    parser.add_argument('--angles_loss_coef', default=10, type=float)

    # dataset parameters
    parser.add_argument('--dataset_file', default='svfs')
    # 数据集root
    parser.add_argument('--svfs_train_path', type=str, default='')
    parser.add_argument('--svfs_val_path', type=str, default='')
    
    parser.add_argument('--test_sample_path', type=str, default='')
    parser.add_argument('--model_path', type=str, default='../../config/model/0601_fpn.pth')

    parser.add_argument('--remove_difficult', action='store_true')

    parser.add_argument('--output_dir', default='',
                        help='path where to save, empty for no saving')
    
    parser.add_argument('--device', default='cuda',
                        help='device to use for training / testing')
    parser.add_argument('--seed', default=42, type=int)
    parser.add_argument('--resume', default='', help='resume from checkpoint')
    parser.add_argument('--start_epoch', default=0, type=int, metavar='N',
                        help='start epoch')
    parser.add_argument('--eval', action='store_true')
    parser.add_argument('--num_workers', default=0, type=int)
    parser.add_argument('--cache_mode', default=False, action='store_true', help='whether to cache images on memory')
    parser.add_argument('--enable_debug', type=bool, default=True)
    parser.add_argument('--pretrained_model_path', type=str, default="../../config/model/resnet18-f37072fd.pth")

    return parser   

def TransformCoordinates(temp_map_x,temp_map_y,offset_x,offset_y,resolution):
    pixel_x = int((-temp_map_x + offset_x) / resolution)
    pixel_y = int((-temp_map_y + offset_y) / resolution)
    return pixel_x,pixel_y 

def segments_intersection(seg1, seg2):
    x1, y1 = seg1[0]
    x2, y2 = seg1[1]
    x3, y3 = seg2[0]
    x4, y4 = seg2[1]

    # 计算分母
    denominator = (y4 - y3) * (x2 - x1) - (x4 - x3) * (y2 - y1)

    # 处理分母为零的情况
    if denominator == 0:
        return None

    # 计算t1和t2
    t1 = ((x4 - x3) * (y1 - y3) - (y4 - y3) * (x1 - x3)) / denominator
    t2 = ((x2 - x1) * (y1 - y3) - (y2 - y1) * (x1 - x3)) / denominator

    # 检查t1和t2是否在[0, 1]之间
    if 0 <= t1 <= 1 and 0 <= t2 <= 1:
        # 计算交点坐标
        intersection_x = x1 + t1 * (x2 - x1)
        intersection_y = y1 + t1 * (y2 - y1)
        return intersection_x, intersection_y
    else:
        # 线段不相交
        return None

def find_nearest_nonzero_pixel(img, center, angle_deg):
    h, w = img.shape[:2]
    cx, cy = center

    # Convert angle from degrees to radians
    angle_rad = math.radians(angle_deg)

    # Calculate direction vector
    dx = math.cos(angle_rad)
    dy = math.sin(angle_rad)

    step = max(h, w)  # Maximum dimension of the image
    result_x = 0
    result_y = 0
    find_flag = True
    # Check along the direction vector
    for i in range(1, step):
        x = int(cx + i * dx)
        y = int(cy + i * dy)
        if x < 0 or x >= w or y < 0 or y >= h:
            continue
        if img[y, x] != 0:
            result_x = x
            result_y = y
            return (result_x, result_y)
        else:
            find_flag = False
    
    if not find_flag:
        # If no nonzero pixel found along the direction, find intersection with image border
        segment0 = (center, (cx + 1000* dx, cy + 1000 * dy))
        segments = []
        segments.append(((0,0), (999, 0)))
        segments.append(((999, 0), (999, 999)))
        segments.append(((999, 999), (0, 999)))
        segments.append(((0, 999), (0, 0)))
        
        for item in segments:
            intersection_point = segments_intersection(segment0,item)
            if intersection_point != None:
                return int(intersection_point[0]), int(intersection_point[1])
    
def connect_points(img, center):
    h, w = img.shape[:2]
    cx, cy = center
    prev_points = []
    color_img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    prev_point = None
    for angle_deg in range(0, 360, 1):
        # angle_deg = angle_deg / 2
        x, y = find_nearest_nonzero_pixel(img, center, angle_deg)
        if prev_point is not None:
            cv2.line(color_img, prev_point, (x, y), (0, 255, 0), 2)
        prev_point = (x, y)
        prev_points.append(prev_point)
    return color_img,prev_points

# 计算每个点相对于图像中心点的角度
def calculate_angle(point,center):
    dx = point[0] - center[0]
    dy = point[1] - center[1]
    angle = math.atan2(dy, dx)  # 计算角度，返回值在[-π, π]之间
    return angle

def adjust_angle(angle):
    if angle < 0:
        angle += 2 * math.pi
    return angle
        
def main(args):
    
    with open("../../config/freespace_ai.yaml", 'r') as file:
        config = yaml.load(file, Loader=yaml.FullLoader)
        
    original_image = cv2.imread(args.test_sample_path+'/bev/BEV.jpeg')
    # 获取原始图片的尺寸
    height, width, _ = original_image.shape
    # 创建一个和原始图片同尺寸的空白图片
    blank_image = np.zeros((height, width, 1), np.uint8)
    blank_image[:] = (0)  # 将空白图片填充为黑色
    is_save_to_csv = config['is_save_to_csv']
    ruby_to_vehicle_x = config['ruby_to_vehicle_x']
    ruby_to_vehicle_y = config['ruby_to_vehicle_y']
    
    if is_save_to_csv:
        csv_head = ['frameNum','timeStamp']
        csv_head_temp = ['frameNum','timeStamp','timeStamp_ns']
        for i in range(360):
            csv_head += ['sector_'+str(i)+'_x','sector_'+str(i)+'_y']
            csv_head_temp += ['sector_'+str(i)+'_x','sector_'+str(i)+'_y','is_vaild_' + str(i)]

        if os.path.exists(args.test_sample_path + "/freespace.csv"):
            # 如果文件存在，删除文件
            os.remove(args.test_sample_path + "/freespace.csv")
        with open(args.test_sample_path + "/freespace.csv", "w") as f:
            writer1_copy = csv.writer(f)
            writer1_copy.writerow(csv_head)

        if os.path.exists(args.test_sample_path + "/freespace_1.csv"):
            # 如果文件存在，删除文件
            os.remove(args.test_sample_path + "/freespace_1.csv")
        with open(args.test_sample_path + "/freespace_1.csv", "w") as f:
            writer2_copy = csv.writer(f)
            writer2_copy.writerow(csv_head_temp)
    
    device = torch.device(args.device)
    model, criterion, postprocessors = build_model(args)
    model.to(device)

    # 加载训练好的模型
    checkpoint = torch.load(args.model_path, map_location='cpu')
    model.load_state_dict(checkpoint['model'])
    # 将模型设置为评估模式
    model.eval()
    
    # 加载sample测试
    transform = transforms.Compose([transforms.ToTensor()])
    
    # 打开文件
    lines = []
    with open(args.test_sample_path + '/freespace_input/timestamp1.txt', 'r') as file:
        # 逐行读取文件内容并存储到列表中
        for line in file:
            lines.append(line.strip())  # 使用 strip() 方法去除每行末尾的换行符
    
    # 打开文件
    lines2 = []
    with open(args.test_sample_path + '/freespace_input/timestamp2.txt', 'r') as file2:
        # 逐行读取文件内容并存储到列表中
        for line2 in file2:
            lines2.append(line2.strip())  # 使用 strip() 方法去除每行末尾的换行符
            
    lines3 = []
    with open(args.test_sample_path + '/freespace_input/info.txt', 'r') as file3:
        # 逐行读取文件内容并存储到列表中
        for index, line3 in enumerate(file3):
            if index == 0:
                continue
            lines3.append(line3.strip().split())  # 使用 strip() 方法去除每行末尾的换行符
            
    with open(args.test_sample_path + '/bev/BEV_label.json', 'r') as json_file:
        json_data = json.load(json_file)
    resolution = json_data['global2bev']['resolution']
    # offset_x = json_data['global2bev']['offset_x']
    # offset_y = json_data['global2bev']['offset_y']
    
    with torch.no_grad():
        image_dir = Path(args.test_sample_path + "/freespace_input/pcd")
        j = 0
        image_size = len(list(image_dir.glob('*.png')))
        # total_points = np.empty((0, 3))
        # allsets = read_old_allsets(args.test_sample_path + "/tmp/local_ori_lidar.bin")
        # temp_mask = np.zeros_like(blank_image, dtype=np.uint8)
        # freespace_ai_result = []
        for img_name in tqdm(range(image_size)):
            pcd_image = transform(Image.open(args.test_sample_path + "/freespace_input/pcd/" + str(img_name) + ".png").convert('L'))
            scan_pcd_image = transform(Image.open(args.test_sample_path + "/freespace_input/dense_pcd/" + str(img_name) + ".png").convert('L'))
            map_pcd_image = transform(Image.open(args.test_sample_path + "/freespace_input/origin/" + str(img_name) + ".png").convert('L'))

            combined_image = torch.cat((pcd_image, scan_pcd_image, map_pcd_image), dim=0)
            combined_image = combined_image.unsqueeze(0)
            b, c, h, w = combined_image.shape

            mask = torch.zeros((b, h, w), dtype=torch.bool, device=device)

            sample =  NestedTensor(combined_image, mask)
            
            sample = sample.to(device)
            
            outputs = model(sample)
            
            pred_dists = postprocessors['dist'](outputs)
            
            list_dists = pred_dists[0]['dist'].squeeze().cpu().numpy()
            
            # freespace_ai_result.append(list_dists)
            
            # 拿到pose 
            # q = quaternion.quaternion(float(lines3[j][8]),float(lines3[j][5]),float(lines3[j][6]),float(lines3[j][7]))
            # rotation_matrix = quaternion.as_rotation_matrix(q)
            # translation = np.array([lines3[j][2],lines3[j][3],lines3[j][4]])
            # transform_matrix = np.eye(4)  # 创建一个单位矩阵
            # transform_matrix[:3, :3] = rotation_matrix  # 将旋转矩阵填充到变换矩阵的旋转部分
            # transform_matrix[:3, 3] = translation  # 填充平移向量到变换矩阵的平移部分
            # points = np.empty((0, 3))
            
            visual_image = cv2.imread(str(args.test_sample_path + "/freespace_input/pcd/" + str(img_name) + ".png"))
            last_x, last_y = None, None
            temp_info = [j,lines[j]]
            temp_info_copy = [j,lines[j],lines2[j]]
            start_index = 270
            end_index = 269

            for i in list(range(start_index, len(list_dists))) + list(range(0, end_index + 1)):
                element = list_dists[i]

                temp_y = (element * np.cos(np.deg2rad(i)))*resolution
                temp_x = (element * np.sin(np.deg2rad(i)))*resolution 
                if temp_y*temp_y+temp_x*temp_x < resolution*500*resolution*500 - 0.2:
                    is_valid = 1
                    # new_point = np.array([[temp_x, temp_y, 0.0]])  # 新点的坐标
                    # points = np.vstack([points, new_point])  # 向点云中添加新点
                else:
                    # 用当前的角度和9m半径算出当前的无效边界点
                    temp_y = resolution*500*np.cos(np.deg2rad(i))
                    temp_x = resolution*500*np.sin(np.deg2rad(i))
                    is_valid = 0
                temp_info += [temp_x - ruby_to_vehicle_x,temp_y - ruby_to_vehicle_y]
                temp_info_copy += [temp_x - ruby_to_vehicle_x,temp_y - ruby_to_vehicle_y,is_valid]
                x = int(500 + element * np.cos(np.deg2rad(i)))
                y = int(500 + element * np.sin(np.deg2rad(i)))
                if last_x is not None and last_y is not None:
                    cv2.line(visual_image, (last_x, last_y), (x, y), (0, 0, 255), 2)

                cv2.circle(visual_image, (x, y), 2, (255, 255, 255), 1)
                last_x, last_y = x, y
            
            if is_save_to_csv:
                with open(args.test_sample_path + "/freespace.csv", "a") as f:
                    writer3 = csv.writer(f)
                    writer3.writerow(temp_info)
                with open(args.test_sample_path + "/freespace_1.csv", "a") as f:
                    writer4 = csv.writer(f)
                    writer4.writerow(temp_info_copy)
                
            temp_path = Path(args.test_sample_path + "/freespace_input/output_deform/")
            temp_path.mkdir(parents=True, exist_ok=True)
            cv2.imwrite(args.test_sample_path + "/freespace_input/output_deform/" + str(j) + ".png", visual_image) 
               
            j = j + 1

        #     homogeneous_points = np.hstack((points, np.ones((points.shape[0], 1))))
        #     transformed_points = np.dot(transform_matrix, homogeneous_points.T).T[:, :3]  # 通过矩阵乘法进行位姿变换
        #     total_points = np.vstack([total_points, transformed_points])
            
        #     pset = allsets.percept_set[j]
            
        #     for obj in pset.perceptron:
        #         if math.sqrt(obj.center.x*obj.center.x+obj.center.y*obj.center.y) > 15.0:
        #             continue
        #         tmp_obj_center = np.array([obj.center.x+ruby_to_vehicle_x, obj.center.y+ruby_to_vehicle_y, 0.0])
        #         if obj.type == 0 or obj.type == 1 or obj.type == 2:
        #             obj_length = obj.length*1.5
        #             obj_width = obj.width*1.5
        #         else:
        #             obj_length = obj.length*1.2
        #             obj_width = obj.width*1.2
        #         vertices = np.array([[obj_length/2.0, obj_width/2.0, 0.0],[-obj_length/2.0, obj_width/2.0, 0.0],[-obj_length/2.0, -obj_width/2.0, 0.0],[obj_length/2.0, -obj_width/2.0, 0.0]])
        #         angle_rad_cos = math.atan2(obj.direction.y, obj.direction.x)
        #         rotation_matrix = np.array([[math.cos(angle_rad_cos), -math.sin(angle_rad_cos), 0],[math.sin(angle_rad_cos), math.cos(angle_rad_cos), 0],[0, 0, 1]])
        #         # 计算新的顶点位置
        #         new_point1 = tmp_obj_center + rotation_matrix.dot(vertices[0])
        #         new_point2 = tmp_obj_center + rotation_matrix.dot(vertices[1])
        #         new_point3 = tmp_obj_center + rotation_matrix.dot(vertices[2])
        #         new_point4 = tmp_obj_center + rotation_matrix.dot(vertices[3])
                
        #         new_point1_homogeneous = np.array([new_point1[0], new_point1[1], new_point1[2], 1.], dtype=np.float32)
        #         new_point2_homogeneous = np.array([new_point2[0], new_point2[1], new_point2[2], 1.], dtype=np.float32)
        #         new_point3_homogeneous = np.array([new_point3[0], new_point3[1], new_point3[2], 1.], dtype=np.float32)
        #         new_point4_homogeneous = np.array([new_point4[0], new_point4[1], new_point4[2], 1.], dtype=np.float32)
                
        #         # 进行变换
        #         update_new_point1 = transform_matrix @ new_point1_homogeneous
        #         update_new_point2 = transform_matrix @ new_point2_homogeneous
        #         update_new_point3 = transform_matrix @ new_point3_homogeneous
        #         update_new_point4 = transform_matrix @ new_point4_homogeneous
                
        #         bev_new_point1 = update_new_point1[:3]
        #         bev_new_point2 = update_new_point2[:3]
        #         bev_new_point3 = update_new_point3[:3]
        #         bev_new_point4 = update_new_point4[:3]
                
        #         pixel_x_1,pixel_y_1 = TransformCoordinates(bev_new_point1[0],bev_new_point1[1],offset_x,offset_y,resolution)
        #         pixel_x_2,pixel_y_2 = TransformCoordinates(bev_new_point2[0],bev_new_point2[1],offset_x,offset_y,resolution)
        #         pixel_x_3,pixel_y_3 = TransformCoordinates(bev_new_point3[0],bev_new_point3[1],offset_x,offset_y,resolution)
        #         pixel_x_4,pixel_y_4 = TransformCoordinates(bev_new_point4[0],bev_new_point4[1],offset_x,offset_y,resolution)
                
        #         pts = np.array([[pixel_y_1,pixel_x_1], [pixel_y_2,pixel_x_2], [pixel_y_3,pixel_x_3], [pixel_y_4,pixel_x_4]], np.int32)
                
        #         cv2.fillPoly(temp_mask, [pts], 255)
            
        #     j = j + 1
            
        # cloud = pcl.PointCloud()
        # total_points_copy = np.array(total_points, dtype=np.float32)
        # cloud.from_array(total_points_copy)
            
        # # 创建一个统计滤波器对象
        # filter = cloud.make_statistical_outlier_filter()

        # # 设置参数
        # filter.set_mean_k(3)  # 设置用于计算临近点的数目
        # filter.set_std_dev_mul_thresh(1.0)  # 设置标准差乘子阈值
        # cloud_filtered = filter.filter()
        
        # for temp_point in cloud_filtered:
        #     temp_map_x = temp_point[0]
        #     temp_map_y = temp_point[1]
        #     pixel_x,pixel_y = TransformCoordinates(temp_map_x,temp_map_y,offset_x,offset_y,resolution)
        #     blank_image[pixel_x,pixel_y] = 255
        
        # blank_image[temp_mask > 0] = 0
        
        # new_image_size = round(18/resolution)
        # offset = np.array((new_image_size/2,new_image_size/2))
        # offsetTopLeft = np.array((-offset[0], -offset[1]))
        # offsetTopRight = np.array((offset[0], -offset[1]))
        # offsetBottomRight = np.array((offset[0], offset[1]))
        # offsetBottomLeft  = np.array((-offset[0], offset[1]))
        # stacked_offsets = np.vstack((offsetTopLeft, offsetTopRight, offsetBottomRight, offsetBottomLeft))
        
        # zeros = np.zeros((4, 2))
        # j = 0
        # for item in lines3:
        #     vehicle_base_x,vehicle_base_y = TransformCoordinates(float(item[2]),float(item[3]),offset_x,offset_y,resolution)
        #     temp_q = quaternion.quaternion(float(item[8]),float(item[5]),float(item[6]),float(item[7]))
        #     temp_rotation_matrix = quaternion.as_rotation_matrix(temp_q)
        #     temp_translation = np.array([0.0,0.0,0.0])
        #     temp_transform_matrix = np.eye(4)  # 创建一个单位矩阵
        #     temp_transform_matrix[:3, :3] = np.linalg.inv(temp_rotation_matrix)  # 将旋转矩阵填充到变换矩阵的旋转部分
        #     temp_transform_matrix[:3, 3] = temp_translation  # 填充平移向量到变换矩阵的平移部分
        #     new_stacked_offsets = np.concatenate((stacked_offsets, zeros), axis=1)
        #     transformed_stacked_offsets = np.dot(temp_transform_matrix, new_stacked_offsets.T).T[:, :2]
        #     ipm_center = np.array((vehicle_base_y,vehicle_base_x))
        #     absoluteTopLeft = ipm_center + transformed_stacked_offsets[0]
        #     absoluteTopRight = ipm_center + transformed_stacked_offsets[1]
        #     absoluteBottomRight = ipm_center + transformed_stacked_offsets[2]
        #     absoluteBottomLeft = ipm_center + transformed_stacked_offsets[3]
        #     image_shape = blank_image.shape[:2]  # 获取图像的高度和宽度
        #     updated_pts = [(int(absoluteTopLeft[0]),int(absoluteTopLeft[1])), (int(absoluteTopRight[0]),int(absoluteTopRight[1])), (int(absoluteBottomRight[0]),int(absoluteBottomRight[1])), (int(absoluteBottomLeft[0]),int(absoluteBottomLeft[1]))]
        #     updated_mask = create_four_sided_mask(image_shape, updated_pts)
        #     vihicle_direction_2d = 0.5 * (absoluteTopLeft + absoluteTopRight) - ipm_center
        #     vihicle_direction_2d /= np.linalg.norm(vihicle_direction_2d)
            
        #     cols_direction_2d = np.array([0, 1])
            
        #     dot_product = np.dot(cols_direction_2d, vihicle_direction_2d)
            
        #     magnitude_product = np.linalg.norm(cols_direction_2d) * np.linalg.norm(vihicle_direction_2d)
            
        #     angle_rad = np.arccos(dot_product / magnitude_product)
            
        #     angle_deg = np.degrees(angle_rad)
            
        #     cross_product = cols_direction_2d[0] * vihicle_direction_2d[1] - cols_direction_2d[1] * vihicle_direction_2d[0]
            
        #     if cross_product < 0:
        #         angle_deg = -angle_deg
                
        #     result = cv2.bitwise_and(blank_image, blank_image, mask = updated_mask)
        #     rotation_matrix = cv2.getRotationMatrix2D((int(ipm_center[0]),int(ipm_center[1])), angle_deg, 1.0)
        #     interpolation = cv2.INTER_NEAREST
        #     rotated_img = cv2.warpAffine(result, rotation_matrix, (width,height), flags=interpolation)
        #     cropped_img = rotated_img[int(vehicle_base_x-new_image_size/2):int(vehicle_base_x + new_image_size/2), int(vehicle_base_y-new_image_size/2):int(vehicle_base_y + new_image_size/2)]
        #     # 更新结果
        #     binary_image_rows, binary_image_cols = cropped_img.shape
        #     for r in range(binary_image_rows):
        #         for c in range(binary_image_cols):
        #             pixel_value = cropped_img[r, c]
        #             if pixel_value != 0:
        #                 # 判断该点属于哪个栅格顺便更新感知结果
        #                 updated_r = r - 300
        #                 updated_c = c - 300
        #                 normalized_angle = math.degrees(math.atan2(updated_r, updated_c)) % 360
        #                 normalized_index = math.floor(normalized_angle)  # y 将会是 3
        #                 if math.sqrt(updated_r*updated_r+updated_c*updated_c) < freespace_ai_result[j][normalized_index]:
        #                     freespace_ai_result[j][normalized_index] = math.sqrt(updated_r*updated_r+updated_c*updated_c)
        #     # 重新画图
        #     updated_visual_image = cv2.imread(str(args.test_sample_path + "/freespace_input/pcd/" + str(j) + ".png"))
        #     last_x, last_y = None, None
        #     temp_info = [j,lines[j]]
        #     temp_info_copy = [j,lines[j],lines2[j]]
        #     start_index = 270
        #     end_index = 269
        #     temp_list_dists = freespace_ai_result[j]
        #     for i in list(range(start_index, len(temp_list_dists))) + list(range(0, end_index + 1)):
        #         element = temp_list_dists[i]
        #         is_valid = 1
        #         temp_y = (element * np.cos(np.deg2rad(i)))*resolution
        #         temp_x = (element * np.sin(np.deg2rad(i)))*resolution 
        #         if temp_y*temp_y+temp_x*temp_x < resolution*300*resolution*300 - 0.2:
        #             is_valid = 1
        #             new_point = np.array([[temp_x, temp_y, 0.0]])  # 新点的坐标
        #             points = np.vstack([points, new_point])  # 向点云中添加新点
        #         else:
        #             # 用当前的角度和9m半径算出当前的无效边界点
        #             temp_y = resolution*300*np.cos(np.deg2rad(i))
        #             temp_x = resolution*300*np.sin(np.deg2rad(i))
        #             is_valid = 0
        #         temp_info += [temp_x - ruby_to_vehicle_x,temp_y - ruby_to_vehicle_y]
        #         temp_info_copy += [temp_x - ruby_to_vehicle_x,temp_y - ruby_to_vehicle_y,is_valid]
        #         x = int(300 + element * np.cos(np.deg2rad(i)))
        #         y = int(300 + element * np.sin(np.deg2rad(i)))
        #         if last_x is not None and last_y is not None:
        #             cv2.line(updated_visual_image, (last_x, last_y), (x, y), (0, 0, 255), 2)

        #         cv2.circle(updated_visual_image, (x, y), 2, (255, 255, 255), 1)
        #         last_x, last_y = x, y
                
        #     if is_save_to_csv:
        #         with open(args.test_sample_path + "/freespace.csv", "a") as f:
        #             writer3 = csv.writer(f)
        #             writer3.writerow(temp_info)
        #         with open(args.test_sample_path + "/freespace_1.csv", "a") as f:
        #             writer4 = csv.writer(f)
        #             writer4.writerow(temp_info_copy)
                
        #     temp_path = Path(args.test_sample_path + "/freespace_input/output_deform/")
        #     temp_path.mkdir(parents=True, exist_ok=True)
        #     cv2.imwrite(args.test_sample_path + "/freespace_input/output_deform/" + str(j) + ".png", updated_visual_image)
            
        #     j = j + 1


if __name__ == '__main__':
    parser = argparse.ArgumentParser('Test script', parents=[get_args_parser()])
    args = parser.parse_args()
    if args.output_dir:
        Path(args.output_dir).mkdir(parents=True, exist_ok=True)
    main(args)