#!/bin/bash

build(){

    echo "start build"
    target_dir='./models'
    python3 setup.py build_ext
    echo "build complete"
    
    echo "copy to ${target_dir}"
    find ${target_dir} -mindepth 1 -maxdepth 1 ! -name 'ops' ! -name '__init__.py' -exec rm -r {} +
    cp -rf ./build/lib.linux-x86_64-cpython-38/models/* ${target_dir}
    cp -rf ./build/lib.linux-x86_64-3.8/models/* ${target_dir}
    rm -r ./build
}

build $1