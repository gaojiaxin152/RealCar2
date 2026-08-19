import torch
import os
import glob
import time
import tqdm
from torch.nn.utils import clip_grad_norm_


def train_one_epoch(model, optimizer, train_loader, model_func, lr_scheduler, accumulated_iter, optim_cfg,
                    rank, tbar, total_it_each_epoch, dataloader_iter, tb_log=None, leave_pbar=False):
    # 如果每个epoch的迭代次数等于数据加载器的长度，则重新创建数据加载器的迭代器
    if total_it_each_epoch == len(train_loader):
        dataloader_iter = iter(train_loader)

    # 如果是主进程（rank == 0），创建一个进度条
    if rank == 0:
        pbar = tqdm.tqdm(total=total_it_each_epoch, leave=leave_pbar, desc='train', dynamic_ncols=True)

    # 遍历每个迭代
    for cur_it in range(total_it_each_epoch):
        try:
            batch = next(dataloader_iter)       
        except StopIteration:
            # 如果迭代器结束，重新创建迭代器并获取下一个批次
            dataloader_iter = iter(train_loader)
            batch = next(dataloader_iter)
            print('new iters')

        # 尝试获取当前的学习率
        try:
            cur_lr = float(optimizer.lr)
        except:
            cur_lr = optimizer.param_groups[0]['lr']

        # 如果有TensorBoard日志，记录当前的学习率
        if tb_log is not None:
            tb_log.add_scalar('learning_rate', cur_lr, accumulated_iter)

        # 设置模型为训练模式
        model.train()
        # 重置优化器的梯度
        optimizer.zero_grad()

        # 调用模型功能函数，计算损失和其他统计信息
        # 开始时间
        # start_time = time.time()
        
        loss, tb_dict, disp_dict = model_func(model, batch)
        
        # 结束时间
        # end_time = time.time()
        # print(f"计算loss运行时间: {end_time - start_time} 秒")
        # 反向传播计算梯度
        loss.backward()
        # 如果配置了梯度裁剪，执行梯度裁剪
        if optim_cfg.get('grad_norm_clip', None):
            clip_grad_norm_(model.parameters(), optim_cfg.grad_norm_clip)
        # 执行一步优化（参数更新）
        optimizer.step()

        # 更新学习率调度器
        lr_scheduler.step(accumulated_iter)

        # 更新累计迭代次数
        accumulated_iter += 1
        # 更新显示字典，包括损失和学习率
        disp_dict.update({'loss': loss.item(), 'lr': cur_lr})

        # 如果是主进程，更新进度条并记录日志
        if rank == 0:
            pbar.update()
            pbar.set_postfix(dict(total_it=accumulated_iter))
            tbar.set_postfix(disp_dict)
            tbar.refresh()

            # 如果有TensorBoard日志，记录训练损失和学习率
            if tb_log is not None:
                tb_log.add_scalar('train_loss', loss, accumulated_iter)
                tb_log.add_scalar('learning_rate', cur_lr, accumulated_iter)
                # 记录其他TensorBoard统计信息
                for key, val in tb_dict.items():
                    tb_log.add_scalar('train_' + key, val, accumulated_iter)

    # 如果是主进程，关闭进度条
    if rank == 0:
        pbar.close()
    # 返回更新后的累计迭代次数
    return accumulated_iter



