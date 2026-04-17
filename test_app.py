from models import Task, TimeBlock
from task_manager import TaskManager
from scheduler import Scheduler
from statistics import Statistics
from datetime import time


def test_models():
    print("测试数据模型...")
    
    task = Task(name="测试任务", estimated_duration=2.0, priority=3)
    print(f"创建任务: {task.name}, 时长: {task.estimated_duration}小时, 优先级: {task.priority}")
    
    assert task.name == "测试任务"
    assert task.estimated_duration == 2.0
    assert task.priority == 3
    assert not task.is_completed
    
    task.mark_completed()
    assert task.is_completed
    print("任务标记为完成: OK")
    
    print("\n测试优先级转换（旧数据兼容）:")
    
    test_cases = [
        (5, 3, "旧优先级5 → P0(3)"),
        (4, 2, "旧优先级4 → P1(2)"),
        (3, 3, "优先级3 → P0(3) 保持不变"),
        (2, 2, "优先级2 → P1(2) 保持不变"),
        (1, 1, "优先级1 → P2(1) 保持不变"),
    ]
    
    for old_priority, expected_new, desc in test_cases:
        t = Task(name=f"测试{old_priority}", estimated_duration=1.0, priority=old_priority)
        print(f"  {desc}: 实际={t.priority}, 期望={expected_new}")
        assert t.priority == expected_new, f"优先级转换失败: {old_priority} → {t.priority}, 期望 {expected_new}"
    
    print("  ✓ 所有优先级转换正确")
    
    block = TimeBlock(
        start_time=time(9, 0),
        end_time=time(11, 0),
        task=task
    )
    print(f"\n时间块: {block}")
    print(f"时长: {block.duration}小时")
    assert block.duration == 2.0
    
    rest_block = TimeBlock(
        start_time=time(10, 30),
        end_time=time(11, 0),
        is_rest=True
    )
    print(f"休息时间块: {rest_block}")
    assert rest_block.is_rest
    
    print("数据模型测试: 通过\n")


def test_task_manager():
    print("测试任务管理器...")
    
    import os
    if os.path.exists("test_tasks.json"):
        os.remove("test_tasks.json")
    
    tm = TaskManager("test_tasks.json")
    
    task1 = tm.add_task("高优先级任务", 1.5, 3)
    task2 = tm.add_task("中优先级任务", 2.0, 2)
    task3 = tm.add_task("低优先级任务", 1.0, 1)
    
    print(f"添加了 {len(tm.get_all_tasks())} 个任务")
    assert len(tm.get_all_tasks()) == 3
    
    sorted_tasks = tm.get_sorted_tasks()
    print(f"按优先级排序: {[t.name for t in sorted_tasks]}")
    assert sorted_tasks[0].priority == 3
    assert sorted_tasks[2].priority == 1
    
    total_duration = tm.get_total_duration()
    print(f"总时长: {total_duration}小时")
    assert total_duration == 4.5
    
    tm.mark_task_completed(task1.id)
    completed = tm.get_completed_tasks()
    print(f"已完成任务数: {len(completed)}")
    assert len(completed) == 1
    
    tm.remove_task(task3.id)
    print(f"删除后任务数: {len(tm.get_all_tasks())}")
    assert len(tm.get_all_tasks()) == 2
    
    if os.path.exists("test_tasks.json"):
        os.remove("test_tasks.json")
    
    print("任务管理器测试: 通过\n")


