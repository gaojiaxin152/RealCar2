#!/usr/bin/python
# -*- coding=utf-8 -*-

from turtle import distance
import cv2
import numpy as np
import pcl
import os, sys
from math import tan,cos,atan2,sqrt,sin,pi
from copy import deepcopy
import csv
from tqdm import tqdm
import time
import yaml
from easydict import EasyDict as edict

from src.utils import read_lidar_bin,cal_corners, zone_filtering, get_points_out_box_index, points_sampling, clockwise_angle,get_bp_pcd



class ROI2FreeSpace():
  
    def __init__(self, result_path, angular=360, num=600, min_width=2, start_frame = 0,  debug= False):
        self.debug = debug
        self.result_path = result_path
        if self.debug:
            os.makedirs(os.path.join(self.result_path,'freespace_pic'),exist_ok=True)
        self.angular = angular
        self.num = num
        self.min_width = min_width 
        assert os.path.exists(os.path.join(self.result_path,'perception/perception.bin')), os.path.join(self.result_path,'perception/perception.bin')+' not found'
        assert os.path.exists(os.path.join(self.result_path,'merge_pcd')), os.path.join(self.result_path,'merge_pcd')+' not found'
        self.local_data  = read_lidar_bin(os.path.join(self.result_path,'perception/perception.bin'))
        self.sector_resolution = angular*pi/(num-1)/180
        self.distance_list = [[]]*num
        # self.visual_image = np.zeros((4000,4000))
        self.next_frame = start_frame
        self.start_frame = start_frame
        self.half_angular = angular/2/180*pi
        self.last_frame = start_frame
        self.config_yaml_path = '../../config/roi2freespace.yaml'
        with open(self.config_yaml_path, 'r') as f:
            config = f.read()
            self.config_dic = edict(yaml.load(config, Loader=yaml.FullLoader))
        if self.config_dic.is_save_to_pcd:
            os.makedirs(os.path.join(self.result_path,'freespace'),exist_ok=True)
        self.csv_head = ['frameNum','timeStamp']
        self.csv_head_tmp = ['frameNum','timeStamp']
        for i in range(self.num):
            self.csv_head_tmp += ['sector_'+str(i)+'_x','sector_'+str(i)+'_y','is_vaild'+'_'+str(i)]
            self.csv_head += ['sector_'+str(i)+'_x','sector_'+str(i)+'_y']


    def interpolation_n_th_distance(self,point1, point2, ip_angular):
        '''
        the interpolation of distance in n_th sector between point1 and point2
        :param self:
        :param point1:
        :param point2:
        :param ip_angular: the angular between the x-axis and the interpolated point
        :return:
        '''
        # if is_road_edge and cal_distance(point1,point2) < self.min_width:
        #     return
        # print('two',point1,point2)
        if point2[0] - point1[0] == 0:
                return [point1[0],point1[0]* tan(ip_angular), point1[0] / cos(ip_angular)]
        slop = (point2[1] - point1[1]) / (point2[0] - point1[0])
        # print('sss',slop)
        x = (point1[1] - slop * point1[0]) / (tan(ip_angular) - slop)
        y = slop*(x-point1[0]) + point1[1]
        # print('so',point1[1] - slop * point1[0],tan(ip_angular) - slop)
        # print('interpolation',[x,y,sqrt(x**2+y**2)],[x, x * tan(ip_angular), x / cos(ip_angular)])
        return [x,y,sqrt(x**2+y**2)]
        # return [x, x * tan(ip_angular), x / cos(ip_angular)]


    def perceptron_points_every_frame(self,frame_id):
        '''
        get the four corners on the road of all perceptron in every frame
        Arguments:
            frame_id:
        Return: 
        '''
        frame_data = self.local_data.percept_set[frame_id]
        perceptron_points_list = []
        for perceptron in frame_data.perceptron:
            if sqrt(perceptron.center.x**2+perceptron.center.y**2)<=50:
                perceptron_points_list.append(cal_corners(perceptron))
        return np.asarray(perceptron_points_list,dtype=np.float32) if len(perceptron_points_list) != 0 else -1

    

    def angular_r_to_index(self,angular_):
        '''
        :param angular: the angular in radian
        :return:
        '''
        return round((angular_+self.angular*pi/2/180)*180/pi/(self.angular/(self.num-1)))


    def perceptron_in_sector(self,frame_id):
        '''
        project the perceptron points into the sector, interpolat the abscent points  
        '''
        perceptron_points_dir = {}
        for i in range(self.num):
            perceptron_points_dir[i] = []
        # perceptron_coordinates = self.perceptron_points_every_frame(frame_id)
        # if isinstance(perceptron_coordinates,int):
        #     return perceptron_points_dir
        # perceptron_coordinates = perceptron_coordinates[:, :, :2]
        
        # perceptron_coordinates = perceptron_coordinates[np.logical_and(np.any(perceptron_coordinates[:, :, 0] > -60, axis=1),np.any(perceptron_coordinates[:, :, 0] < 60, axis=1))]
        # # self.visual_image = cv2.polylines(self.visual_image,np.asarray((perceptron_coordinates[:,:,0:2]+200)*10,dtype=np.int32),True,color=200,thickness=2)
        
        # for locat in perceptron_coordinates:
        #     four_points = [[float(i[0]),float(i[1])] for i in locat]
        #     endpoints_list = [[0,1],[1,2],[2,3],[3,0]]  
            
        #     for i in range(len(four_points)):
        #         four_points[i].append(sqrt(four_points[i][0]**2+four_points[i][1]**2))
        #     locat_angular = [atan2(i[1], i[0]) for i in locat]
        #     for j in endpoints_list:
        #         index_1 = self.angular_r_to_index(atan2(four_points[j[0]][1],four_points[j[0]][0]))
        #         perceptron_points_dir[index_1].append(four_points[j[0]])
        #         # print(index_1,four_points[j[0]])

        #         index_2 = self.angular_r_to_index(atan2(four_points[j[1]][1],four_points[j[1]][0]))
        #         perceptron_points_dir[index_2].append(four_points[j[1]])
                
        #         min_index = min(index_1,index_2)
        #         max_index = max(index_1,index_2)
        #         point1 = four_points[j[0]]
        #         point2 = four_points[j[1]]
        #         if min_index <self.num/4 and max_index>3*self.num/4:
                    
        #             point_x = [-point1[1]*(point1[0]-point2[0])/(point1[1]-point2[1])+point1[0],0]
        #             if min_index == index_1:
        #                 point1 = four_points[j[0]]
        #                 point2 = four_points[j[1]]
        #             else:
        #                 point1 = four_points[j[1]]
        #                 point2 = four_points[j[0]]
        #             for m in range(0,min_index):
        #                 interp_info = self.interpolation_n_th_distance(point_x,point1,-self.half_angular+(m+0.5)*self.sector_resolution)
        #                 perceptron_points_dir[m].append(interp_info)
        #             for n in range(max_index+1,self.num):
        #                 interp_info = self.interpolation_n_th_distance(point_x,point2,-self.half_angular+(n+0.5)*self.sector_resolution)
        #                 perceptron_points_dir[n].append(interp_info)
        #         else:
        #             for h in range(min_index+1,max_index):
        #                 interp_info = self.interpolation_n_th_distance(point1,point2,-self.half_angular+(h+0.5)*self.sector_resolution)
        #                 perceptron_points_dir[h].append(interp_info)
        return perceptron_points_dir

    def points_in_cylinder_grid_filter(self,frame_id, radius_ratio,percept_info):
        objs = self.local_data.percept_set[frame_id].perceptron
        boxes = []
        for obj in objs:
            if sqrt(obj.center.x**2+ obj.center.y**2) > 50:
                continue
            boxes.append([obj.center.x,obj.center.y,obj.center.z,obj.length,obj.width,obj.height,np.arctan2(obj.direction.y,obj.direction.x)])
        bp_points_arr = get_bp_pcd(self.result_path,frame_id)
        points = zone_filtering(os.path.join(self.result_path,'merge_pcd/'+str(frame_id)+'.pcd'),[-0.2,1.7],bp_points_arr,self.config_dic)
        # if len(boxes) > 0:
        #     points_out_box_index = get_points_out_box_index(np.array(boxes),points)
        #     points = points[points_out_box_index]
        angular_index = np.round((np.arctan2(points[:,1],points[:,0])+360*pi/2/180)/pi*180/(360/(360)))
        distance_index = np.round(np.linalg.norm(points[:,:2],axis=1)/radius_ratio)
        cylinder_index = np.c_[angular_index,distance_index]
        sorted_index = np.lexsort(cylinder_index[:,::-1].T)
        cylinder_index = cylinder_index[sorted_index]
        points = points[sorted_index]
        unique_array, unique_index, count_ = np.unique(cylinder_index,axis=0, return_counts=True, return_index=True)
        selected_points = np.zeros((0,4))
        tmp_index = cylinder_index[unique_index[0]][0]
        tmp_z_mean = 0
        for i in range(count_.shape[0]):
            if count_[i] > 1:
                al_index = cylinder_index[unique_index[i]][0]
                dis_index = cylinder_index[unique_index[i]][1]
                points_in_sector = points[unique_index[i]:unique_index[i]+count_[i]]
                z_mean = np.mean(points_in_sector[:,2])
                max_height_diff = np.max(points_in_sector[:,2])-np.min(points_in_sector[:,2])
                if max_height_diff>0.25 or z_mean>0.25:
                    if al_index == tmp_index:
                        if z_mean - tmp_z_mean > 0.25:
                            points_in_sector = points_in_sector[points_in_sector[:,2]  >= 0.25]
                            selected_points = np.concatenate((selected_points,points_in_sector),axis=0)
                        elif z_mean > 0.25 and z_mean - tmp_z_mean >= 0.15:
                            points_in_sector = points_in_sector[points_in_sector[:,2]  >= 0.25]
                            selected_points = np.concatenate((selected_points,points_in_sector),axis=0)
                    else:
                        if z_mean > 0.25:
                            points_in_sector = points_in_sector[points_in_sector[:,2] >= 0.25]
                            selected_points = np.concatenate((selected_points,points_in_sector),axis=0)
                        else:
                            points_in_sector = points_in_sector[points_in_sector[:,2] - np.min(points_in_sector[:,2]) >= 0.25]
                            selected_points = np.concatenate((selected_points,points_in_sector),axis=0)
                tmp_index = al_index
                tmp_z_mean = z_mean
        # selected_points[:,2] = 1
        points_angular_index = np.round((np.arctan2(selected_points[:,1],selected_points[:,0])+self.half_angular)/self.sector_resolution)
        distance = np.linalg.norm(selected_points[:,:2],axis=1)
        angular_distance_array = np.c_[points_angular_index,distance]
        angular_distance_array_sorted_index = np.lexsort(angular_distance_array[:,::-1].T)
        angular_distance_array = angular_distance_array[angular_distance_array_sorted_index]
        selected_points = selected_points[angular_distance_array_sorted_index]
        unique_sector, unique_sector_index = np.unique(angular_distance_array[:,0],return_index=True)
        finally_points = []
        unique_sector = list(unique_sector)
        range_freespace = self.config_dic.range_freespace
        for index_ in range(self.num):
            if  index_ in unique_sector:
                x,y = selected_points[unique_sector_index[unique_sector.index(index_)]][:2]
                percept_info[index_].append([x,y,sqrt(x**2 + y**2),1])
                finally_points.append(selected_points[unique_sector_index[unique_sector.index(index_)]])
            else: 
                theta = (index_+0.5)*360/self.num*pi/180-(360*pi/2/180)
                finally_points.append(np.array([range_freespace*cos(theta),range_freespace*sin(theta),0,0]))
        finally_points = []
        total_info = {}
        for k,v in percept_info.items():
            if len(v) != 0:
                info_ = min(v,key=lambda x: x[2])
                if info_[2] <=range_freespace:
                    finally_points.append(info_)
                    total_info[k] = info_
                else:
                    theta = (k+0.5)*360/self.num*pi/180-(360*pi/2/180)
                    # print(theta)
                    finally_points.append(np.array([range_freespace*cos(theta),range_freespace*sin(theta),range_freespace,0]))
                    total_info[k] = [range_freespace*cos(theta),range_freespace*sin(theta),range_freespace,0]
            else:
                theta = (k+0.5)*360/self.num*pi/180-(360*pi/2/180)
                # print(theta)
                finally_points.append(np.array([range_freespace*cos(theta),range_freespace*sin(theta),range_freespace,0]))
                total_info[k] = [range_freespace*cos(theta),range_freespace*sin(theta),range_freespace,0]
        finally_points = np.array(finally_points,dtype=np.float32)

        finally_points[:,2] = 0
        num_points = finally_points.shape[0]
        diff_array = finally_points[:,:2].reshape(-1,num_points,2) - finally_points[:,:2].reshape(num_points,-1,2)
        distance_array = np.linalg.norm(diff_array,axis=-1)

        if self.config_dic.is_points_sampling:
            start_ = 0
            end_ = 0
            reserved_point = []
            num_ = 0
            while start_ < num_points-1:
                search_end = start_ + int(num_points/2) if start_ + int(num_points/2) < num_points else num_points
                index_ = np.where(distance_array[start_,start_+1:search_end]<0.5)
                num_ += 1
                if index_[0].size ==0:
                    start_+=1
                    reserved_point.append(finally_points[start_][:3])
                    # points_dir[int(unique_sector[start_])] = [list(finally_points[start_][:2]) + [np.linalg.norm(finally_points[start_][:2])]]
                    continue
                # print('ffff',index_)
                end_ = index_[0][-1]+1
                min_theta = 2*pi
                min_index = -1
                for i in range(end_):
                    theta = clockwise_angle(finally_points[start_+i+1][:2]-finally_points[start_][:2],-finally_points[start_][:2])
                    if theta < min_theta:
                        min_theta = theta
                        min_index = i
                start_= start_+min_index+1
                reserved_point.append(finally_points[start_][:3])
            reserved_point = np.array(reserved_point,dtype=np.float32)
            reserved_point[:,2] = 0
            finally_points = reserved_point
            save_points = []
            for i in range(finally_points.shape[0]-1):
                save_points += list(points_sampling(finally_points[i:i+2,:3]))
            save_points += list(points_sampling(finally_points[[-1,0],:3]))
            if self.config_dic.is_save_to_pcd:
                pc = pcl.PointCloud()
                pc.from_array(np.array(save_points, dtype=np.float32))
                pcl.save(pc,os.path.join(self.result_path,'freespace/'+str(frame_id)+'.pcd'))
        else:
            if self.config_dic.is_save_to_pcd:
                pc = pcl.PointCloud()
                pc.from_array(np.array(finally_points[:,:3], dtype=np.float32))
                pcl.save(pc,os.path.join(self.result_path,'freespace/'+str(frame_id)+'.pcd'))

        return total_info
    
    def pipline(self,frame_id):
        perceptron_info = self.perceptron_in_sector(frame_id)
        framinfo= self.points_in_cylinder_grid_filter(frame_id,0.25,perceptron_info)
        return framinfo
    def start(self):
        success = 0
        total_info = []
        total_info_tmp = []
        print(len(self.local_data.percept_set))
        for i in tqdm(range(self.start_frame,len(self.local_data.percept_set)), ncols=80, desc='FreeSpaceDetection    ', bar_format='{desc}{n_fmt}/{total_fmt} {bar} {percentage:3.0f}%'):  
            # if i<3:
            #     continue
            framinfo = self.pipline(i)
            fram_list = [i,self.local_data.percept_set[i].header.stamp_sec]
            fram_list_tmp = [i,self.local_data.percept_set[i].header.stamp_sec]
            for j in framinfo.values():
                j.pop(2)
                fram_list_tmp+= j
                j.pop(2)
                fram_list+= j
            total_info.append(fram_list)
            total_info_tmp.append(fram_list_tmp) 
            success+=1
        with open(os.path.join(self.result_path,'freespace/'+'freespace.csv'), "w") as f:
            writer1 = csv.writer(f)          
            writer1.writerow(self.csv_head)
            writer1.writerows(total_info)
        with open(os.path.join(self.result_path,'freespace/'+'freespace_1.csv'), "w") as f:
            writer1 = csv.writer(f)          
            writer1.writerow(self.csv_head_tmp)
            writer1.writerows(total_info_tmp)
       
        
