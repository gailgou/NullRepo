import argparse
import os
from pathlib import Path

from image_processor import ImageProcessor
from config import DEFAULT_CONFIG, WATERMARK_POSITIONS


def parse_args():
    parser = argparse.ArgumentParser(
        description='Python本地图片批量处理工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例用法:
  python main.py -i ./input -o ./output
  python main.py -i ./input -o ./output --scale 0.5 --quality 80
  python main.py -i ./input -o ./output --format jpg --watermark "版权所有"
  python main.py -i ./input -o ./output --rename sequence --prefix photo_
  python main.py -i ./input -o ./output --scale 0.5 --watermark "水印" --watermark-position center --watermark-opacity 0.5
        '''
    )
    
    parser.add_argument('-i', '--input', required=True, help='输入目录路径')
    parser.add_argument('-o', '--output', required=True, help='输出目录路径')
    
    parser.add_argument('--scale', type=float, default=1.0, help='缩放比例 (默认: 1.0，即不缩放)')
    parser.add_argument('--quality', type=int, default=85, help='压缩质量 1-100 (默认: 85)')
    parser.add_argument('--format', type=str, default='original', 
                        choices=['original', 'jpg', 'jpeg', 'png', 'webp', 'bmp', 'gif'],
                        help='输出格式 (默认: original，保持原格式)')
    
    parser.add_argument('--watermark', type=str, default='', help='水印文字内容')
    parser.add_argument('--watermark-position', type=str, default='bottom-right',
                        choices=list(WATERMARK_POSITIONS.keys()),
                        help=f'水印位置 (默认: bottom-right，可选: {", ".join(WATERMARK_POSITIONS.keys())})')
    parser.add_argument('--watermark-opacity', type=float, default=0.3, help='水印透明度 0-1 (默认: 0.3)')
    parser.add_argument('--watermark-size', type=float, default=0.05, 
                        help='水印字体大小比例 (默认: 0.05，即图片较小边的5%%，范围建议 0.01-0.2)')
    
    parser.add_argument('--rename', type=str, default='original',
                        choices=['original', 'sequence', 'time'],
                        help='重命名模式: original(保持原名), sequence(序号), time(时间戳)')
    parser.add_argument('--prefix', type=str, default='image_', help='重命名前缀 (默认: image_)')
    parser.add_argument('--start-index', type=int, default=1, help='序号模式起始编号 (默认: 1)')
    
    return parser.parse_args()


def build_config(args) -> dict:
    config = DEFAULT_CONFIG.copy()
    
    config['scale'] = args.scale
    config['quality'] = max(1, min(100, args.quality))
    config['output_format'] = args.format
    
    if args.watermark:
        config['watermark']['text'] = args.watermark
        config['watermark']['position'] = args.watermark_position
        config['watermark']['opacity'] = max(0, min(1, args.watermark_opacity))
        config['watermark']['font_size'] = args.watermark_size
    
    config['rename']['mode'] = args.rename
    config['rename']['prefix'] = args.prefix
    config['rename']['start_index'] = args.start_index
    
    return config


def main():
    print("=" * 60)
    print("          Python 本地图片批量处理工具")
    print("=" * 60)
    
    args = parse_args()
    
    input_dir = Path(args.input)
    output_dir = Path(args.output)
    
    if not input_dir.exists():
        print(f"错误: 输入目录不存在: {input_dir}")
        return
    
    config = build_config(args)
    
    print("\n当前配置:")
    print(f"  输入目录: {input_dir}")
    print(f"  输出目录: {output_dir}")
    print(f"  缩放比例: {config['scale']}")
    print(f"  压缩质量: {config['quality']}")
    print(f"  输出格式: {config['output_format']}")
    
    if config['watermark']['text']:
        print(f"  水印文字: {config['watermark']['text']}")
        print(f"  水印位置: {config['watermark']['position']}")
        print(f"  水印透明度: {config['watermark']['opacity']}")
        print(f"  水印字体大小: {config['watermark']['font_size']}")
    
    print(f"  重命名模式: {config['rename']['mode']}")
    if config['rename']['mode'] != 'original':
        print(f"  重命名前缀: {config['rename']['prefix']}")
        if config['rename']['mode'] == 'sequence':
            print(f"  起始编号: {config['rename']['start_index']}")
    
    processor = ImageProcessor()
    
    try:
        result = processor.batch_process(str(input_dir), str(output_dir), config)
        
        print("\n" + "=" * 60)
        print("处理统计:")
        print(f"  总计图片数: {result['total']}")
        print(f"  成功处理: {result['success']}")
        print(f"  处理失败: {result['failed']}")
        print(f"  输出目录: {result['output_dir']}")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n处理过程中发生错误: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
