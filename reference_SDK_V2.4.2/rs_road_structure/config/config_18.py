point_cloud_range = [-20, -20, -2, 20, 20, 2]
class_names = [
    'car', 'truck', 'construction_vehicle', 'bus', 'trailer', 'barrier',
    'motorcycle', 'bicycle', 'pedestrian', 'traffic_cone'
]
dataset_type = 'CustomRobosenseLocalMapDataset'
data_root = 'data/nuscenes/'
input_modality = dict(
    use_lidar=False,
    use_camera=True,
    use_radar=False,
    use_map=False,
    use_external=True)
file_client_args = dict(backend='disk')
train_pipeline = [
    dict(type='RSLoadMultiViewImageFromFiles', to_float32=True),
    dict(
        type='CustomLoadMultiViewIntensityImageFromFiles',
        to_float32=True,
        color_type='grayscale'),
    dict(type='RobosenseColorTransform', level=3, prob=0.5),
    dict(
        type='RobosenseRandomBlurry',
        region_size=(300, 300),
        max_blur_amount=6),
    dict(type='RobosenseRandomFlip'),
    dict(type='RobosenseRandomRotate'),
    dict(
        type='RobosenseRandomScaling',
        scale_range=[0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1],
        prob=1),
    dict(type='PhotoMetricDistortionMultiViewImage'),
    dict(
        type='NormalizeMultiviewImage',
        mean=[0.40207306, 0.44368961, 0.46347808],
        std=[0.13934902, 0.11162751, 0.1124453],
        to_rgb=True),
    dict(
        type='NormalizeMultiviewIntensityImage',
        mean=[123.675],
        std=[58.395],
        normalization=True,
        standardization=False),
    dict(type='CustomMergeIntensity'),
    dict(type='RandomScaleImageMultiViewImage', scales=[1]),
    dict(
        type='DefaultFormatBundle3D',
        class_names=[
            'car', 'truck', 'construction_vehicle', 'bus', 'trailer',
            'barrier', 'motorcycle', 'bicycle', 'pedestrian', 'traffic_cone'
        ]),
    dict(type='CustomCollect3D', keys=['img'])
]
test_pipeline = [
    dict(type='RSLoadMultiViewImageFromFiles', to_float32=True),
    dict(
        type='CustomLoadMultiViewIntensityImageFromFiles',
        to_float32=True,
        color_type='grayscale'),
    dict(
        type='NormalizeMultiviewImage',
        mean=[0.40207306, 0.44368961, 0.46347808],
        std=[0.13934902, 0.11162751, 0.1124453],
        to_rgb=True),
    dict(
        type='NormalizeMultiviewIntensityImage',
        mean=[123.675],
        std=[58.395],
        normalization=True,
        standardization=False),
    dict(type='CustomMergeIntensity'),
    dict(type='RandomScaleImageMultiViewImage', scales=[1]),
    dict(
        type='DefaultFormatBundle3D',
        class_names=[
            'car', 'truck', 'construction_vehicle', 'bus', 'trailer',
            'barrier', 'motorcycle', 'bicycle', 'pedestrian', 'traffic_cone'
        ]),
    dict(type='CustomCollect3D', keys=['img'])
]
eval_pipeline = [
    dict(
        type='LoadPointsFromFile',
        coord_type='LIDAR',
        load_dim=5,
        use_dim=5,
        file_client_args=dict(backend='disk')),
    dict(
        type='LoadPointsFromMultiSweeps',
        sweeps_num=10,
        file_client_args=dict(backend='disk')),
    dict(
        type='DefaultFormatBundle3D',
        class_names=[
            'car', 'truck', 'trailer', 'bus', 'construction_vehicle',
            'bicycle', 'motorcycle', 'pedestrian', 'traffic_cone', 'barrier'
        ],
        with_label=False),
    dict(type='Collect3D', keys=['points'])
]
data = dict(
    samples_per_gpu=8,
    workers_per_gpu=8,
    train=dict(
        type='CustomRobosenseLocalMapDataset',
        data_root='/media/sti/data/maptr_data/训练集',
        ann_file='data/nuscenes/nuscenes_infos_train.pkl',
        pipeline=[
            dict(type='RSLoadMultiViewImageFromFiles', to_float32=True),
            dict(
                type='CustomLoadMultiViewIntensityImageFromFiles',
                to_float32=True,
                color_type='grayscale'),
            dict(type='RobosenseColorTransform', level=3, prob=0.5),
            dict(
                type='RobosenseRandomBlurry',
                region_size=(300, 300),
                max_blur_amount=6),
            dict(type='RobosenseRandomFlip'),
            dict(type='RobosenseRandomRotate'),
            dict(
                type='RobosenseRandomScaling',
                scale_range=[0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1],
                prob=1),
            dict(type='PhotoMetricDistortionMultiViewImage'),
            dict(
                type='NormalizeMultiviewImage',
                mean=[0.40207306, 0.44368961, 0.46347808],
                std=[0.13934902, 0.11162751, 0.1124453],
                to_rgb=True),
            dict(
                type='NormalizeMultiviewIntensityImage',
                mean=[123.675],
                std=[58.395],
                normalization=True,
                standardization=False),
            dict(type='CustomMergeIntensity'),
            dict(type='RandomScaleImageMultiViewImage', scales=[1]),
            dict(
                type='DefaultFormatBundle3D',
                class_names=[
                    'car', 'truck', 'construction_vehicle', 'bus', 'trailer',
                    'barrier', 'motorcycle', 'bicycle', 'pedestrian',
                    'traffic_cone'
                ]),
            dict(type='CustomCollect3D', keys=['img'])
        ],
        classes=[
            'car', 'truck', 'trailer', 'bus', 'construction_vehicle',
            'bicycle', 'motorcycle', 'pedestrian', 'traffic_cone', 'barrier'
        ],
        modality=dict(
            use_lidar=True,
            use_camera=False,
            use_radar=False,
            use_map=False,
            use_external=False),
        test_mode=False,
        box_type_3d='LiDAR',
        pre_load_data=False,
        version='train',
        bev_size=(100, 100),
        pc_range=[-20, -20, -2, 20, 20, 2],
        fixed_ptsnum_per_line=20,
        eval_use_same_gt_sample_num_flag=True,
        padding_value=-10000,
        map_classes=[
            'divider_single_solid', 'divider_single_dashed',
            'divider_boundary', 'divider_fish_bone', 'divider_stop_line',
            'region_ped_crossing', 'region_grid', 'region_diversion',
            'region_trun', 'arrow_straight', 'arrow_left', 'arrow_right',
            'arrow_straight_left', 'arrow_straight_right', 'arrow_back_left',
            'arrow_other', 'arrow_diamond', 'arrow_triangle'
        ],
        label_dict=dict(
            divider_single_solid=0,
            divider_single_dashed=1,
            divider_boundary=2,
            divider_fish_bone=3,
            divider_stop_line=4,
            region_ped_crossing=5,
            region_grid=6,
            region_diversion=7,
            region_trun=8,
            arrow_straight=9,
            arrow_left=10,
            arrow_right=11,
            arrow_straight_left=12,
            arrow_straight_right=13,
            arrow_back_left=14,
            arrow_other=15,
            arrow_diamond=16,
            arrow_triangle=17),
        aux_seg=dict(
            use_aux_seg=True,
            bev_seg=True,
            pv_seg=False,
            seg_classes=1,
            img_feat_down_sample=8,
            num_feature_levels=1,
            feat_down_sample=32,
            pv_thickness=1)),
    val=dict(
        type='CustomRobosenseLocalMapDataset',
        ann_file='data/nuscenes/nuscenes_infos_val.pkl',
        pipeline=[
            dict(type='RSLoadMultiViewImageFromFiles', to_float32=True),
            dict(
                type='CustomLoadPointsFromFile',
                coord_type='LIDAR',
                load_dim=4,
                use_dim=4,
                reduce_beams=128),
            dict(
                type='CustomLoadPointsFromMultiSweeps',
                sweeps_num=9,
                load_dim=4,
                use_dim=4,
                reduce_beams=128,
                pad_empty_sweeps=True,
                remove_close=True),
            dict(
                type='CustomPointsRangeFilter',
                point_cloud_range=[-20, -20, -2, 20, 20, 2]),
            dict(type='RobosenseColorTransform', level=3, prob=0.5),
            dict(
                type='RobosenseRandomBlurry',
                region_size=(300, 300),
                max_blur_amount=6),
            dict(type='RobosenseRandomFlip'),
            dict(type='RobosenseRandomRotate'),
            dict(
                type='RobosenseRandomScaling',
                scale_range=[0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1],
                prob=0.5),
            dict(type='PhotoMetricDistortionMultiViewImage'),
            dict(
                type='NormalizeMultiviewImage',
                mean=[0.40207306, 0.44368961, 0.46347808],
                std=[0.13934902, 0.11162751, 0.1124453],
                to_rgb=True),
            dict(type='RandomScaleImageMultiViewImage', scales=[1]),
            dict(
                type='CustomPointToMultiViewDepth',
                downsample=1,
                grid_config=dict(
                    x=[-30.0, -30.0, 0.15],
                    y=[-15.0, -15.0, 0.15],
                    z=[-10, 10, 20],
                    depth=[1.0, 35.0, 0.5])),
            dict(type='PadMultiViewImageDepth', size_divisor=32),
            dict(
                type='DefaultFormatBundle3D',
                class_names=[
                    'car', 'truck', 'construction_vehicle', 'bus', 'trailer',
                    'barrier', 'motorcycle', 'bicycle', 'pedestrian',
                    'traffic_cone'
                ]),
            dict(type='CustomCollect3D', keys=['img', 'points', 'gt_depth'])
        ],
        classes=[
            'car', 'truck', 'trailer', 'bus', 'construction_vehicle',
            'bicycle', 'motorcycle', 'pedestrian', 'traffic_cone', 'barrier'
        ],
        modality=dict(
            use_lidar=True,
            use_camera=False,
            use_radar=False,
            use_map=False,
            use_external=False),
        test_mode=True,
        box_type_3d='LiDAR',
        version='test',
        pre_load_data=False,
        data_root='/media/sti/data/maptr_data/训练集',
        bev_size=(100, 100),
        pc_range=[-20, -20, -2, 20, 20, 2],
        fixed_ptsnum_per_line=20,
        eval_use_same_gt_sample_num_flag=True,
        padding_value=-10000,
        map_classes=[
            'divider_single_solid', 'divider_single_dashed',
            'divider_boundary', 'divider_fish_bone', 'divider_stop_line',
            'region_ped_crossing', 'region_grid', 'region_diversion',
            'region_trun', 'arrow_straight', 'arrow_left', 'arrow_right',
            'arrow_straight_left', 'arrow_straight_right', 'arrow_back_left',
            'arrow_other', 'arrow_diamond', 'arrow_triangle'
        ],
        label_dict=dict(
            divider_single_solid=0,
            divider_single_dashed=1,
            divider_boundary=2,
            divider_fish_bone=3,
            divider_stop_line=4,
            region_ped_crossing=5,
            region_grid=6,
            region_diversion=7,
            region_trun=8,
            arrow_straight=9,
            arrow_left=10,
            arrow_right=11,
            arrow_straight_left=12,
            arrow_straight_right=13,
            arrow_back_left=14,
            arrow_other=15,
            arrow_diamond=16,
            arrow_triangle=17),
        aux_seg=dict(
            use_aux_seg=True,
            bev_seg=True,
            pv_seg=False,
            seg_classes=1,
            img_feat_down_sample=8,
            num_feature_levels=1,
            feat_down_sample=32,
            pv_thickness=1)),
    test=dict(
        type='CustomRobosenseLocalMapDataset',
        data_root='/media/sti/data/maptr_data/训练集',
        ann_file='data/nuscenes/nuscenes_infos_val.pkl',
        pipeline=[
            dict(type='RSLoadMultiViewImageFromFiles', to_float32=True),
            dict(
                type='CustomLoadMultiViewIntensityImageFromFiles',
                to_float32=True,
                color_type='grayscale'),
            dict(
                type='NormalizeMultiviewImage',
                mean=[0.40207306, 0.44368961, 0.46347808],
                std=[0.13934902, 0.11162751, 0.1124453],
                to_rgb=True),
            dict(
                type='NormalizeMultiviewIntensityImage',
                mean=[123.675],
                std=[58.395],
                normalization=True,
                standardization=False),
            dict(type='CustomMergeIntensity'),
            dict(type='RandomScaleImageMultiViewImage', scales=[1]),
            dict(
                type='DefaultFormatBundle3D',
                class_names=[
                    'car', 'truck', 'construction_vehicle', 'bus', 'trailer',
                    'barrier', 'motorcycle', 'bicycle', 'pedestrian',
                    'traffic_cone'
                ]),
            dict(type='CustomCollect3D', keys=['img'])
        ],
        classes=[
            'car', 'truck', 'trailer', 'bus', 'construction_vehicle',
            'bicycle', 'motorcycle', 'pedestrian', 'traffic_cone', 'barrier'
        ],
        modality=dict(
            use_lidar=True,
            use_camera=False,
            use_radar=False,
            use_map=False,
            use_external=False),
        test_mode=True,
        box_type_3d='LiDAR',
        version='test',
        bev_size=(100, 100),
        pc_range=[-20, -20, -2, 20, 20, 2],
        fixed_ptsnum_per_line=20,
        eval_use_same_gt_sample_num_flag=True,
        padding_value=-10000,
        map_classes=[
            'divider_single_solid', 'divider_single_dashed',
            'divider_boundary', 'divider_fish_bone', 'divider_stop_line',
            'region_ped_crossing', 'region_grid', 'region_diversion',
            'region_trun', 'arrow_straight', 'arrow_left', 'arrow_right',
            'arrow_straight_left', 'arrow_straight_right', 'arrow_back_left',
            'arrow_other', 'arrow_diamond', 'arrow_triangle'
        ],
        label_dict=dict(
            divider_single_solid=0,
            divider_single_dashed=1,
            divider_boundary=2,
            divider_fish_bone=3,
            divider_stop_line=4,
            region_ped_crossing=5,
            region_grid=6,
            region_diversion=7,
            region_trun=8,
            arrow_straight=9,
            arrow_left=10,
            arrow_right=11,
            arrow_straight_left=12,
            arrow_straight_right=13,
            arrow_back_left=14,
            arrow_other=15,
            arrow_diamond=16,
            arrow_triangle=17),
        aux_seg=dict(
            use_aux_seg=True,
            bev_seg=True,
            pv_seg=False,
            seg_classes=1,
            img_feat_down_sample=8,
            num_feature_levels=1,
            feat_down_sample=32,
            pv_thickness=1)),
    shuffler_sampler=dict(type='DistributedGroupSampler'),
    nonshuffler_sampler=dict(type='DistributedSampler'))
