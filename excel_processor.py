import pandas as pd
import re
from typing import Optional, List, Dict, Any


class ExcelProcessor:
    def __init__(self):
        self.df: Optional[pd.DataFrame] = None
        self.file_path: Optional[str] = None
        self.sheet_name: Optional[str] = None

    def read_excel(self, file_path: str, sheet_name: Optional[str] = None) -> Dict[str, Any]:
        try:
            self.file_path = file_path
            if sheet_name:
                self.df = pd.read_excel(file_path, sheet_name=sheet_name)
                self.sheet_name = sheet_name
            else:
                excel_file = pd.ExcelFile(file_path)
                self.df = pd.read_excel(file_path, sheet_name=excel_file.sheet_names[0])
                self.sheet_name = excel_file.sheet_names[0]
            return {
                'success': True,
                'columns': list(self.df.columns),
                'row_count': len(self.df),
                'sheet_name': self.sheet_name,
                'preview': self.df.head().to_dict('records')
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def get_sheet_names(self, file_path: str) -> Dict[str, Any]:
        try:
            excel_file = pd.ExcelFile(file_path)
            return {'success': True, 'sheet_names': excel_file.sheet_names}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def remove_empty_rows(self) -> Dict[str, Any]:
        if self.df is None:
            return {'success': False, 'error': '未加载数据'}
        original_count = len(self.df)
        self.df = self.df.dropna(how='all')
        return {
            'success': True,
            'original_count': original_count,
            'new_count': len(self.df),
            'removed_count': original_count - len(self.df)
        }

    def remove_duplicates(self, subset: Optional[List[str]] = None) -> Dict[str, Any]:
        if self.df is None:
            return {'success': False, 'error': '未加载数据'}
        original_count = len(self.df)
        if subset:
            self.df = self.df.drop_duplicates(subset=subset)
        else:
            self.df = self.df.drop_duplicates()
        return {
            'success': True,
            'original_count': original_count,
            'new_count': len(self.df),
            'removed_count': original_count - len(self.df)
        }

    def _contains_emoji(self, text) -> bool:
        if pd.isna(text):
            return False
        text = str(text)
        emoji_pattern = re.compile(
            "["
            u"\U0001F600-\U0001F64F"
            u"\U0001F300-\U0001F5FF"
            u"\U0001F680-\U0001F6FF"
            u"\U0001F1E0-\U0001F1FF"
            u"\U0001F900-\U0001F9FF"
            u"\U0001FA70-\U0001FAFF"
            u"\u2600-\u26FF"
            u"\u2700-\u27BF"
            u"\u2B50-\u2B55"
            u"\u231A-\u231B"
            u"\u23F0-\u23FF"
            u"\u25AA-\u25AB"
            u"\u25FB-\u25FE"
            u"\u2934-\u2935"
            u"\u2194-\u2199"
            u"\u21A9-\u21AA"
            u"\u203C-\u203C"
            u"\u2049-\u2049"
            u"\u2328-\u2328"
            u"\u23CF-\u23CF"
            u"\u23E9-\u23F3"
            u"\u23F8-\u23FA"
            u"\u24C2-\u24C2"
            u"\u25B6-\u25B6"
            u"\u25C0-\u25C0"
            u"\u3030-\u3030"
            u"\u303D-\u303D"
            u"\u3297-\u3297"
            u"\u3299-\u3299"
            u"\U0001F004-\U0001F004"
            u"\U0001F0CF-\U0001F0CF"
            u"\U0001F170-\U0001F171"
            u"\U0001F17E-\U0001F17F"
            u"\U0001F18E-\U0001F18E"
            u"\U0001F191-\U0001F19A"
            u"\U0001F201-\U0001F202"
            u"\U0001F21A-\U0001F21A"
            u"\U0001F22F-\U0001F22F"
            u"\U0001F232-\U0001F23A"
            u"\U0001F250-\U0001F251"
            u"\U0001F300-\U0001F321"
            u"\U0001F324-\U0001F393"
            u"\U0001F396-\U0001F397"
            u"\U0001F399-\U0001F39B"
            u"\U0001F39E-\U0001F3F0"
            u"\U0001F3F3-\U0001F53D"
            u"\U0001F549-\U0001F54E"
            u"\U0001F550-\U0001F567"
            u"\U0001F56F-\U0001F570"
            u"\U0001F573-\U0001F57A"
            u"\U0001F587-\U0001F587"
            u"\U0001F58A-\U0001F58D"
            u"\U0001F590-\U0001F590"
            u"\U0001F595-\U0001F596"
            u"\U0001F5A4-\U0001F5A4"
            u"\U0001F5FB-\U0001F64F"
            u"\U0001F680-\U0001F6C5"
            u"\U0001F6CB-\U0001F6D2"
            u"\U0001F6E0-\U0001F6E5"
            u"\U0001F6E9-\U0001F6EB"
            u"\U0001F6F0-\U0001F6F9"
            u"\U0001F910-\U0001F93E"
            u"\U0001F940-\U0001F94C"
            u"\U0001F950-\U0001F95E"
            u"\U0001F960-\U0001F97A"
            u"\U0001F97C-\U0001F97F"
            u"\U0001F980-\U0001F991"
            u"\U0001F993-\U0001F9C0"
            u"\U0001F9C2-\U0001F9FF"
            u"\uFE0F-\uFE0F"
            u"\u200D-\u200D"
            u"\u20E3-\u20E3"
            "]+",
            flags=re.UNICODE
        )
        return bool(emoji_pattern.search(text))

    def remove_emoji_rows(self) -> Dict[str, Any]:
        if self.df is None:
            return {'success': False, 'error': '未加载数据'}
        original_count = len(self.df)
        mask = self.df.apply(lambda row: not any(self._contains_emoji(cell) for cell in row), axis=1)
        self.df = self.df[mask]
        return {
            'success': True,
            'original_count': original_count,
            'new_count': len(self.df),
            'removed_count': original_count - len(self.df)
        }

    def statistics(self, column: str) -> Dict[str, Any]:
        if self.df is None:
            return {'success': False, 'error': '未加载数据'}
        if column not in self.df.columns:
            return {'success': False, 'error': f'列名 {column} 不存在'}
        
        try:
            col_data = pd.to_numeric(self.df[column], errors='coerce')
            valid_data = col_data.dropna()
            
            if len(valid_data) == 0:
                return {'success': False, 'error': f'列 {column} 中没有有效数值数据'}
            
            return {
                'success': True,
                'column': column,
                'total_count': len(self.df),
                'valid_count': len(valid_data),
                'sum': float(valid_data.sum()),
                'mean': float(valid_data.mean()),
                'max': float(valid_data.max()),
                'min': float(valid_data.min())
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def filter_data(self, conditions: List[Dict[str, Any]]) -> Dict[str, Any]:
        if self.df is None:
            return {'success': False, 'error': '未加载数据'}
        
        try:
            mask = pd.Series([True] * len(self.df))
            
            for condition in conditions:
                column = condition.get('column')
                operator = condition.get('operator')
                value = condition.get('value')
                
                if column not in self.df.columns:
                    return {'success': False, 'error': f'列名 {column} 不存在'}
                
                col_data = self.df[column]
                
                if operator == '==':
                    try:
                        num_value = float(value)
                        condition_mask = pd.to_numeric(col_data, errors='coerce') == num_value
                    except:
                        condition_mask = col_data.astype(str) == str(value)
                elif operator == '!=':
                    try:
                        num_value = float(value)
                        condition_mask = pd.to_numeric(col_data, errors='coerce') != num_value
                    except:
                        condition_mask = col_data.astype(str) != str(value)
                elif operator == '>':
                    try:
                        num_value = float(value)
                        condition_mask = pd.to_numeric(col_data, errors='coerce') > num_value
                    except:
                        condition_mask = pd.Series([False] * len(self.df))
                elif operator == '>=':
                    try:
                        num_value = float(value)
                        condition_mask = pd.to_numeric(col_data, errors='coerce') >= num_value
                    except:
                        condition_mask = pd.Series([False] * len(self.df))
                elif operator == '<':
                    try:
                        num_value = float(value)
                        condition_mask = pd.to_numeric(col_data, errors='coerce') < num_value
                    except:
                        condition_mask = pd.Series([False] * len(self.df))
                elif operator == '<=':
                    try:
                        num_value = float(value)
                        condition_mask = pd.to_numeric(col_data, errors='coerce') <= num_value
                    except:
                        condition_mask = pd.Series([False] * len(self.df))
                elif operator == 'contains':
                    condition_mask = col_data.astype(str).str.contains(str(value), na=False)
                elif operator == 'starts_with':
                    condition_mask = col_data.astype(str).str.startswith(str(value), na=False)
                elif operator == 'ends_with':
                    condition_mask = col_data.astype(str).str.endswith(str(value), na=False)
                else:
                    return {'success': False, 'error': f'不支持的操作符: {operator}'}
                
                mask = mask & condition_mask
            
            filtered_df = self.df[mask]
            return {
                'success': True,
                'original_count': len(self.df),
                'filtered_count': len(filtered_df),
                'data': filtered_df
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def export_excel(self, file_path: str, data: Optional[pd.DataFrame] = None) -> Dict[str, Any]:
        try:
            df_to_export = data if data is not None else self.df
            if df_to_export is None:
                return {'success': False, 'error': '没有数据可导出'}
            df_to_export.to_excel(file_path, index=False, engine='openpyxl')
            return {'success': True, 'row_count': len(df_to_export)}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def get_preview(self, rows: int = 10) -> Dict[str, Any]:
        if self.df is None:
            return {'success': False, 'error': '未加载数据'}
        return {
            'success': True,
            'columns': list(self.df.columns),
            'data': self.df.head(rows).to_dict('records'),
            'total_rows': len(self.df)
        }
