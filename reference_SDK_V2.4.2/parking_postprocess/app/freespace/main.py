#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Author       : David Weng
# Copyright (c) 2021, RoboSense Corp.
# All rights reserved.


import os
import sys

root_path = os.path.dirname(os.path.realpath(__file__))
src_path = os.path.join(root_path, "src")
sys.path.append(src_path)
proto_path = os.path.join(root_path, "src/rs_proto")
sys.path.append(proto_path)

from roi2freespace import ROI2FreeSpace


def main():
    data_path = None

    if len(sys.argv) >= 2:
        data_path = sys.argv[1]

    if data_path is None:
        print("Input data path please")
        return
   


    get_extra_info = ROI2FreeSpace(data_path)
    get_extra_info.start()

if __name__ == "__main__":
    main()