evaluation = dict(
    interval=5000000,
    pipeline=[
        dict(type='RSLoadMultiViewImageFromFiles', to_float32=True),
        dict(
            type='CustomLoadPointsFromFile',
            coord_type='LIDAR',
            load_dim=4,
            use_dim=4,
            reduce_beams=128),
        dict(
            type='CustomLoadPointsFromMultiSweeps',
            sweeps_num=9,
            load_dim=4,
            use_dim=4,
            reduce_beams=128,
            pad_empty_sweeps=True,
            remove_close=True),
        dict(
            type='CustomPointsRangeFilter',
            point_cloud_range=[-20, -20, -2, 20, 20, 2]),
        dict(type='RobosenseColorTransform', level=3, prob=0.5),
        dict(
            type='RobosenseRandomBlurry',
            region_size=(300, 300),
            max_blur_amount=6),
        dict(type='RobosenseRandomFlip'),
        dict(type='RobosenseRandomRotate'),
        dict(
            type='RobosenseRandomScaling',
            scale_range=[0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1],
            prob=0.5),
        dict(type='PhotoMetricDistortionMultiViewImage'),
        dict(
            type='NormalizeMultiviewImage',
            mean=[0.40207306, 0.44368961, 0.46347808],
            std=[0.13934902, 0.11162751, 0.1124453],
            to_rgb=True),
        dict(type='RandomScaleImageMultiViewImage', scales=[1]),
        dict(
            type='CustomPointToMultiViewDepth',
            downsample=1,
            grid_config=dict(
                x=[-30.0, -30.0, 0.15],
                y=[-15.0, -15.0, 0.15],
                z=[-10, 10, 20],
                depth=[1.0, 35.0, 0.5])),
        dict(type='PadMultiViewImageDepth', size_divisor=32),
        dict(
            type='DefaultFormatBundle3D',
            class_names=[
                'car', 'truck', 'construction_vehicle', 'bus', 'trailer',
                'barrier', 'motorcycle', 'bicycle', 'pedestrian',
                'traffic_cone'
            ]),
        dict(type='CustomCollect3D', keys=['img', 'points', 'gt_depth'])
    ])
