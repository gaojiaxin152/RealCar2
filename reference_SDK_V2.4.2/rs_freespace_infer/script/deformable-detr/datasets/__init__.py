# ------------------------------------------------------------------------
# Deformable DETR
# Copyright (c) 2020 SenseTime. All Rights Reserved.
# Licensed under the Apache License, Version 2.0 [see LICENSE for details]
# ------------------------------------------------------------------------
# Modified from DETR (https://github.com/facebookresearch/detr)
# Copyright (c) Facebook, Inc. and its affiliates. All Rights Reserved
# ------------------------------------------------------------------------

import torch.utils.data

from .svfs import build as build_svfs


def build_dataset(image_set, args):
    if args.dataset_file == 'svfs':
        return build_svfs(image_set, args)
    raise ValueError(f'dataset {args.dataset_file} not supported')
