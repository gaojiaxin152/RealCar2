# -*- coding=utf-8 -*-

import os,sys
import numpy as np
from math import cos, sin, sqrt

# rs_proto_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),'../rs_proto')
# sys.path.append(rs_proto_path)
from perceptron_pb2 import AllPerceptronSets
import torch 
import scipy
from scipy.spatial import Delaunay
import pcl


def read_lidar_bin(bin_path):
    data = AllPerceptronSets()
    with open(bin_path, 'rb') as f:
        data.ParseFromString(f.read())
    return data



def cal_corners(obj):
        dir_vec = np.array([obj.direction.x,obj.direction.y,0])
        dir_norm = np.linalg.norm(dir_vec)
        if dir_norm!=0:
            dir_vec = dir_vec/dir_norm
        ortho_dir = np.array([-dir_vec[1],dir_vec[0],0])
        z_dir = np.array([0,0,1])
        center = np.array([obj.center.x,obj.center.y,obj.center.z])
        obj_size = np.array([obj.length,obj.width,obj.height])
        corner1 = center - dir_vec * obj_size[0] * 0.5 - ortho_dir * obj_size[1] * 0.5 - z_dir * obj_size[2] * 0.5
        corner2 = center - dir_vec * obj_size[0] * 0.5 + ortho_dir * obj_size[1] * 0.5 - z_dir * obj_size[2] * 0.5
        corner3 = center + dir_vec * obj_size[0] * 0.5 + ortho_dir * obj_size[1] * 0.5 - z_dir * obj_size[2] * 0.5
        corner4 = center + dir_vec * obj_size[0] * 0.5 - ortho_dir * obj_size[1] * 0.5 - z_dir * obj_size[2] * 0.5
        return np.asarray([corner1,corner2,corner3,corner4])


def cal_distance(point1,point2):
    return sqrt((point1[0]-point2[0])**2+(point1[1]-point2[1])**2)


def transform_point_from_pose(points_array, pose, is_map_to_lidar=False):
    """ box 从lidar转换到 map
    输入：框的中心点 和 yaw， 转换 xyz yaw
    """
    # print("ndt_pose = {}".format(ndt_pose))
    transx = pose.pos.x
    transy = pose.pos.y
    transz = pose.pos.z
    roll = pose.angle.x
    pitch = pose.angle.y
    yaw = pose.angle.z
    trans = OulerToMatrix(transx, transy, transz, roll, pitch, yaw)
    # # trans[:3, :3] = np.linalg.inv(rotation_matrix)
    pos = np.c_[points_array,np.ones(points_array.shape[0])]
    pos = np.asarray(pos)
    if is_map_to_lidar:
        trans = np.linalg.inv(trans)
    pos_trans = pos.dot(trans)
    return np.asarray(pos_trans[:,0:3],dtype=np.float32)

def OulerToMatrix(tx, ty, tz, rx, ry, rz):

    trans1 = np.eye(4)
    trans1[3, 0] = tx
    trans1[3, 1] = ty
    trans1[3, 2] = tz

    transx = np.eye(4)
    # x
    # 1    0    0      0
    # 0    cos  sin    0
    # 0    -sin cos    0
    # 0    0    0      1
    transx[1, 1] = cos(rx)
    transx[2, 1] = -sin(rx)
    transx[1, 2] = sin(rx)
    transx[2, 2] = cos(rx)
    # y
    # cos   0   -sin    0
    # 0     1      0    0
    # sin   0    cos    0
    # 0     0      0    1
    transy = np.eye(4)
    transy[0, 0] = cos(ry)
    transy[0, 2] = -sin(ry)
    transy[2, 0] = sin(ry)
    transy[2, 2] = cos(ry)

    transz = np.eye(4)
    # z
    # cos   sin   0   0
    # -sin  cos   0   0
    #   0   0   1   0
    #   0   0   0   1
    transz[0, 0] = cos(rz)
    transz[1, 0] = -sin(rz)
    transz[0, 1] = sin(rz)
    transz[1, 1] = cos(rz)
    trans = transx.dot(transy).dot(transz).dot(trans1)
    return trans