checkpoint_config = dict(interval=1, max_keep_ckpts=1)
log_config = dict(
    interval=5,
    hooks=[dict(type='TextLoggerHook'),
           dict(type='TensorboardLoggerHook')])
dist_params = dict(backend='nccl')
log_level = 'INFO'
work_dir = './work_dirs/maptrv3_robosense_r50_24ep_with_bbox'
load_from = None
resume_from = '/media/sti/work/Ives.zhang/workspace/hd_map/MapQR/work_dirs/maptrv3_robosense_r50_24ep_with_bbox/epoch_39.pth'
workflow = [('train', 1)]
plugin = True
plugin_dir = 'projects/mmdet3d_plugin/'
voxel_size = [0.2, 0.2, 0.1]
dbound = [1.0, 35.0, 0.5]
grid_config = dict(
    x=[-30.0, -30.0, 0.15],
    y=[-15.0, -15.0, 0.15],
    z=[-10, 10, 20],
    depth=[1.0, 35.0, 0.5])
map_classes = [
    'divider_single_solid', 'divider_single_dashed', 'divider_boundary',
    'divider_fish_bone', 'divider_stop_line', 'region_ped_crossing',
    'region_grid', 'region_diversion', 'region_trun', 'arrow_straight',
    'arrow_left', 'arrow_right', 'arrow_straight_left', 'arrow_straight_right',
    'arrow_back_left', 'arrow_other', 'arrow_diamond', 'arrow_triangle'
]
label_dict = dict(
    divider_single_solid=0,
    divider_single_dashed=1,
    divider_boundary=2,
    divider_fish_bone=3,
    divider_stop_line=4,
    region_ped_crossing=5,
    region_grid=6,
    region_diversion=7,
    region_trun=8,
    arrow_straight=9,
    arrow_left=10,
    arrow_right=11,
    arrow_straight_left=12,
    arrow_straight_right=13,
    arrow_back_left=14,
    arrow_other=15,
    arrow_diamond=16,
    arrow_triangle=17)
