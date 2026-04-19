#!/usr/bin/env python3
"""
测试错误处理功能
"""

import sys
import os
import json
import tempfile
import shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_corrupted_config():
    print("\n=== 测试损坏配置文件处理 ===")
    
    temp_dir = tempfile.mkdtemp()
    print(f"临时目录: {temp_dir}")
    
    try:
        from data.storage import StorageManager
        
        storage = StorageManager(temp_dir)
        
        print("1. 测试空配置文件...")
        config_file = os.path.join(temp_dir, "config.json")
        with open(config_file, 'w') as f:
            f.write("")
        
        assert storage.is_first_run() == True, "空文件应该被视为首次运行"
        assert storage.load_config() == {}, "空文件应该返回空字典"
        print("   ✓ 通过")
        
        print("2. 测试损坏的JSON...")
        with open(config_file, 'w') as f:
            f.write('{"master_password_hash": ')
        
        assert storage.is_first_run() == True, "损坏JSON应该被视为首次运行"
        assert storage.load_config() == {}, "损坏JSON应该返回空字典"
        print("   ✓ 通过")
        
        print("3. 测试无效的base64...")
        invalid_config = {
            "master_password_hash": "not_valid_base64!",
            "salt": "also_not_valid!"
        }
        with open(config_file, 'w') as f:
            json.dump(invalid_config, f)
        
        assert storage.is_first_run() == True, "无效base64应该被视为首次运行"
        assert storage.load_config() == {}, "无效base64应该返回空字典"
        print("   ✓ 通过")
        
        print("4. 测试有效配置...")
        import base64
        from utils.encryption import EncryptionManager
        
        password_hash, salt = EncryptionManager.hash_password("test_password")
        
        valid_config = {
            "master_password_hash": base64.b64encode(password_hash).decode('utf-8'),
            "salt": base64.b64encode(salt).decode('utf-8'),
            "hint": "测试提示",
            "failed_attempts": 0,
            "lock_until": None
        }
        with open(config_file, 'w') as f:
            json.dump(valid_config, f)
        
        assert storage.is_first_run() == False, "有效配置不应该被视为首次运行"
        config = storage.load_config()
        assert config != {}, "有效配置应该返回数据"
        assert config.get("hint") == "测试提示", "应该能读取提示"
        print("   ✓ 通过")
        
        print("\n所有错误处理测试通过!")
        
    finally:
        shutil.rmtree(temp_dir)
        print(f"\n已清理临时目录")


def test_record_manager_error_handling():
    print("\n=== 测试记录管理器错误处理 ===")
    
    from utils.encryption import EncryptionManager
    from data.record_manager import RecordManager
    
    enc_manager = EncryptionManager("test_password")
    record_manager = RecordManager(enc_manager)
    
    print("1. 测试空数据加载...")
    record_manager.load_records(b"")
    assert record_manager.get_all_records() == [], "空数据应该返回空列表"
    print("   ✓ 通过")
    
    print("2. 测试无效加密数据...")
    record_manager.load_records(b"invalid encrypted data!")
    assert record_manager.get_all_records() == [], "无效数据应该返回空列表"
    print("   ✓ 通过")
    
    print("3. 测试无效JSON数据...")
    invalid_json = enc_manager.encrypt("this is not json")
    record_manager.load_records(invalid_json)
    assert record_manager.get_all_records() == [], "无效JSON应该返回空列表"
    print("   ✓ 通过")
    
    print("4. 测试正常数据保存和加载...")
    record_manager.add_record(
        platform="Test",
        account="test@test.com",
        password="test123"
    )
    
    encrypted = record_manager.save_records()
    print(f"   加密数据长度: {len(encrypted)} 字节")
    
    new_manager = RecordManager(enc_manager)
    new_manager.load_records(encrypted)
    records = new_manager.get_all_records()
    assert len(records) == 1, "应该能加载1条记录"
    assert records[0]["platform"] == "Test", "数据应该完整"
    print("   ✓ 通过")
    
    print("\n所有记录管理器测试通过!")


def main():
    print("开始错误处理测试...")
    
    test_corrupted_config()
    test_record_manager_error_handling()
    
    print("\n" + "=" * 50)
    print("所有错误处理测试通过!")
    print("=" * 50)


if __name__ == "__main__":
    main()
