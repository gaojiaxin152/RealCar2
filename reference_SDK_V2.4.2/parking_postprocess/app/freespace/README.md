# 泊车freespace检测模块

   * [真值额外信息模块](#真值额外信息模块)
      * [项目说明](#项目说明)
         * [简介](#简介)
         * [环境说明](#环境说明)
      * [运行和环境配置](#运行和环境配置)
      * [评测结果说明](#评测结果说明)


## 项目说明

### 简介
泊车freesapce检测模块

### 环境说明
系统版本：Ubuntu18.04 LTS

Python版本：3.6.x

Protoc版本：3.3.0


## 运行和环境配置


+ proto 源码编译(仅首次运行时需要)

  ```
  cd src/rs_proto
  ./protoc.sh
  ```

+ 运行
  ```
  python3 main.py <数据路径(result)> 
  ```

+ 数据路径参数为必填参数，数据应该为reference的运行结果


## 结果说明

result下的parking_freespace_pcd文件

每个pcd文件保存了三维点，z值同一为0

