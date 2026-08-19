# Copyright (c) Facebook, Inc. and its affiliates. All Rights Reserved
"""
svfs dataset which returns image_id for evaluation.

"""
from pathlib import Path
from torchvision import transforms
from torch.utils.data import Dataset
import torch
from natsort import natsorted
import os
import json
from PIL import Image, ImageOps

class CustomDataset(Dataset):
    def __init__(self, images, labels, svfs_train_path):
        self.images = images
        self.labels = labels
        self.transform = transforms.Compose([transforms.ToTensor()])
        self.svfs_train_path = svfs_train_path
    
    def __len__(self):
        return len(self.images)
    
    def __getitem__(self, index):
        filename = self.images[index]
        label = self.labels[index]
        
        pcd_image_name = os.path.splitext(filename)[0] + ".png"
        image_path1 = os.path.join(self.svfs_train_path + "/pcd", pcd_image_name)
        image_path2 = os.path.join(self.svfs_train_path + "/dense_pcd", pcd_image_name)
        image_path3 = os.path.join(self.svfs_train_path + "/origin", pcd_image_name)
        rgb_image = self.transform(Image.open(image_path1).convert('L'))
        scan_pcd_image = self.transform(Image.open(image_path2).convert('L'))
        map_pcd_image = self.transform(Image.open(image_path3).convert('L'))      
        
        combined_image = torch.cat((rgb_image, scan_pcd_image, map_pcd_image), dim=0)
        return combined_image, label

def build(image_set, args):
    """
    params image_set: train/val  训练还是验证
    params args: main Namespaces中的参数
    """
    if image_set == 'train':
        images = []
        labels = []
        # 遍历图像文件夹中的图像文件
        
        for filename in natsorted(os.listdir(args.svfs_train_path + "/pcd")):
            if filename.endswith(".png"):
                # 构建图像文件的完整路径
                # pcd_image_name = os.path.splitext(filename)[0] + ".png"
                # image_path = os.path.join(args.svfs_train_path + "/pcd", pcd_image_name)
                # scan_pcd_image_path = os.path.join(args.svfs_train_path + "/dense_pcd", pcd_image_name)
                # map_pcd_image_path = os.path.join(args.svfs_train_path + "/origin", pcd_image_name)
        
                # 加载图像
                # rgb_image = transform(Image.open(image_path).convert('L'))
                # scan_pcd_image = transform(Image.open(scan_pcd_image_path).convert('L'))
                # map_pcd_image = transform(Image.open(map_pcd_image_path).convert('L'))      
                # combined_image = torch.cat((rgb_image, scan_pcd_image, map_pcd_image), dim=0)
                
                # 构建JSON文件的完整路径
                json_filename = os.path.splitext(filename)[0] + ".json"
                json_path = os.path.join(args.svfs_train_path + "/json", json_filename)
                
                # 加载JSON文件中的标签内容
                with open(json_path, "r") as f:
                    label_data = json.load(f)                
                
                # 获取图像对应的标签
                label = label_data["polar_radius"]
                label = torch.tensor(label, dtype=torch.float32) / 708
                label = label.unsqueeze(0)
                
                # 将图像和标签添加到容器中
                images.append(filename)
                labels.append(label)
                # 输入读取信息
                print("read info: ", filename)
        dataset = CustomDataset(images, labels, args.svfs_train_path)
        return dataset
    else:
        return None
