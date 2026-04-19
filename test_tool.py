import os
from pathlib import Path
from PIL import Image


def create_test_images():
    test_dir = Path("test_images")
    test_dir.mkdir(exist_ok=True)
    
    output_dir = Path("test_output")
    output_dir.mkdir(exist_ok=True)
    
    print("创建测试图片...")
    
    colors = [
        (255, 0, 0), (0, 255, 0), (0, 0, 255),
        (255, 255, 0), (255, 0, 255)
    ]
    
    for i, color in enumerate(colors):
        img = Image.new('RGB', (800, 600), color)
        
        jpg_path = test_dir / f"test_image_{i+1}.jpg"
        img.save(jpg_path, quality=95)
        print(f"  创建: {jpg_path}")
        
        png_path = test_dir / f"test_image_{i+1}.png"
        img.save(png_path)
        print(f"  创建: {png_path}")
    
    txt_path = test_dir / "not_an_image.txt"
    txt_path.write_text("这是一个文本文件，应该被跳过")
    
    print("\n测试图片创建完成！")
    
    return test_dir, output_dir


def test_basic_processing():
    print("\n" + "="*60)
    print("测试1: 基础处理")
    print("="*60)
    
    from image_processor import ImageProcessor
    
    processor = ImageProcessor()
    
    test_dir = Path("test_images")
    output_dir = Path("test_output")
    
    config = {
        'scale': 0.5,
        'quality': 80,
        'output_format': 'original',
        'watermark': {
            'text': 'TEST',
            'position': 'center',
            'opacity': 0.5,
            'font_size': 0.1,
            'color': (255, 255, 255)
        },
        'rename': {
            'mode': 'sequence',
            'prefix': 'processed_',
            'start_index': 1
        }
    }
    
    result = processor.batch_process(str(test_dir), str(output_dir / "test1"), config)
    
    print(f"\n测试1结果:")
    print(f"  总计: {result['total']}")
    print(f"  成功: {result['success']}")
    print(f"  失败: {result['failed']}")
    
    return result['success'] > 0


def test_format_conversion():
    print("\n" + "="*60)
    print("测试2: 格式转换")
    print("="*60)
    
    from image_processor import ImageProcessor
    
    processor = ImageProcessor()
    
    test_dir = Path("test_images")
    output_dir = Path("test_output")
    
    config = {
        'scale': 1.0,
        'quality': 90,
        'output_format': 'webp',
        'watermark': {
            'text': '',
            'position': 'bottom-right',
            'opacity': 0.3,
            'font_size': 30,
            'color': (255, 255, 255)
        },
        'rename': {
            'mode': 'original',
            'prefix': 'image_',
            'start_index': 1
        }
    }
    
    result = processor.batch_process(str(test_dir), str(output_dir / "test2"), config)
    
    webp_files = list((output_dir / "test2").glob("*.webp"))
    
    print(f"\n测试2结果:")
    print(f"  总计: {result['total']}")
    print(f"  成功: {result['success']}")
    print(f"  失败: {result['failed']}")
    print(f"  WebP文件数: {len(webp_files)}")
    
    return len(webp_files) > 0


def main():
    print("="*60)
    print("图片批量处理工具测试")
    print("="*60)
    
    test_dir, output_dir = create_test_images()
    
    try:
        test1_passed = test_basic_processing()
        test2_passed = test_format_conversion()
        
        print("\n" + "="*60)
        print("测试总结")
        print("="*60)
        print(f"测试1 (基础处理): {'通过' if test1_passed else '失败'}")
        print(f"测试2 (格式转换): {'通过' if test2_passed else '失败'}")
        
        if test1_passed and test2_passed:
            print("\n所有测试通过！")
        else:
            print("\n部分测试失败，请检查代码。")
            
    except Exception as e:
        print(f"\n测试过程中出错: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
