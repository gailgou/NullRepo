import random
import string
import re


class PasswordUtils:
    @staticmethod
    def generate_password(length: int = 16, 
                          include_upper: bool = True, 
                          include_lower: bool = True, 
                          include_digits: bool = True, 
                          include_special: bool = True) -> str:
        char_sets = []
        if include_upper:
            char_sets.append(string.ascii_uppercase)
        if include_lower:
            char_sets.append(string.ascii_lowercase)
        if include_digits:
            char_sets.append(string.digits)
        if include_special:
            char_sets.append(string.punctuation)
        
        if not char_sets:
            raise ValueError("至少需要选择一种字符类型")
        
        all_chars = ''.join(char_sets)
        
        password = []
        for char_set in char_sets:
            password.append(random.choice(char_set))
        
        for _ in range(length - len(char_sets)):
            password.append(random.choice(all_chars))
        
        random.shuffle(password)
        
        return ''.join(password)

    @staticmethod
    def check_password_strength(password: str) -> dict:
        score = 0
        length = len(password)
        suggestions = []
        
        if length < 8:
            suggestions.append("密码长度应至少为8个字符")
        elif length >= 12:
            score += 1
        
        if re.search(r'[a-z]', password):
            score += 1
        else:
            suggestions.append("密码应包含小写字母")
        
        if re.search(r'[A-Z]', password):
            score += 1
        else:
            suggestions.append("密码应包含大写字母")
        
        if re.search(r'[0-9]', password):
            score += 1
        else:
            suggestions.append("密码应包含数字")
        
        if re.search(r'[^a-zA-Z0-9]', password):
            score += 1
        else:
            suggestions.append("密码应包含特殊字符")
        
        if length >= 16:
            score += 1
        
        if score <= 2:
            strength = "弱"
            color = "#FF0000"
        elif score <= 4:
            strength = "中"
            color = "#FFA500"
        else:
            strength = "强"
            color = "#008000"
        
        return {
            "score": score,
            "strength": strength,
            "color": color,
            "suggestions": suggestions
        }