def cal_sum_squares(point1,point2):
    '''
    calculate the sum of square
    '''
    return (point1[0]-point2[0])**2+(point1[1]-point2[1])**2

def two_points_with_min_distance(list_1,list_2):
    '''
    find the min distance between two points in two list resepctively
    '''
    min_distance = 999999999
    two_points = []
    # print('listtt',list_1,list_2)
    if len(list_1) != 0 and len(list_2) != 0:
        for point_1 in list_1:
            for point_2 in list_2:
                dis = cal_distance(point_1[:2],point_2[:2])
                if min_distance>dis:
                    two_points = [point_1[:2],point_2[:2]]
                    min_distance = dis
        return [two_points,min_distance]
    else:
        return [[],0]

# def min_distance_two_sector(list_1,list_2):
#     min_sum_squares = 999999999
#     two_points = []
#     # print('listtt',list_1,list_2)
#     for point_1 in list_1:
#         for point_2 in list_2:
#             sum_squares = cal_sum_squares(point_1[:2],point_2[:2])
#             if min_sum_squares>sum_squares:
#                 min_sum_squares = sum_squares
#                 two_points = [point_1[:2],point_2[:2]]
#     return min_sum_squares


def bool_in_interval(angular,interval_list):
    '''
    :param angular:
    :param interval_list:the valid angular section
    :return:
    '''
    # print(angular > interval_list[0] and angular < interval_list[1])
    return angular > interval_list[0] and angular < interval_list[1]




def check_numpy_to_torch(x):
    if isinstance(x, np.ndarray):
        return torch.from_numpy(x).float(), True
    return x, False

def rotate_points_along_z(points, angle):
    """
    Args:
        points: (B, N, 3 + C)
        angle: (B), angle along z-axis, angle increases x ==> y
    Returns:

    """
    points, is_numpy = check_numpy_to_torch(points)
    angle, _ = check_numpy_to_torch(angle)

    cosa = torch.cos(angle)
    sina = torch.sin(angle)
    zeros = angle.new_zeros(points.shape[0])
    ones = angle.new_ones(points.shape[0])
    rot_matrix = torch.stack((
        cosa,  sina, zeros,
        -sina, cosa, zeros,
        zeros, zeros, ones
    ), dim=1).view(-1, 3, 3).float()
    points_rot = torch.matmul(points[:, :, 0:3], rot_matrix)
    points_rot = torch.cat((points_rot, points[:, :, 3:]), dim=-1)
    return points_rot.numpy() if is_numpy else points_rot




def boxes_to_corners_3d(boxes3d):
    """
        7 -------- 4
       /|         /|
      6 -------- 5 .
      | |        | |
      . 3 -------- 0
      |/         |/
      2 -------- 1
    Args:
        boxes3d:  (N, 7) [x, y, z, dx, dy, dz, heading], (x, y, z) is the box center

    Returns:
    """
    boxes3d, is_numpy = check_numpy_to_torch(boxes3d)

    template = boxes3d.new_tensor((
        [1, 1, -1], [1, -1, -1], [-1, -1, -1], [-1, 1, -1],
        [1, 1, 1], [1, -1, 1], [-1, -1, 1], [-1, 1, 1],
    )) / 2
    # print(boxes3d.shape,boxes3d[:, None, 3:6].repeat(1, 8, 1).shape)
    # import sys
    # sys.exit()
    corners3d = boxes3d[:, None, 3:6].repeat(1, 8, 1) * template[None, :, :]
    corners3d = rotate_points_along_z(corners3d.view(-1, 8, 3), boxes3d[:, 6]).view(-1, 8, 3)
    corners3d += boxes3d[:, None, 0:3]

    return corners3d.numpy() if is_numpy else corners3d


