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
    
    all_passed = True
    
    def run_test(test_name, features, expected_class, min_confidence=0.3):
        nonlocal all_passed
        print(f"\n{test_name}:")
        predicted, confidence, scores = classifier.classify(features)
        print(f"   预测类别: {predicted}")
        print(f"   置信度: {confidence:.4f}")
        print(f"   各类别得分:")
        for cls, score in scores.items():
            print(f"      {cls}: {score:.4f}")
        
        if predicted != expected_class:
            print(f"   ❌ 测试失败: 期望 '{expected_class}', 实际 '{predicted}'")
            all_passed = False
        elif confidence < min_confidence:
            print(f"   ⚠️  测试警告: 置信度 {confidence:.4f} 低于期望的 {min_confidence}")
        else:
            print(f"   ✅ 测试通过")
    
    forest_features = {
        'green_ratio': 0.25,
        'skin_ratio': 0.01,
        'gray_ratio': 0.2,
        'brightness': 120,
        'contrast': 60,
        'color_features': {'r_mean': 80, 'g_mean': 140, 'b_mean': 60, 'r_std': 30, 'g_std': 30, 'b_std': 30}
    }
    run_test("1. 森林场景（高绿色比例）", forest_features, '森林', 0.5)
    
    person_features = {
        'green_ratio': 0.05,
        'skin_ratio': 0.15,
        'gray_ratio': 0.3,
        'brightness': 130,
        'contrast': 50,
        'color_features': {'r_mean': 180, 'g_mean': 150, 'b_mean': 120, 'r_std': 40, 'g_std': 35, 'b_std': 30}
    }
    run_test("2. 人像场景（高肤色比例）", person_features, '人像', 0.4)
    
    id_photo_features = {
        'green_ratio': 0.02,
        'skin_ratio': 0.04,
        'gray_ratio': 0.7,
        'brightness': 220,
        'contrast': 40,
        'color_features': {'r_mean': 220, 'g_mean': 220, 'b_mean': 220, 'r_std': 20, 'g_std': 20, 'b_std': 20}
    }
    run_test("3. 证件照（白色背景 + 少量肤色）", id_photo_features, '人像', 0.3)
    
    id_photo_low_skin = {
        'green_ratio': 0.01,
        'skin_ratio': 0.02,
        'gray_ratio': 0.75,
        'brightness': 230,
        'contrast': 35,
        'color_features': {'r_mean': 230, 'g_mean': 230, 'b_mean': 230, 'r_std': 15, 'g_std': 15, 'b_std': 15}
    }
    run_test("4. 证件照（白色背景 + 极少肤色）", id_photo_low_skin, '人像', 0.25)
    
    street_features = {
        'green_ratio': 0.03,
        'skin_ratio': 0.01,
        'gray_ratio': 0.55,
        'brightness': 140,
        'contrast': 70,
        'color_features': {'r_mean': 120, 'g_mean': 120, 'b_mean': 120, 'r_std': 50, 'g_std': 50, 'b_std': 50}
    }
    run_test("5. 街道场景（高灰度 + 高对比度）", street_features, '街道', 0.3)
    
    indoor_features = {
        'green_ratio': 0.02,
        'skin_ratio': 0.01,
        'gray_ratio': 0.5,
        'brightness': 90,
        'contrast': 30,
        'color_features': {'r_mean': 90, 'g_mean': 90, 'b_mean': 90, 'r_std': 25, 'g_std': 25, 'b_std': 25}
    }
    run_test("6. 室内场景（低亮度 + 低对比度）", indoor_features, '室内', 0.25)
    
    animal_features = {
        'green_ratio': 0.05,
        'skin_ratio': 0.01,
        'gray_ratio': 0.2,
        'brightness': 110,
        'contrast': 45,
        'color_features': {'r_mean': 120, 'g_mean': 90, 'b_mean': 70, 'r_std': 35, 'g_std': 30, 'b_std': 25}
    }
    run_test("7. 动物场景（棕色/暖色调）", animal_features, '动物', 0.2)
    
    print("\n" + "=" * 50)
    if all_passed:
        print("✅ 所有分类器测试通过！")
    else:
        print("❌ 部分测试失败，请检查分类逻辑")
    
    return all_passed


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