object_query_num = 100
one_to_many_num = 1
num_vec = 100
fixed_ptsnum_per_gt_line = 20
fixed_ptsnum_per_pred_line = 20
eval_use_same_gt_sample_num_flag = True
num_map_classes = 18
rotation_ratio = 0.5
_dim_ = 256
_pos_dim_ = 128
_ffn_dim_ = 512
_num_points_in_pillar_ = 8
queue_length = 1
image_size_h = 800
image_size_w = 800
map_config = dict(
    resolution=0.05, sub_map_size=800, map_range=[-20, -20, -2, 20, 20, 2])
img_norm_cfg = dict(
    mean=[0.40207306, 0.44368961, 0.46347808],
    std=[0.13934902, 0.11162751, 0.1124453],
    to_rgb=True)
depth_img_norm_cfg = dict(
    mean=[123.675], std=[58.395], normalization=True, standardization=False)
intensity_img_norm_cfg = dict(
    mean=[123.675], std=[58.395], normalization=True, standardization=False)
bev_h_ = 100
bev_w_ = 100
_num_levels_ = 1
downsample_rate = 8
feature_map_h_ = 100
feature_map_w_ = 100
aux_seg_cfg = dict(
    use_aux_seg=True,
    bev_seg=True,
    pv_seg=False,
    seg_classes=1,
    img_feat_down_sample=8,
    num_feature_levels=1,
    feat_down_sample=32,
    pv_thickness=1)
