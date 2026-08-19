import cv2
import time
import json
import torch
import pprint
import numpy as np
from pathlib import Path
import argparse
from PIL import Image
from tqdm import tqdm
from torchvision import transforms as T

from psdet.utils.config import get_config
from psdet.utils.common import get_logger
from psdet.models.builder import build_model
from psdet.models.point_detector import detector_base

def save_json(save_dir, img_path, pred_dicts):
    img_name = Path(img_path).stem

    width = 600
    height = 600
    points_pred = pred_dicts['points_pred']
    slots_pred = pred_dicts['slots_pred']
    # limiters_pred = pred_dicts['limiters_pred']

    # 创建用于存储点的字典
    json_data = {"marks": [], "limiters": []}

    # for j in range(len(points_pred[0])):
    #     point = points_pred[0][j][1]
    #     p0_x = width * point[0]
    #     p0_y = height * point[1]

    #     # 将点添加到字典中
    #     json_data["marks"].append([p0_x, p0_y, 0, 0, 0])
        
    # 定义垂直和水平停车位之间的最小和最大距离
    VSLOT_MIN_DIST = 0.020
    VSLOT_MAX_DIST = 0.060203015

    # 分隔线的长度
    SHORT_SEPARATOR_LENGTH = 0.147682628
    LONG_SEPARATOR_LENGTH = 0.346888182
    for j in range(len(slots_pred[0])):
        position = slots_pred[0][j][1]
        if np.isnan(position[0]) or np.isnan(position[1]) or np.isnan(position[2]) or np.isnan(position[3]):
            continue
        p0_x = width * position[0] - 0.5
        p0_y = height * position[1] - 0.5
        p1_x = width * position[2] - 0.5
        p1_y = height * position[3] - 0.5
        vec = np.array([p1_x - p0_x, p1_y - p0_y])  #车位点方向
        vec = vec / np.linalg.norm(vec)
        distance =( position[0] - position[2] )**2 + ( position[1] - position[3] )**2

        # 这里的判断是为了画出车位线的长度，但不知道为什么要这么判断
        if VSLOT_MIN_DIST <= distance <= VSLOT_MAX_DIST:
            separating_length = LONG_SEPARATOR_LENGTH
        else:
            separating_length = SHORT_SEPARATOR_LENGTH
        
        #接着，代码计算出另外两个点 (p2 和 p3)。这些点是通过在 p0 和 p1 的基础上，沿垂直于车位线方向移动一定长度（separating_length）得到的。这个移动的方向是由原向量（vec）旋转90度得到的，即如果原向量是 (x, y)，旋转后的向量是 (-y, x)
        # Q: 能否处理非直角车位
        
        p2_x = p0_x + height * separating_length * vec[1]
        p2_y = p0_y - width * separating_length * vec[0]
        p3_x = p1_x + height * separating_length * vec[1]
        p3_y = p1_y - width * separating_length * vec[0]
        if np.isnan(vec[0]) or np.isnan(vec[1]):
            continue
        # 将点添加到字典中
        json_data["marks"].append([p0_x, p0_y, p2_x, p2_y, 0])
        json_data["marks"].append([p1_x, p1_y, p3_x, p3_y, 0])
        
    # for j in range(len(limiters_pred[0])):
    #     position = limiters_pred[0][j][1]
    #     if np.isnan(position[0]) or np.isnan(position[1]):
    #         continue
    #     p_x = width * position[0] - 0.5
    #     p_y = height * position[1] - 0.5
    #     json_data["limiters"].append([p_x, p_y])

    # 定义保存 JSON 文件的路径
    json_path = save_dir / ('%s.json' % (img_name + "_lern"))

    # 将字典写入 JSON 文件
    with open(json_path, 'w') as json_file:
        json.dump(json_data, json_file, indent=4)

    return json_path
    
    


def draw_point(image, pred_dicts):
    width = 600
    height = 600
    points_pred = pred_dicts['points_pred']
    for j in range(len(points_pred[0])):
        point = points_pred[0][j][1]
        p0_x = width * point[0]
        p0_y = height * point[1]
        cv2.circle(image, (int(p0_x), int(p0_y)), 3,  (0, 255, 0), 4)
            
    # limiters_pred = pred_dicts['limiters_pred']
    # for j in range(len(limiters_pred[0])):
    #     position = limiters_pred[0][j][1]
    #     p0_x = width * position[0]
    #     p0_y = height * position[1]
    #     cv2.circle(image, (int(p0_x), int(p0_y)), 3,  (0, 255, 255), 4)
        
    return image


