#!/bin/bash

build(){
    echo "start build"
    target_dir='./psdet'
    python3 setup.py build_ext
    echo "build complete"
    
    echo "copy to ${target_dir}"

    rm -r ${target_dir}/*
    cp -rf ./build/lib.linux-x86_64-cpython-38/psdet/* ${target_dir}
    cp -rf ./build/lib.linux-x86_64-3.8/psdet/* ${target_dir}
    rm -r ./build
}

build $1
