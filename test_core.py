#!/usr/bin/env python3
"""
测试核心功能模块
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_encryption():
    print("\n=== 测试加密模块 ===")
    from utils.encryption import EncryptionManager
    
    password = "test_master_password"
    
    password_hash, salt = EncryptionManager.hash_password(password)
    print(f"密码哈希长度: {len(password_hash)} 字节")
    print(f"Salt 长度: {len(salt)} 字节")
    
    is_valid = EncryptionManager.verify_password(password, password_hash, salt)
    print(f"密码验证 (正确密码): {is_valid}")
    
    is_invalid = EncryptionManager.verify_password("wrong_password", password_hash, salt)
    print(f"密码验证 (错误密码): {is_invalid}")
    
    enc_manager = EncryptionManager(password, salt)
    test_data = "这是测试数据 123456 !@#$%"
    
    encrypted = enc_manager.encrypt(test_data)
    print(f"加密后数据长度: {len(encrypted)} 字节")
    
    decrypted = enc_manager.decrypt(encrypted)
    print(f"解密后数据: {decrypted}")
    print(f"数据一致性: {test_data == decrypted}")
    
    assert is_valid == True
    assert is_invalid == False
    assert test_data == decrypted
    print("加密模块测试通过!")


def test_password_utils():
    print("\n=== 测试密码工具 ===")
    from utils.password_utils import PasswordUtils
    
    password = PasswordUtils.generate_password(
        length=16,
        include_upper=True,
        include_lower=True,
        include_digits=True,
        include_special=True
    )
    print(f"生成的密码: {password}")
    print(f"密码长度: {len(password)}")
    
    assert len(password) == 16
    
    strength = PasswordUtils.check_password_strength(password)
    print(f"密码强度: {strength['strength']}")
    print(f"强度分数: {strength['score']}")
    
    weak_password = "123456"
    weak_strength = PasswordUtils.check_password_strength(weak_password)
    print(f"弱密码强度: {weak_strength['strength']}")
    
    print("密码工具测试通过!")


def test_record_manager():
    print("\n=== 测试记录管理 ===")
    from utils.encryption import EncryptionManager
    from data.record_manager import RecordManager
    
    enc_manager = EncryptionManager("test_password")
    record_manager = RecordManager(enc_manager)
    
    record_id = record_manager.add_record(
        platform="GitHub",
        account="test@example.com",
        password="TestPassword123!",
        notes="这是我的GitHub账号"
    )
    print(f"添加记录ID: {record_id}")
    
    record_id2 = record_manager.add_record(
        platform="Gmail",
        account="test@gmail.com",
        password="AnotherPassword456@",
        notes="邮箱账号"
    )
    print(f"添加记录ID: {record_id2}")
    
    all_records = record_manager.get_all_records()
    print(f"所有记录数量: {len(all_records)}")
    
    search_results = record_manager.search_records(keyword="git")
    print(f"搜索 'git' 结果数量: {len(search_results)}")
    
    platform_results = record_manager.search_records(platform="Gmail")
    print(f"筛选平台 'Gmail' 结果数量: {len(platform_results)}")
    
    success = record_manager.update_record(
        record_id,
        notes="更新后的GitHub账号备注"
    )
    print(f"更新记录: {success}")
    
    updated_record = record_manager.get_record(record_id)
    print(f"更新后备注: {updated_record['notes']}")
    
    delete_success = record_manager.delete_record(record_id2)
    print(f"删除记录: {delete_success}")
    
    remaining_records = record_manager.get_all_records()
    print(f"剩余记录数量: {len(remaining_records)}")
    
    encrypted = record_manager.save_records()
    print(f"保存加密数据长度: {len(encrypted)} 字节")
    
    new_manager = RecordManager(enc_manager)
    new_manager.load_records(encrypted)
    loaded_records = new_manager.get_all_records()
    print(f"加载后记录数量: {len(loaded_records)}")
    
    assert len(loaded_records) == 1
    print("记录管理测试通过!")


def main():
    print("开始核心功能测试...")
    
    test_encryption()
    test_password_utils()
    test_record_manager()
    
    print("\n" + "=" * 50)
    print("所有核心功能测试通过!")
    print("=" * 50)


if __name__ == "__main__":
    main()