# if __name__ == '__main__':
#     import argparse			
#     parser = argparse.ArgumentParser()			
#     parser.add_argument('--result_path', type= str, help='the file path of result',default='/home/sti/DataCenter/share/SDK_Dev_Data/8mCamera/2021-08-14-15-37-56/result')	
#     parser.add_argument('--angular', type= int, help='the angular of the objective section in degree', default=120)
#     parser.add_argument('--num', type=int, help='the number of sectors', default= 200)
#     parser.add_argument('--min_width', type= int, help='the min width of the driving zone', default= 2)	
#     args = parser.parse_args()
#     print(args.result_path)		
#     import time
#     tm = time.time()
#     print('result_path:', args.result_path)
#     print('angular:', args.angular)
#     print('num:', args.num)
#     print('min_width:', args.min_width)
    
#     sect = (args.result_path, args.angular, args.num, args.min_width,0,True)
#     sect.start()
    # success = 0
    # failed =0
    # failed_list = []
    # total_info = []
    # for i in range(2500,len(sect.local_data.percept_set)):
    #     fram_list = [i,sect.local_data.percept_set[i].header.stamp_sec]
    #     t1 = time.time()
    #     framinfo = sect.pipline(i) 
    #     # print('total time every frame:', time.time()-t1)
    #     for j in framinfo.values():
    #         fram_list+= j[:2]
    #     total_info.append(fram_list)
    #     print(i)
    #     try:   
    #         success+=1
    #     except BaseException as err:
    #         print(err)
    #         failed += 1
    #         failed_list.append(i)
    #     sect.pbar.update()
    # with open('freespace.csv', "w") as f:
    #     writer1 = csv.writer(f)          
    #     writer1.writerow(sect.csv_head)
    #     writer1.writerows(total_info)
        
    # print('total_time:',time.time()-tm,'averager time:',(time.time()-tm)/success)
    # print('success:', success, 'failed:', failed, 'failed id:', failed_list)