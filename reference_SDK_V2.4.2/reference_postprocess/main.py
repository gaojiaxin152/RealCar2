#!/usr/bin/python3
# -*- coding: utf-8 -*-
# import sys
# sys.path.append('./catkin_ws/src/percept_to_bin/proto')
# sys.path.append('./catkin_ws/devel/lib/python2.7/dist-packages')
# sys.path.append('./postprocess')

# import postprocess
# from postprocess import offline_perception

# origin_dir = '/mnt/sdb1/testdata/20190709170535'
# output_path = '/mnt/sdb1/testdata/20190709170535/ref_result.bin'  

# offline_perception.process(origin_dir, output_path, '/mnt/software/offline-perception/config/reference_config.yaml')

import sys
import os
import warnings
warnings.simplefilter('ignore', DeprecationWarning)
root_path = os.path.dirname(os.path.realpath(__file__))
sys.path.append(root_path)
proto_path = os.path.join(root_path, "rs_proto")
sys.path.append(proto_path)

from postprocess.reference import reference

data_path = None
calib_path = None
cuda_num = 0
if len(sys.argv) > 1:
    data_path = sys.argv[1]
if len(sys.argv) >2:
    calib_path = sys.argv[2]
if len(sys.argv) >3:
    cuda_num = int(sys.argv[3])

ref = reference.RoboSenseReference(
    "./config/reference_base.yaml", data_path, calib_path, cuda_num=cuda_num)
ref.start()