def in_hull(p, hull):
    """
    :param p: (N, K) test points
    :param hull: (M, K) M corners of a box
    :return (N) bool
    """
    try:
        if not isinstance(hull, Delaunay):
            hull = Delaunay(hull)
        flag = hull.find_simplex(p) >= 0
    except scipy.spatial.qhull.QhullError:
        print('Warning: not a hull %s' % str(hull))
        flag = np.zeros(p.shape[0], dtype=np.bool)

    return flag


def get_points_out_box_index(boxes,points):
    '''
    remove the box which has no points inside
    Args:
        boxes: N X [x,y,z,dx,dy,dz,heading]
        points: M X 3
    '''
    num_gt = boxes.shape[0]
    corners_lidar = boxes_to_corners_3d(boxes)
    num_points_in_boxes = np.zeros((points.shape[0]))
    for i in range(num_gt):
        flag = in_hull(points[:, :3], corners_lidar[i])
        num_points_in_boxes += flag
    num_points_out_boxes = num_points_in_boxes==0
    return num_points_out_boxes
    


def clockwise_angle(v1, v2):
    x1,y1 = v1
    x2,y2 = v2
    dot = x1*x2+y1*y2
    det = x1*y2-y1*x2
    theta = np.arctan2(det, dot)
    theta = theta if theta>0 else 2*np.pi+theta
    return theta


def zone_filtering(pcd_path, range,bp_points_arr,config_dic):
    """
    fiter points according to the range along width, length, hight
    Args: 
        pcd_path:
        range:[x_min, y_min, z_min, x_max, y_max, z_max]
    Returns:
    """
    range_ego = config_dic.range_ego
    range_freespace = config_dic.range_freespace
    if not os.path.exists(pcd_path):
        print("%s is not found".format(pcd_path))
        return -1
    p_c = pcl.load_XYZI(pcd_path).to_array()
    p_c = np.concatenate((p_c,bp_points_arr),axis=0)
    p_c = p_c[np.logical_and(p_c[:,0]>-range_freespace,p_c[:,0]<range_freespace)]
    p_c = p_c[np.logical_and(p_c[:,1]>-range_freespace,p_c[:,1]<range_freespace)]
    p_c = p_c[np.logical_and(p_c[:,2]>range[0],p_c[:,2]<range[1])]
    p_c = p_c[np.logical_or(np.logical_or(p_c[:,0]>range_ego[0],p_c[:,0]<range_ego[2]),np.logical_or(p_c[:,1]>range_ego[1],p_c[:,1]<range_ego[3]))]
    return p_c

def points_sampling(point_array):
    point_1 = point_array[0]
    point_2 = point_array[1]
    pp = point_2-point_1
    length = np.linalg.norm(pp)
    if length > 0.2:
        num = int(length/0.2)
        sampling_length = list(range(num+1))
        # if length % 0.2 != 0:
        sampling_length.append(length)
        sampling_length = np.array(sampling_length)
        sampling_length[:-1] *= 0.2
        # print(sampling_length)
        points = sampling_length.reshape(-1,1) * (pp/length).reshape(-1,3) + point_1
        return points
    else:
        return point_1.reshape(-1,3)


def get_bp_pcd(data_path,frame_id):
        file_list = []
        bp_points_arr = np.empty((0,4))
        for file in os.listdir(os.path.join(data_path,'merge_pcd')):
            if os.path.isdir(os.path.join(data_path,'merge_pcd','{}'.format(file))):
                file_list.append(file)
        for i in file_list:
            pcd_path = os.path.join(data_path,'merge_pcd','{}'.format(i),str(frame_id) + '.pcd')
            if os.path.exists(pcd_path):
                points_array = pcl.load_XYZI(pcd_path).to_array()
                bp_points_arr = np.concatenate((bp_points_arr,points_array),axis=0)
        
        return bp_points_arr