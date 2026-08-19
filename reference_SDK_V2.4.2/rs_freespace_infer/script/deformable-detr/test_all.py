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

import numpy as np
import torch
from torch.utils.data import DataLoader
import datasets
import util.misc as utils
import datasets.samplers as samplers
from datasets import build_dataset
from engine import train_one_epoch
from models import build_model
from torchvision import transforms
from tqdm import tqdm
from PIL import Image
from util.misc import NestedTensor
import io
import cv2
from tensorboardX import SummaryWriter

def get_args_parser():
    parser = argparse.ArgumentParser('Deformable DETR Detector', add_help=False)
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
    parser.add_argument('--position_embedding_scale', default=2 * np.pi, type=float,
                        help="position / size * scale")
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
    parser.add_argument('--svfs_train_path', type=str, default=' ')
    parser.add_argument('--svfs_val_path', type=str, default=' ')
    
    parser.add_argument('--test_sample_path', type=str, default='/mnt/Datacenter/share/yanzhi/20240605/2024_0322_tongyongzhangaiwu_2023-11-23-15-28-48/freespace_input/') 
    parser.add_argument('--pretrained_model_path', type=str, default="../../config/model/resnet18-f37072fd.pth")
    
    parser.add_argument('--remove_difficult', action='store_true')

    parser.add_argument('--output_dir', default='/home/sti/train_data/model',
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

    return parser

def custom_collate(batch):
    data = [item[0] for item in batch]
    target = [item[1] for item in batch]
    
    # 将图像数据转换为张量
    data = torch.stack(data)
    # target = torch.stack(target)
    return data, target        

        
def main(args):
    
    # fix the seed for reproducibility  固定随机数种子
    seed = args.seed + utils.get_rank()
    torch.manual_seed(seed)
    np.random.seed(seed)
    random.seed(seed)    
    
    device = torch.device(args.device)
    
    model, criterion, postprocessors = build_model(args)
    model.to(device)

    
    # 加载训练好的模型
    checkpoint = torch.load('/home/sti/0605_fpn.pth', map_location='cpu')
    model.load_state_dict(checkpoint['model'])
    # 将模型设置为评估模式
    model.eval()
    
    # 加载sample测试
    transform = transforms.Compose([transforms.ToTensor()])
    
    
    with torch.no_grad():
        image_dir = Path(args.test_sample_path + "/pcd")
        for img_path in tqdm(list(image_dir.glob('*.png'))):
            img_name = img_path.stem
            rgb_image = transform(Image.open(str(img_path)).convert('L'))
            scan_pcd_image = transform(Image.open(args.test_sample_path + "/dense_pcd/" + img_name + ".png").convert('L'))
            map_pcd_image = transform(Image.open(args.test_sample_path + "/origin/" + img_name + ".png").convert('L'))

            combined_image = torch.cat((rgb_image, scan_pcd_image, map_pcd_image), dim=0)
            combined_image = combined_image.unsqueeze(0)
            b, c, h, w = combined_image.shape

            mask = torch.zeros((b, h, w), dtype=torch.bool, device=device)
            # mask[:, h//2-90:h//2+90, w//2-40:w//2+40] = 1

            sample =  NestedTensor(combined_image, mask)
            
            sample = sample.to(device)
            
            outputs = model(sample)
            
            pred_dists = postprocessors['dist'](outputs)
            
            list_dists = pred_dists[0]['dist'].squeeze().cpu().numpy()

            visual_image = cv2.imread(str(args.test_sample_path + "/dense_pcd/" + img_name + ".png"))
            last_x, last_y = None, None

            for i in range(len(list_dists)):
                element = list_dists[i]
                x = int(300 + element * np.cos(np.deg2rad(i)))
                y = int(300 + element * np.sin(np.deg2rad(i)))

                if last_x is not None and last_y is not None:
                    cv2.line(visual_image, (last_x, last_y), (x, y), (0, 0, 255), 2)

                # cv2.circle(visual_image, (x, y), 1, (255, 255, 255), 1)
                last_x, last_y = x, y
    
            path = Path(args.test_sample_path + "/output_deform/")
            path.mkdir(parents=True, exist_ok=True)
            cv2.imwrite(args.test_sample_path + "/output_deform/" + img_name + ".png", visual_image)


if __name__ == '__main__':
    parser = argparse.ArgumentParser('DETR test script', parents=[get_args_parser()])
    args = parser.parse_args()
    if args.output_dir:
        Path(args.output_dir).mkdir(parents=True, exist_ok=True)
    main(args)