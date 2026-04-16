#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试核心功能：图像预处理和分类器
"""

from PIL import Image
import os

from scene_classifier import ImagePreprocessor, SimpleClassifier


def create_test_image(color, size=(224, 224)):
    """创建测试图片"""
    img = Image.new('RGB', size, color)
    return img


def test_preprocessor():
    """测试图像预处理器"""
    print("=" * 50)
    print("测试 ImagePreprocessor 类")
    print("=" * 50)
    
    preprocessor = ImagePreprocessor()
    
    green_img = create_test_image((34, 139, 34))
    skin_img = create_test_image((220, 180, 150))
    gray_img = create_test_image((128, 128, 128))
    
    print("\n1. 测试绿色图片特征提取:")
    resized = preprocessor.resize_image(green_img)
    normalized = preprocessor.normalize(resized)
    green_ratio = preprocessor.get_green_ratio(normalized)
    print(f"   绿色像素比例: {green_ratio:.4f}")
    
    print("\n2. 测试肤色图片特征提取:")
    resized = preprocessor.resize_image(skin_img)
    normalized = preprocessor.normalize(resized)
    skin_ratio = preprocessor.get_skin_ratio(normalized)
    print(f"   肤色像素比例: {skin_ratio:.4f}")
    
    print("\n3. 测试灰度图片特征提取:")
    resized = preprocessor.resize_image(gray_img)
    normalized = preprocessor.normalize(resized)
    gray_ratio = preprocessor.get_gray_ratio(normalized)
    brightness = preprocessor.get_brightness(normalized)
    print(f"   灰度像素比例: {gray_ratio:.4f}")
    print(f"   亮度: {brightness:.2f}")
    
    print("\n4. 测试颜色特征提取:")
    color_features = preprocessor.get_color_features(normalized)
    print(f"   RGB均值: R={color_features['r_mean']:.2f}, G={color_features['g_mean']:.2f}, B={color_features['b_mean']:.2f}")
    
    return True


def test_classifier():
    """测试分类器"""
    print("\n" + "=" * 50)
    print("测试 SimpleClassifier 类")
    print("=" * 50)
    
    classifier = SimpleClassifier()
    
    print(f"\n支持的类别: {classifier.classes}")
    
    forest_features = {
        'green_ratio': 0.25,
        'skin_ratio': 0.01,
        'gray_ratio': 0.2,
        'brightness': 120,
        'contrast': 60,
        'color_features': {'r_mean': 80, 'g_mean': 140, 'b_mean': 60}
    }
    
    print("\n1. 测试森林场景分类:")
    predicted, confidence, scores = classifier.classify(forest_features)
    print(f"   预测类别: {predicted}")
    print(f"   置信度: {confidence:.4f}")
    print(f"   各类别得分:")
    for cls, score in scores.items():
        print(f"      {cls}: {score:.4f}")
    
    person_features = {
        'green_ratio': 0.05,
        'skin_ratio': 0.15,
        'gray_ratio': 0.3,
        'brightness': 130,
        'contrast': 50,
        'color_features': {'r_mean': 180, 'g_mean': 150, 'b_mean': 120}
    }
    
    print("\n2. 测试人像场景分类:")
    predicted, confidence, scores = classifier.classify(person_features)
    print(f"   预测类别: {predicted}")
    print(f"   置信度: {confidence:.4f}")
    
    street_features = {
        'green_ratio': 0.03,
        'skin_ratio': 0.02,
        'gray_ratio': 0.5,
        'brightness': 140,
        'contrast': 70,
        'color_features': {'r_mean': 120, 'g_mean': 120, 'b_mean': 120}
    }
    
    print("\n3. 测试街道场景分类:")
    predicted, confidence, scores = classifier.classify(street_features)
    print(f"   预测类别: {predicted}")
    print(f"   置信度: {confidence:.4f}")
    
    return True


def main():
    """主测试函数"""
    print("\n" + "#" * 60)
    print("# 多类别场景识别程序 - 核心功能测试")
    print("#" * 60)
    
    try:
        test_preprocessor()
        test_classifier()
        
        print("\n" + "=" * 50)
        print("所有测试通过！")
        print("=" * 50)
        print("\n使用方法:")
        print("  1. 运行 ./run.sh 或 python3 scene_classifier.py 启动 GUI")
        print("  2. 点击 '选择图片' 按钮选择要识别的图片")
        print("  3. 点击 '一键识别' 按钮进行场景识别")
        print("  4. 查看识别结果和各类别置信度")
        
    except Exception as e:
        print(f"\n测试出错: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True


if __name__ == "__main__":
    main()
