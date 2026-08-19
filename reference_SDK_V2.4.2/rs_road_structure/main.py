import shutup
shutup.please()

import sys
import yaml
import os
os.environ["OPENCV_IO_MAX_IMAGE_PIXELS"] = pow(2, 40).__str__()

from tools.rs_postprocess.robosense_postprocess import RobosensePostprocessMain
from tools.rs_postprocess.robosense_global_2_local import RobosenseGlobal2LocalMain
sys.dont_write_bytecode=True

RED = '\033[91m'
GREEN = '\033[92m'
RESET = '\033[0m'  # 重置颜色到默认


if __name__ == "__main__":
    assert len(sys.argv)==3,print("--task_file and --sub_bev_file is necessary !")
    task_file_path = sys.argv[1]
    sub_bev_path=sys.argv[2]

    if os.path.isfile(task_file_path):
        print(f"{GREEN}Task file is : {task_file_path}.{RESET}")
    else:
        print(f"{RED}Error task file path : {task_file_path}.{RESET}")

    print(f"{GREEN}Sub bev path is : {sub_bev_path} ! {RESET}")

    with open(task_file_path, 'r') as file:
        data = yaml.safe_load(file)

    try:
        data_dict=dict(
            parser_path = data['parser_path'],
            save_path = data['save_path'],
            calibration_file = data['calibration_file'],
        )
    except Exception as e:
    # 捕获异常并处理
        print(f"{RED}Task file format error !.{RESET}")


    #load yaml
    yaml_file_path = './config/user_config.yaml'

    # 读取和解析 YAML 文件
    with open(yaml_file_path, 'r') as file:
        config = yaml.safe_load(file)

    model_path = config.get('model_path')
    config_path = config.get('config_path')
    sub_map_size = config.get('sub_map_size')
    start_pose = config.get('start_pose')
    end_pose = config.get('end_pose')
    step_pose = config.get('step_pose')
    local_map_range = config.get('local_map_range')
    debug=config.get('debug')
    save_path=data_dict["save_path"]

    print(f"{GREEN}--------------------Start Map Infer----------------{RESET}")


    map_config=dict(
        sub_map_size=sub_map_size,
        sub_bev_path=sub_bev_path
    )
    RobosensePostprocessMain(save_path,config_path,model_path,map_config,debug)

    print(f"{GREEN}-----------------Map Infer Successfully------------{RESET}")



    print(f"{GREEN}-----------------Start Creat Local Map-------------{RESET}")

    RobosenseGlobal2LocalMain(save_path,local_map_range,map_config,start_pose,end_pose,step_pose)
    
    print(f"{GREEN}-------------Creat Local Map Successfully----------{RESET}")


    



    