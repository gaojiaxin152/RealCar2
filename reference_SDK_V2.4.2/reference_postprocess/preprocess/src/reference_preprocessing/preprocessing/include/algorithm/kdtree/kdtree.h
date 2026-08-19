/*
 * @Description: 
 * @Version: 1.0
 * @Author: Lex Wang
 * @Date: 2020-07-23 10:10:35
 * @LastEditors: Lex Wang
 * @LastEditTime: 2020-07-24 11:31:13
 */ 

#ifndef KDTREE_H
#define KDTREE_H

// set dynamic link library
#if defined(_MSC_VER)
#define DLLExport __declspec(dllexport)
#else
#define DLLExport
#endif

// set c++
#ifdef __cplusplus
extern "C"
{
#endif

#include <stdio.h>

    struct DLLExport tree_node
    {
        size_t id;
        size_t split;
        tree_node *left, *right;
    };

    struct DLLExport tree_model
    {
        tree_node *root;
        const double *datas;
        const double *labels;
        size_t n_samples;
        size_t n_features;
        double p;
    };

    DLLExport void free_tree_memory(tree_node *root);
    DLLExport tree_model *build_kdtree(const double *datas, const double *labels,
                                       size_t rows, size_t cols, double p);
    DLLExport double *k_nearests_neighbor(const tree_model *model, const double *X_test,
                                         size_t len, size_t k, bool clf);
    DLLExport void find_k_nearests(const tree_model *model, const double *coor,
                                   size_t k, size_t *args, double *dists);

#ifdef __cplusplus
}
#endif

#endif
