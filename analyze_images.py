#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
分析 pic 文件夹下的测试图片
"""

from PIL import Image
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from scene_classifier import ImagePreprocessor, SimpleClassifier


def analyze_single_image(image_path, expected_class):
    """分析单张图片"""
    print(f"\n{'=' * 60}")
    print(f"文件: {os.path.basename(image_path)}")
    print(f"期望类别: {expected_class}")
    print(f"{'=' * 60}")
    
    preprocessor = ImagePreprocessor()
    classifier = SimpleClassifier()
    
    try:
        img = Image.open(image_path)
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        print(f"\n图片尺寸: {img.size}")
        
        resized_img = preprocessor.resize_image(img)
        normalized_img = preprocessor.normalize(resized_img)
        
        color_features = preprocessor.get_color_features(normalized_img)
        brightness = preprocessor.get_brightness(normalized_img)
        contrast = preprocessor.get_contrast(normalized_img)
        green_ratio = preprocessor.get_green_ratio(normalized_img)
        skin_ratio = preprocessor.get_skin_ratio(normalized_img)
        gray_ratio = preprocessor.get_gray_ratio(normalized_img)
        
        print(f"\n--- 特征提取 ---")
        print(f"RGB均值: R={color_features['r_mean']:.2f}, G={color_features['g_mean']:.2f}, B={color_features['b_mean']:.2f}")
        print(f"RGB标准差: R_std={color_features['r_std']:.2f}, G_std={color_features['g_std']:.2f}, B_std={color_features['b_std']:.2f}")
        print(f"亮度: {brightness:.2f}")
        print(f"对比度: {contrast:.2f}")
        print(f"绿色像素比例: {green_ratio:.4f} ({green_ratio*100:.2f}%)")
        print(f"肤色像素比例: {skin_ratio:.4f} ({skin_ratio*100:.2f}%)")
        print(f"灰度像素比例: {gray_ratio:.4f} ({gray_ratio*100:.2f}%)")
        
        features = {
            'green_ratio': green_ratio,
            'skin_ratio': skin_ratio,
            'gray_ratio': gray_ratio,
            'brightness': brightness,
            'contrast': contrast,
            'color_features': color_features
        }
        
        predicted, confidence, scores = classifier.classify(features)
        
        print(f"\n--- 识别结果 ---")
        print(f"预测类别: {predicted}")
        print(f"置信度: {confidence:.4f} ({confidence*100:.2f}%)")
        
        print(f"\n各类别得分:")
        for cls, score in sorted(scores.items(), key=lambda x: x[1], reverse=True):
            marker = "  <<< 预测" if cls == predicted else ""
            expected_marker = "  [期望]" if cls == expected_class else ""
            print(f"  {cls}: {score:.4f} ({score*100:.2f}%){marker}{expected_marker}")
        
        if predicted == expected_class:
            print(f"\n✅ 识别正确！")
            return True
        else:
            print(f"\n❌ 识别错误！期望 '{expected_class}'，实际 '{predicted}'")
            return False
            
    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主函数"""
    pic_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pic')
    
    test_images = [
        ('人像.jpg', '人像'),
        ('动物.jpeg', '动物'),
        ('室内.jpeg', '室内'),
        ('森林.jpeg', '森林'),
        ('街道.jpeg', '街道'),
    ]
    
    print("#" * 70)
    print("# 图片特征分析与识别测试")
    print("#" * 70)
    
    results = []
    for filename, expected_class in test_images:
        filepath = os.path.join(pic_dir, filename)
        if os.path.exists(filepath):
            success = analyze_single_image(filepath, expected_class)
            results.append((filename, expected_class, success))
        else:
            print(f"\n警告: 文件不存在 - {filepath}")
            results.append((filename, expected_class, None))
    
    print("\n" + "#" * 70)
    print("# 测试结果汇总")
    print("#" * 70)
    
    passed = 0
    failed = 0
    for filename, expected, success in results:
        if success is True:
            status = "✅ 通过"
            passed += 1
        elif success is False:
            status = "❌ 失败"
            failed += 1
        else:
            status = "⚠️  未找到"
        
        print(f"{filename}: 期望={expected}, 状态={status}")
    
    print(f"\n总计: {passed} 通过, {failed} 失败")
    if failed == 0:
        print("🎉 所有测试通过！")
    else:
        print("💡 需要优化分类器逻辑")


if __name__ == "__main__":
    main()