model = dict(
    type='MapTRv2',
    use_grid_mask=False,
    video_test_mode=False,
    modality='vision',
    pretrained=dict(img='ckpts/resnet18-f37072fd.pth', lidar=''),
    img_backbone=dict(
        type='ResNet',
        in_channels=4,
        depth=18,
        num_stages=4,
        out_indices=(1, 2, 3),
        norm_cfg=dict(type='BN', requires_grad=True),
        norm_eval=True,
        style='pytorch'),
    img_neck=dict(
        type='MapTRV3FPN',
        in_channels=[128, 256, 512],
        out_channels=256,
        start_level=0,
        output_layer=0,
        add_extra_convs='on_output',
        num_outs=1,
        relu_before_extra_convs=True),
    pts_bbox_head=dict(
        type='MapTRv3Head',
        bev_h=100,
        bev_w=100,
        num_feature_levels=1,
        num_query=900,
        num_vec_one2one=100,
        num_vec_one2many=100,
        k_one2many=1,
        num_pts_per_vec=20,
        num_pts_per_gt_vec=20,
        dir_interval=1,
        query_embed_type='instance',
        transform_method='minmax',
        gt_shift_pts_pattern='v2',
        num_classes=18,
        in_channels=256,
        sync_cls_avg_factor=True,
        with_box_refine=True,
        as_two_stage=False,
        code_size=2,
        code_weights=[1.0, 1.0, 1.0, 1.0],
        aux_seg=dict(
            use_aux_seg=True,
            bev_seg=True,
            pv_seg=False,
            seg_classes=1,
            img_feat_down_sample=8,
            num_feature_levels=1,
            feat_down_sample=32,
            pv_thickness=1),
        transformer=dict(
            type='MapTRV3PerceptionTransformer',
            embed_dims=256,
            num_feature_levels=1,
            modality='vision',
            fuser=dict(
                type='ConvFuser', in_channels=[256, 256], out_channels=256),
            view_fusion=dict(
                type='view_fusion',
                fv_size=[100, 100],
                bv_size=[100, 100],
                n_views=1),
            encoder=dict(
                type='DeformableDetrEncoder',
                num_layers=3,
                d_model=256,
                dim_feedforward=512,
                dropout=0.1,
                activation='relu',
                num_feature_levels=1,
                num_heads=8,
                enc_n_points=4),
            decoder=dict(
                type='MapTRDecoder',
                num_layers=3,
                return_intermediate=True,
                query_pos_embedding='instance',
                num_pts_per_vec=20,
                transformerlayers=dict(
                    type='DetrTransformerDecoderLayer',
                    attn_cfgs=[
                        dict(
                            type='MultiheadAttention',
                            embed_dims=256,
                            num_heads=8,
                            dropout=0.1),
                        dict(
                            type='InstancePointAttention',
                            embed_dims=256,
                            num_levels=1,
                            num_pts_per_vec=20)
                    ],
                    feedforward_channels=512,
                    ffn_dropout=0.1,
                    operation_order=('self_attn', 'norm', 'cross_attn', 'norm',
                                     'ffn', 'norm')))),
        bbox_coder=dict(
            type='MapTRNMSFreeCoder',
            post_center_range=[-30, -30, -30, -30, 30, 30, 30, 30],
            pc_range=[-20, -20, -2, 20, 20, 2],
            max_num=100,
            voxel_size=[0.2, 0.2, 0.1],
            num_classes=18),
        positional_encoding=dict(
            type='LearnedPositionalEncoding',
            num_feats=128,
            row_num_embed=100,
            col_num_embed=100),
        loss_cls=dict(
            type='FocalLoss',
            use_sigmoid=True,
            gamma=2.0,
            alpha=0.25,
            loss_weight=4.0),
        loss_bbox=dict(type='L1Loss', loss_weight=0.0),
        loss_iou=dict(type='GIoULoss', loss_weight=0.0),
        loss_pts=dict(
            type='PtsL1LossClassWeight',
            loss_weight=5.0,
            class_weight=[
                1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1
            ]),
        loss_dir=dict(type='PtsDirCosLoss', loss_weight=0),
        loss_seg=dict(type='SimpleLoss', pos_weight=4.0, loss_weight=1.0),
        loss_pv_seg=dict(type='SimpleLoss', pos_weight=1.0, loss_weight=2.0)),
    train_cfg=dict(
        pts=dict(
            grid_size=[512, 512, 1],
            voxel_size=[0.2, 0.2, 0.1],
            point_cloud_range=[-20, -20, -2, 20, 20, 2],
            out_size_factor=4,
            assigner=dict(
                type='MapTRAssigner',
                cls_cost=dict(type='FocalLossCost', weight=4.0),
                reg_cost=dict(
                    type='BBoxL1Cost', weight=0.0, box_format='xywh'),
                iou_cost=dict(type='IoUCost', iou_mode='giou', weight=0.0),
                pts_cost=dict(type='OrderedPtsL1Cost', weight=5),
                pc_range=[-20, -20, -2, 20, 20, 2]))),
    test_cfg=dict(
        pts=dict(
            grid_size=[512, 512, 1],
            voxel_size=[0.2, 0.2, 0.1],
            point_cloud_range=[-20, -20, -2, 20, 20, 2],
            out_size_factor=4,
            assigner=dict(
                type='MapTRAssigner',
                cls_cost=dict(type='FocalLossCost', weight=4.0),
                reg_cost=dict(
                    type='BBoxL1Cost', weight=0.0, box_format='xywh'),
                iou_cost=dict(type='IoUCost', iou_mode='giou', weight=0.0),
                pts_cost=dict(type='OrderedPtsL1Cost', weight=5),
                pc_range=[-20, -20, -2, 20, 20, 2]))))
