import os
from PIL import Image
import numpy as np

print("=== 测试文件写入权限 ===\n")

# 测试桌面路径
desktop_path = os.path.join(os.path.expanduser('~'), 'Desktop')
print(f"桌面路径: {desktop_path}")
print(f"桌面路径是否存在: {os.path.exists(desktop_path)}")
print(f"桌面路径是否可写: {os.access(desktop_path, os.W_OK)}")

# 尝试创建一个测试文本文件
test_txt = os.path.join(desktop_path, 'test_permission.txt')
try:
    with open(test_txt, 'w') as f:
        f.write('测试写入权限')
    print(f"\n✓ 成功创建文本文件: {test_txt}")
    os.remove(test_txt)
    print("✓ 已删除测试文本文件")
except Exception as e:
    print(f"\n✗ 创建文本文件失败: {e}")

# 尝试创建一个测试图片文件
print(f"\n--- 测试图片保存 ---")
try:
    # 创建一个简单的测试图像
    test_image = np.ones((100, 100, 3), dtype=np.uint8) * 255
    pil_image = Image.fromarray(test_image)
    
    test_png = os.path.join(desktop_path, 'test_image.png')
    pil_image.save(test_png, 'PNG')
    print(f"✓ 成功保存PNG图片: {test_png}")
    os.remove(test_png)
    print("✓ 已删除测试PNG图片")
    
    test_jpg = os.path.join(desktop_path, 'test_image.jpg')
    pil_image.save(test_jpg, 'JPEG', quality=95)
    print(f"✓ 成功保存JPEG图片: {test_jpg}")
    os.remove(test_jpg)
    print("✓ 已删除测试JPEG图片")
    
except Exception as e:
    print(f"✗ 保存图片失败: {e}")
    import traceback
    traceback.print_exc()

# 测试当前目录
print(f"\n--- 测试当前目录 ---")
current_dir = os.getcwd()
print(f"当前目录: {current_dir}")
print(f"当前目录是否可写: {os.access(current_dir, os.W_OK)}")

try:
    test_image = np.ones((100, 100, 3), dtype=np.uint8) * 200
    pil_image = Image.fromarray(test_image)
    
    test_png = os.path.join(current_dir, 'test_current_dir.png')
    pil_image.save(test_png, 'PNG')
    print(f"✓ 成功在当前目录保存PNG图片: {test_png}")
except Exception as e:
    print(f"✗ 在当前目录保存图片失败: {e}")

print("\n=== 测试完成 ===")
