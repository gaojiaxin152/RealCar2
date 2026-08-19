"""Perform data augmentation and preprocessing."""
import argparse
import json
import math
import os
import random
import cv2 as cv
import numpy as np
import shutil

# 定义命令行参数解析器
def get_parser():
    """Return argument parser for generating dataset."""
    parser = argparse.ArgumentParser()
    # 添加必需的数据集类型参数（训练验证集或测试集）
    parser.add_argument('--dataset', required=True,
                        choices=['trainval', 'test'],
                        help="Generate trainval or test dataset.")
    # 添加验证集比例参数
    parser.add_argument('--val_prop', type=float, default=0.1,
                        help="The proportion of val sample in trainval.")
    # 添加标签目录位置参数
    parser.add_argument('--label_directory', required=True,
                        help="The location of label directory.")
    # 添加图像目录位置参数
    parser.add_argument('--image_directory', required=True,
                        help="The location of image directory.")
    # 添加输出目录位置参数
    parser.add_argument('--output_directory', required=True,
                        help="The location of output directory.")
    return parser

# 检查标记点是否太靠近边界
def boundary_check(centralied_marks):
    """Check situation that marking point appears too near to border."""
    for mark in centralied_marks:
        if mark[0] < -290 or mark[0] > 290 or mark[1] < -290 or mark[1] > 290:
            return False
        if mark[2] <= -301 or mark[2] >= 301 or mark[3] <= -301 or mark[3] >= 301:
            print(centralied_marks)
            print("Error!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
            return False
        if mark[2] <= -300:
            print(mark[2])
            mark[2] = -299.9
        if mark[3] >= 300:
            print(mark[3])
            mark[3] = 299.9
    return True

# 检查标记点是否在同一单元格中重叠
def overlap_check(centralied_marks):
    """Check situation that multiple marking points appear in same cell."""
    for i in range(len(centralied_marks) - 1):
        i_x = centralied_marks[i, 0]
        i_y = centralied_marks[i, 1]
        for j in range(i + 1, len(centralied_marks)):
            j_x = centralied_marks[j, 0]
            j_y = centralied_marks[j, 1]
            if abs(j_x - i_x) < 600 / 16 and abs(j_y - i_y) < 600 / 16:
                return False
    return True

# 将坐标转换为 [0, 1] 范围并计算方向标签
def generalize_marks(centralied_marks):
    """Convert coordinate to [0, 1] and calculate direction label."""
    generalized_marks = []
    for mark in centralied_marks:
        direction = math.atan2(mark[3] - mark[1], mark[2] - mark[0])
        generalized_marks.append([(mark[0] + 300.6), (mark[1] + 300.6), (mark[2] + 300.6), (mark[3] + 300.6), mark[4]])
    return generalized_marks

# 使用给定的名称写入图像和标签
def write_image_and_label(name, image, centralied_marks, name_list, label):
    """Write image and label with given name."""
    # name_list.append(os.path.basename(name))
    # print("Processing NO.%d samples: %s..." % (len(name_list), name_list[-1]))
    image = cv.resize(image, (600, 600))
    cv.imwrite(name + '.jpg', image, [int(cv.IMWRITE_JPEG_QUALITY), 100])
    with open(name + '.json', 'w') as file:
        data_to_write = {"marks": generalize_marks(centralied_marks),
                         "limiters": label['limiters'],
                         "slots": label['slots'] }
        json.dump(data_to_write, file)
        

# 以给定角度旋转向量
def rotate_vector(vector, angle_degree):
    """Rotate a vector with given angle in degree."""
    angle_rad = math.pi * angle_degree / 180
    xval = vector[0]*math.cos(angle_rad) + vector[1]*math.sin(angle_rad)
    yval = -vector[0]*math.sin(angle_rad) + vector[1]*math.cos(angle_rad)
    return xval, yval
 

# 以给定角度旋转中心化标记
def rotate_centralized_marks(centralied_marks, angle_degree):
    """Rotate centralized marks with given angle in degree."""
    rotated_marks = centralied_marks.copy()
    for i in range(centralied_marks.shape[0]):
        mark = centralied_marks[i]
        rotated_marks[i, 0:2] = rotate_vector(mark[0:2], angle_degree)
        rotated_marks[i, 2:4] = rotate_vector(mark[2:4], angle_degree)
    return rotated_marks


# 以给定角度旋转图像
def rotate_image(image, angle_degree):
    """Rotate image with given angle in degree."""
    rows, cols, _ = image.shape
    rotation_matrix = cv.getRotationMatrix2D((rows/2, cols/2), angle_degree, 1)
    return cv.warpAffine(image, rotation_matrix, (rows, cols))


# 生成数据集
def generate_dataset(args):
    # """Generate dataset according to arguments."""
    val_directory = os.path.join(args.output_directory, 'val')
    if args.dataset == 'trainval':
        # 如果是训练验证集，设置验证集目录和训练集目录
        args.output_directory = os.path.join(args.output_directory, 'train')
    elif args.dataset == 'test':
        # 如果是测试集，设置测试集目录
        args.output_directory = os.path.join(args.output_directory, 'test')
    os.makedirs(args.output_directory, exist_ok=True)
    name_list = []
    count = 0
    for label_file in os.listdir(args.label_directory):
        # count += 1
        # if count % 2 != 0:
            # continue
        name = os.path.splitext(label_file)[0]
        print("Processing NO.%d samples: %s..." % (len(name_list), name))
        
        image = cv.imread(os.path.join(args.image_directory, name + '.jpg'))
        if not os.path.exists(os.path.join(args.image_directory, name + '.jpg')):
            print("文件不存在，程序退出。")
            continue
        
        name_list.append(name)
        with open(os.path.join(args.label_directory, label_file), 'r') as file:
            label = json.load(file)
        centralied_marks = np.array(label['marks']).astype(float)
        if len(centralied_marks.shape) < 2:
            centralied_marks = np.expand_dims(centralied_marks, axis=0)
        centralied_marks[:, 0:4] = centralied_marks[:, 0:4] - 300.5
        
        # centralied_limiters = np.array(label['limiters']).astype(float)
        # if len(centralied_limiters.shape) < 2:
        #     centralied_limiters = np.expand_dims(centralied_limiters, axis=0)
        # centralied_limiters[:, 0:2] = centralied_limiters[:, 0:2] - 300.5
        
        # 检查标记点是否符合边界和重叠条件
        if boundary_check(centralied_marks):
            output_name = os.path.join(args.output_directory, name)
            write_image_and_label(output_name, image, centralied_marks, name_list, label)
            # int_image = cv.imread(os.path.join(args.image_directory, name + '_int.jpg'))
            # cv.imwrite(os.path.join(args.output_directory, name + '_int.jpg'), int_image, [int(cv.IMWRITE_JPEG_QUALITY), 100])
        else:
            print("Warning: %s is not valid." % name_list[-1])

        if args.dataset == 'test':
            continue
        
        # # 在0-360度中随机采样n个不重复的角度值
        # sampled_angles = random.sample(range(30, 330), 4)

        # # 对每个采样到的角度进行图像旋转和标记
        # for angle in range(30, 330, 30):
        #     rotated_marks = rotate_centralized_marks(centralied_marks, angle)
        #     if boundary_check(rotated_marks) and overlap_check(rotated_marks):
        #         rotated_image = rotate_image(image, angle)
        #         output_name = os.path.join(
        #             args.output_directory, name + '_' + str(angle))
        #         write_image_and_label(
        #             output_name, rotated_image, rotated_marks, name_list, label)
                
    if args.dataset == 'trainval':
        if args.val_prop <= 0 or args.val_prop > 1:
            return
        
        print("Dividing training set and validation set...")
        # 随机选择一部分样本作为验证集
        name_list = []
        for file in os.listdir(args.output_directory):
            name = os.path.splitext(file)[0]
            name_list.append(name)
        val_idx = random.sample(list(range(len(name_list))),
                                int(round(len(name_list)*args.val_prop)))
        val_samples = [name_list[idx] for idx in val_idx]
        os.makedirs(val_directory, exist_ok=True)
        # 移动验证样本到验证集目录
        for val_sample in val_samples:
            train_directory = args.output_directory
            image_src = os.path.join(train_directory, val_sample + '.jpg')
            label_src = os.path.join(train_directory, val_sample + '.json')
            image_dst = os.path.join(val_directory, val_sample + '.jpg')
            label_dst = os.path.join(val_directory, val_sample + '.json')
            try:
                os.rename(image_src, image_dst)
                os.rename(label_src, label_dst)
            except Exception as e:
                print(f"无文件（可能重复移动）：{e}")
            
            
    # --------------------------------只采样--------------------------------------------
    # if args.dataset == 'trainval':
    #     print("Dividing training set and validation set...")
    #     # 随机选择一部分样本作为验证集
    #     name_list = []
    #     val_directory = os.path.join(args.output_directory, 'val')
    #     for label_file in os.listdir(args.label_directory):
    #         name = os.path.splitext(label_file)[0]
    #         name_list.append(name)
    #     val_idx = random.sample(list(range(len(name_list))),
    #                             int(round(len(name_list)*args.val_prop)))
    #     val_samples = [name_list[idx] for idx in val_idx]
    #     os.makedirs(val_directory, exist_ok=True)
    #     # 移动验证样本到验证集目录
    #     for val_sample in val_samples:
    #         image_src = os.path.join(args.image_directory, val_sample + '.jpg')
    #         label_src = os.path.join(args.label_directory, val_sample + '.json')
    #         image_dst = os.path.join(val_directory, val_sample + '.jpg')
    #         label_dst = os.path.join(val_directory, val_sample + '.json')
    #         try:
    #             shutil.copy(image_src, image_dst)
    #             shutil.copy(label_src, label_dst)
    #         except Exception as e:
    #             print(f"无文件（可能重复移动）：{e}")
    # -----------------------------------------------------------------------------
    
    print("Done.")

if __name__ == '__main__':
    generate_dataset(get_parser().parse_args())