data_path = '/media/sti/data/maptr_data/训练集'
reduce_beams = 128
load_dim = 4
use_dim = 4
val_pipeline = [
    dict(type='RSLoadMultiViewImageFromFiles', to_float32=True),
    dict(
        type='CustomLoadPointsFromFile',
        coord_type='LIDAR',
        load_dim=4,
        use_dim=4,
        reduce_beams=128),
    dict(
        type='CustomLoadPointsFromMultiSweeps',
        sweeps_num=9,
        load_dim=4,
        use_dim=4,
        reduce_beams=128,
        pad_empty_sweeps=True,
        remove_close=True),
    dict(
        type='CustomPointsRangeFilter',
        point_cloud_range=[-20, -20, -2, 20, 20, 2]),
    dict(type='RobosenseColorTransform', level=3, prob=0.5),
    dict(
        type='RobosenseRandomBlurry',
        region_size=(300, 300),
        max_blur_amount=6),
    dict(type='RobosenseRandomFlip'),
    dict(type='RobosenseRandomRotate'),
    dict(
        type='RobosenseRandomScaling',
        scale_range=[0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1],
        prob=0.5),
    dict(type='PhotoMetricDistortionMultiViewImage'),
    dict(
        type='NormalizeMultiviewImage',
        mean=[0.40207306, 0.44368961, 0.46347808],
        std=[0.13934902, 0.11162751, 0.1124453],
        to_rgb=True),
    dict(type='RandomScaleImageMultiViewImage', scales=[1]),
    dict(
        type='CustomPointToMultiViewDepth',
        downsample=1,
        grid_config=dict(
            x=[-30.0, -30.0, 0.15],
            y=[-15.0, -15.0, 0.15],
            z=[-10, 10, 20],
            depth=[1.0, 35.0, 0.5])),
    dict(type='PadMultiViewImageDepth', size_divisor=32),
    dict(
        type='DefaultFormatBundle3D',
        class_names=[
            'car', 'truck', 'construction_vehicle', 'bus', 'trailer',
            'barrier', 'motorcycle', 'bicycle', 'pedestrian', 'traffic_cone'
        ]),
    dict(type='CustomCollect3D', keys=['img', 'points', 'gt_depth'])
]
optimizer = dict(
    type='AdamW',
    lr=0.0001,
    paramwise_cfg=dict(custom_keys=dict(img_backbone=dict(lr_mult=0.1))),
    weight_decay=0.01)
optimizer_config = dict(grad_clip=dict(max_norm=100, norm_type=2))
lr_config = dict(
    policy='CosineAnnealing',
    warmup='linear',
    warmup_iters=500,
    warmup_ratio=0.3333333333333333,
    min_lr_ratio=0.001)
total_epochs = 60
runner = dict(type='EpochBasedRunner', max_epochs=60)
gpu_ids = range(0, 1)
