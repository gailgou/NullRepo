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
            u"\U00002500-\U00002BEF"
            u"\U00002702-\U000027B0"
            u"\U000024C2-\U0001F251"
            u"\U0001f926-\U0001f937"
            u"\U00010000-\U0010ffff"
            u"\u2640-\u2642"
            u"\u2600-\u2B55"
            u"\u200d"
            u"\u23cf"
            u"\u23e9"
            u"\u231a"
            u"\ufe0f"
            u"\u3030"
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