def train_model(model, optimizer, train_loader, model_func, lr_scheduler, optim_cfg,
                start_epoch, total_epochs, start_iter, rank, tb_log, ckpt_save_dir, train_sampler=None,
                lr_warmup_scheduler=None, ckpt_save_interval=1, max_ckpt_save_num=50,
                merge_all_iters_to_one_epoch=False):
    # 初始化累积迭代次数
    accumulated_iter = start_iter

    # 使用 tqdm 创建一个进度条，用于展示和跟踪每个epoch的进度
    with tqdm.trange(start_epoch, total_epochs, desc='epochs', dynamic_ncols=True, leave=(rank == 0)) as tbar:
        # 计算每个epoch的总迭代次数
        total_it_each_epoch = len(train_loader)

        # 如果设置合并所有迭代到一个epoch
        if merge_all_iters_to_one_epoch:
            # 确保数据加载器的数据集支持此方法
            assert hasattr(train_loader.dataset, 'merge_all_iters_to_one_epoch')
            # 执行合并操作
            train_loader.dataset.merge_all_iters_to_one_epoch(merge=True, epochs=total_epochs)
            # 重新计算每个epoch的迭代次数
            total_it_each_epoch = len(train_loader) // max(total_epochs, 1)

        # 创建数据加载器的迭代器
        dataloader_iter = iter(train_loader)
        
        
        # 冻结特定层
        # for name, param in model.named_parameters():
        #     if 'feature_extractor' in name:  
        #         param.requires_grad = False
        #     if 'descriptor_map' in name:  
        #         param.requires_grad = False
        #     # if 'graph_encoder' in name:  
        #         # param.requires_grad = False
        #     # if 'edge_predictor' in name:  
        #         # param.requires_grad = False
            
        for name, param in model.named_parameters():
            if not param.requires_grad:
                print("\033[1;34m freeze layer: {name}\033[0m".format(name=name))

        # 遍历每个epoch
        for cur_epoch in tbar:
            # 如果使用了训练采样器，更新epoch
            if train_sampler is not None:
                train_sampler.set_epoch(cur_epoch)

            # 如果在预热阶段，使用预热调度器；否则使用常规调度器
            if lr_warmup_scheduler is not None and cur_epoch < optim_cfg.warmup_epoch:
                cur_scheduler = lr_warmup_scheduler
            else:
                cur_scheduler = lr_scheduler

            # 训练一个epoch，并更新累积迭代次数
            accumulated_iter = train_one_epoch(
                model, optimizer, train_loader, model_func,
                lr_scheduler=cur_scheduler,
                accumulated_iter=accumulated_iter, optim_cfg=optim_cfg,
                rank=rank, tbar=tbar, tb_log=tb_log,
                leave_pbar=(cur_epoch + 1 == total_epochs),
                total_it_each_epoch=total_it_each_epoch,
                dataloader_iter=dataloader_iter
            )

            # 保存训练模型的操作
            trained_epoch = cur_epoch + 1
            if trained_epoch % ckpt_save_interval == 0 and rank == 0:
                # 获取所有检查点文件
                ckpt_list = glob.glob(str(ckpt_save_dir / 'checkpoint_epoch_*.pth'))
                # 按文件修改时间排序
                ckpt_list.sort(key=os.path.getmtime)

                # 如果检查点数量超过最大限制，删除旧的检查点
                if len(ckpt_list) >= max_ckpt_save_num:
                    for cur_file_idx in range(0, len(ckpt_list) - max_ckpt_save_num + 1):
                        os.remove(ckpt_list[cur_file_idx])

                # 保存当前epoch的模型
                ckpt_name = ckpt_save_dir / ('checkpoint_epoch_%d' % trained_epoch)
                save_checkpoint(
                    checkpoint_state(model, optimizer, trained_epoch, accumulated_iter), filename=ckpt_name,
                )



def model_state_to_cpu(model_state):
    model_state_cpu = type(model_state)()  # ordered dict
    for key, val in model_state.items():
        model_state_cpu[key] = val.cpu()
    return model_state_cpu


def checkpoint_state(model=None, optimizer=None, epoch=None, it=None):
    optim_state = optimizer.state_dict() if optimizer is not None else None
    if model is not None:
        if isinstance(model, torch.nn.parallel.DistributedDataParallel):
            model_state = model_state_to_cpu(model.module.state_dict())
        else:
            model_state = model.state_dict()
    else:
        model_state = None

    try:
        import pcdet
        version = 'pcdet+' + pcdet.__version__
    except:
        version = 'none'

    return {'epoch': epoch, 'it': it, 'model_state': model_state, 'optimizer_state': optim_state, 'version': version}


def save_checkpoint(state, filename='checkpoint'):
    if False and 'optimizer_state' in state:
        optimizer_state = state['optimizer_state']
        state.pop('optimizer_state', None)
        optimizer_filename = '{}_optim.pth'.format(filename)
        torch.save({'optimizer_state': optimizer_state}, optimizer_filename)

    filename = '{}.pth'.format(filename)
    torch.save(state, filename)