def draw_parking_slot(image, pred_dicts):
    slots_pred = pred_dicts['slots_pred']

    width = 600
    height = 600
    
    # 定义垂直和水平停车位之间的最小和最大距离
    VSLOT_MIN_DIST = 0.020
    VSLOT_MAX_DIST = 0.060203015

    # 分隔线的长度
    SHORT_SEPARATOR_LENGTH = 0.147682628
    LONG_SEPARATOR_LENGTH = 0.346888182
    junctions = []
    for j in range(len(slots_pred[0])):
        position = slots_pred[0][j][1]
        if np.isnan(position[0]) or np.isnan(position[1]) or np.isnan(position[2]) or np.isnan(position[3]):
            return image 
        p0_x = width * position[0] - 0.5
        p0_y = height * position[1] - 0.5
        p1_x = width * position[2] - 0.5
        p1_y = height * position[3] - 0.5
        vec = np.array([p1_x - p0_x, p1_y - p0_y])  #车位点方向
        vec = vec / np.linalg.norm(vec)
        
        # 计算车位入口两点间的距离
        distance =( position[0] - position[2] )**2 + ( position[1] - position[3] )**2 
        
        # 根据距离选择分隔线的长度
        if VSLOT_MIN_DIST <= distance <= VSLOT_MAX_DIST:
            separating_length = LONG_SEPARATOR_LENGTH
        else:
            separating_length = SHORT_SEPARATOR_LENGTH
        
        #接着，代码计算出另外两个点 (p2 和 p3)。这些点是通过在 p0 和 p1 的基础上，沿垂直于车位线方向移动一定长度（separating_length）得到的。这个移动的方向是由原向量（vec）旋转90度得到的，即如果原向量是 (x, y)，旋转后的向量是 (-y, x)
        # Q: 能否处理非直角车位
        p2_x = p0_x + height * separating_length * vec[1]
        p2_y = p0_y - width * separating_length * vec[0]
        p3_x = p1_x + height * separating_length * vec[1]
        p3_y = p1_y - width * separating_length * vec[0]
        if np.isnan(vec[0]) or np.isnan(vec[1]):
            return image 
        p0_x = int(round(p0_x))
        p0_y = int(round(p0_y))
        p1_x = int(round(p1_x))
        p1_y = int(round(p1_y))
        p2_x = int(round(p2_x))
        p2_y = int(round(p2_y))
        p3_x = int(round(p3_x))
        p3_y = int(round(p3_y))
        cv2.line(image, (p0_x, p0_y), (p1_x, p1_y), (255, 0, 0), 2)
        cv2.line(image, (p0_x, p0_y), (p2_x, p2_y), (255, 0, 0), 2)
        cv2.line(image, (p1_x, p1_y), (p3_x, p3_y), (255, 0, 0), 2)


        #cv2.circle(image, (p0_x, p0_y), 3,  (0, 0, 255), 4)
        junctions.append((p0_x, p0_y))
        junctions.append((p1_x, p1_y))
        
    for junction in junctions:
        cv2.circle(image, junction, 3,  (0, 0, 255), 4)
    
    return image
    
def main():

    cfg = get_config()
    logger = get_logger(cfg.log_dir, cfg.tag)
    # logger.info(pprint.pformat(cfg))

    model = build_model(cfg.model)
    # logger.info(model)
    
    
    
    if cfg.image_dir is None:
        image_dir = Path('/home/sti/localData/ParserData/guangqi03/05_map/result/BEV_infer')
    else:
        image_dir = Path(cfg.image_dir)
        
    if cfg.save_dir is None:
        save_dir = Path(cfg.output_dir) / 'timon_predictions'
    else:
        save_dir = Path(cfg.save_dir)
        
    save_dir.mkdir(parents=True, exist_ok=True)
        
    display = True

    # load checkpoint
    model.load_params_from_file(filename=cfg.ckpt, logger=logger, to_cpu=False)
    model.cuda()
    model.eval()
    
    if display:
        car = cv2.imread('images/car.png')
        car = cv2.resize(car, (512, 512))

    image_transform = T.Compose([T.ToTensor()])

    with torch.no_grad():

        for img_path in tqdm(list(image_dir.glob('*.jpg'))):
            img_name = img_path.stem
            if img_path.name.endswith('_int.jpg'):
                continue
            # print('Processing %s' % img_name)
            
            data_dict = {} 
            image  = cv2.imread(str(img_path))
            image_show  = image.copy()
            
            # 这里有问题 需要DEBUG
            # image0 = cv2.resize(image, (512, 512))
            # image = image0/255.
            # image_tensor = torch.from_numpy(image).float().permute(2, 0, 1).unsqueeze(0).cuda()
            
            img_file = str(img_path)
            image = Image.open(img_file)
            image = image.resize((512, 512), Image.BILINEAR)
            image = image_transform(image)
            image_tensor = image.unsqueeze(0).cuda()
            
            # # 读取强度图像
            # intensity_file = str(img_path).replace('.jpg', '_int.jpg')
            # intensity_image = cv2.imread(intensity_file, cv2.IMREAD_GRAYSCALE)
            # intensity_image = cv2.resize(intensity_image, (512, 512))
            # intensity_image = intensity_image / 255.
            # # 转换强度图像为Tensor
            # intensity_image_tensor = torch.from_numpy(intensity_image).float().unsqueeze(0).unsqueeze(0).cuda()
            # # 合并图像
            # combined_image = torch.cat((intensity_image_tensor, image_tensor), dim=1)  # 在通道维度上合并

            data_dict['image'] = image_tensor
            # data_dict['image'] = torch.from_numpy(image).float().permute(2, 0, 1).unsqueeze(0).cuda()

            start_time = time.time()
            pred_dicts, ret_dict = model(data_dict)
            sec_per_example = (time.time() - start_time)
            # print('Info speed: %.4f second per example.' % sec_per_example)
            
            if display:
                image = draw_parking_slot(image_show, pred_dicts)
                image = draw_point(image_show, pred_dicts)
                # image[145:365, 210:300] = 0
                # image += car
                # cv2.imshow('image',image.astype(np.uint8))
                # cv2.waitKey(0)
                
                save_path = save_dir / ('%s.jpg' % img_name)
                cv2.imwrite(str(save_path), image)
                # print('Saved to %s' % save_path)
            json_path = save_json(save_dir, img_path, pred_dicts)
            # print('Saved to %s' % json_path)
    # if display:
    #     cv2.destroyAllWindows()

if __name__ == '__main__':
    main()