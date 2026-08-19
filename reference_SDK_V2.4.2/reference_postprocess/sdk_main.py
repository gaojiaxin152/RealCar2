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
import profile
import yaml
import warnings

warnings.simplefilter('ignore', DeprecationWarning)
root_path = os.path.dirname(os.path.realpath(__file__))
sys.path.append(root_path)
proto_path = os.path.join(root_path, "rs_proto")
sys.path.append(proto_path)

from postprocess.reference import reference

task_path = None
data_path = None
calib_path = None
cuda_num = 0
if len(sys.argv) > 1:
    task_path = sys.argv[1]

with open(task_path, 'r') as f:
    config = yaml.safe_load(f)
    data_path = config["save_path"]
    calib_path = config["calibration_file"]

ref = reference.RoboSenseReference(
    "./config/reference_base.yaml", data_path, calib_path, cuda_num=cuda_num)
ref.start()