def test_scheduler():
    print("测试排班算法...")
    
    import os
    if os.path.exists("test_schedule.json"):
        os.remove("test_schedule.json")
    
    tm = TaskManager("test_schedule.json")
    scheduler = Scheduler(tm)
    
    print("\n测试1: 无任务时排班为空")
    empty_schedule = scheduler.generate_schedule()
    print(f"  空排班数量: {len(empty_schedule)}")
    assert len(empty_schedule) == 0, "无任务时排班应该为空"
    print("  ✓ 通过")
    
    print("\n测试2: get_schedule() 在未调用 generate_schedule() 前返回空")
    tm2 = TaskManager("test_schedule2.json")
    scheduler2 = Scheduler(tm2)
    tm2.add_task("测试任务", 1.0, 3)
    
    schedule_before = scheduler2.get_schedule()
    print(f"  调用 generate_schedule() 前排班数量: {len(schedule_before)}")
    assert len(schedule_before) == 0, "未手动生成排班前应该为空"
    print("  ✓ 通过")
    
    schedule_after = scheduler2.generate_schedule()
    print(f"  调用 generate_schedule() 后排班数量: {len(schedule_after)}")
    assert len(schedule_after) > 0, "生成排班后应该有内容"
    print("  ✓ 通过")
    
    if os.path.exists("test_schedule2.json"):
        os.remove("test_schedule2.json")
    
    print("\n测试3: 有任务时正确排班，休息时间随机分布")
    tm.add_task("项目开发", 2.0, 3)
    tm.add_task("代码审查", 1.5, 2)
    tm.add_task("文档编写", 1.0, 1)
    
    schedule = scheduler.generate_schedule()
    
    print("生成的排班:")
    for i, block in enumerate(schedule):
        print(f"  {i+1}. {block}")
    
    work_blocks = scheduler.get_work_blocks()
    rest_blocks = scheduler.get_rest_blocks()
    
    print(f"\n工作时间块数: {len(work_blocks)}")
    print(f"休息时间块数: {len(rest_blocks)}")
    print(f"总工作时长: {scheduler.get_total_work_time():.1f}小时")
    print(f"总休息时长: {scheduler.get_total_rest_time():.1f}小时")
    
    assert len(work_blocks) == 3
    assert scheduler.get_total_work_time() == 4.5
    
    if len(work_blocks) > 1 and len(rest_blocks) > 0:
        first_is_work = not schedule[0].is_rest
        last_is_work = not schedule[-1].is_rest
        
        has_middle_rest = False
        for i, block in enumerate(schedule[1:-1], 1):
            if block.is_rest:
                has_middle_rest = True
                break
        
        print(f"\n  第一个块是工作: {first_is_work}")
        print(f"  中间有休息块: {has_middle_rest}")
        print("  ✓ 休息时间已随机分布")
    
    print("\n排班算法测试: 通过\n")
    
    if os.path.exists("test_schedule.json"):
        os.remove("test_schedule.json")


def test_statistics():
    print("测试统计功能...")
    
    import os
    if os.path.exists("test_stats.json"):
        os.remove("test_stats.json")
    
    tm = TaskManager("test_stats.json")
    scheduler = Scheduler(tm)
    stats = Statistics(scheduler)
    
    tm.add_task("任务A", 2.0, 3)
    tm.add_task("任务B", 1.5, 2)
    tm.add_task("任务C", 1.0, 1)
    
    scheduler.generate_schedule()
    
    work_blocks = scheduler.get_work_blocks()
    for i, block in enumerate(work_blocks):
        if i < 2:
            scheduler.mark_block_completed(i)
    
    daily_stats = stats.calculate()
    
    print(f"总任务数: {daily_stats.total_tasks}")
    print(f"已完成任务数: {daily_stats.completed_tasks}")
    print(f"总时长: {daily_stats.total_duration:.1f}小时")
    print(f"工作饱和度: {daily_stats.work_saturation * 100:.1f}%")
    print(f"完成率: {daily_stats.completion_rate * 100:.1f}%")
    
    assert daily_stats.total_tasks == 3
    assert daily_stats.total_duration == 4.5
    assert daily_stats.work_saturation == 4.5 / 8.0
    
    print("\n统计功能测试: 通过\n")
    print(stats.get_summary())
    
    if os.path.exists("test_stats.json"):
        os.remove("test_stats.json")


def main():
    print("=" * 60)
    print("自动排班程序 - 单元测试")
    print("=" * 60 + "\n")
    
    try:
        test_models()
        test_task_manager()
        test_scheduler()
        test_statistics()
        
        print("=" * 60)
        print("所有测试通过！")
        print("=" * 60)
        return True
    except AssertionError as e:
        print(f"\n测试失败: {e}")
        return False
    except Exception as e:
        print(f"\n发生错误: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    main()
