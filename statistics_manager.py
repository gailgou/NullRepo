from budget_manager import BudgetManager
from typing import List, Dict, Optional, Tuple
from datetime import datetime
import csv
import os


class StatisticsManager:
    def __init__(self, budget_manager: BudgetManager = None):
        self.bm = budget_manager or BudgetManager()

    def generate_text_pie_chart(self, year: int, month: int, 
                                 width: int = 50) -> str:
        categories = self.bm.get_category_breakdown(year, month)
        if not categories:
            return "暂无消费数据"

        total = sum(cat['total_amount'] for cat in categories)
        if total == 0:
            return "暂无消费数据"

        chart_lines = [
            f"{'='*width}",
            f"{year}年{month}月 消费类别占比",
            f"{'='*width}",
            f"总支出: ¥{total:.2f}",
            f"{'-'*width}"
        ]

        for cat in categories:
            amount = cat['total_amount']
            percentage = (amount / total) * 100
            bar_length = int((percentage / 100) * (width - 20))
            bar = '█' * bar_length + '░' * (width - 20 - bar_length)
            
            chart_lines.append(
                f"{cat['name']:<8} {bar} {percentage:5.1f}% (¥{amount:,.2f})"
            )

        chart_lines.append(f"{'='*width}")
        return '\n'.join(chart_lines)

    def generate_text_bar_chart(self, year: int, month: int,
                                 width: int = 60) -> str:
        categories = self.bm.get_category_breakdown(year, month)
        if not categories:
            return "暂无消费数据"

        max_amount = max(cat['total_amount'] for cat in categories)
        if max_amount == 0:
            return "暂无消费数据"

        chart_lines = [
            f"{'='*width}",
            f"{year}年{month}月 各类别消费金额",
            f"{'='*width}"
        ]

        for cat in categories:
            amount = cat['total_amount']
            bar_length = int((amount / max_amount) * (width - 25))
            bar = '■' * bar_length
            
            chart_lines.append(
                f"{cat['name']:>8} | {bar:<{width-25}} ¥{amount:>10,.2f}"
            )

        chart_lines.append(f"{'='*width}")
        return '\n'.join(chart_lines)

    def compare_months(self, months: List[Tuple[int, int]]) -> str:
        if len(months) < 2:
            return "需要至少两个月的数据进行对比"

        width = 70
        comparison_lines = [
            f"{'='*width}",
            "月度支出对比分析",
            f"{'='*width}"
        ]

        headers = ["项目"]
        for year, month in months:
            headers.append(f"{year}年{month}月")
        
        header_line = f"{headers[0]:<15}"
        for h in headers[1:]:
            header_line += f"{h:>18}"
        comparison_lines.append(header_line)
        comparison_lines.append(f"{'-'*width}")

        summaries = []
        for year, month in months:
            summary = self.bm.get_monthly_summary(year, month)
            summaries.append(summary)

        metrics = [
            ("总预算", "total_budget"),
            ("固定支出", "total_fixed_expenses"),
            ("日常支出", "total_daily_expenses"),
            ("总支出", "total_expenses"),
            ("剩余预算", "remaining_budget"),
            ("预算使用率", "budget_utilization")
        ]

        for display_name, key in metrics:
            line = f"{display_name:<15}"
            for i, summary in enumerate(summaries):
                if summary and key in summary:
                    value = summary[key]
                    if key == "budget_utilization":
                        line += f"{value:>16.1f}%"
                    else:
                        line += f"¥{value:>16,.2f}"
                else:
                    line += f"{'--':>18}"
            comparison_lines.append(line)

        comparison_lines.append(f"{'-'*width}")
        comparison_lines.append("消费类别对比:")
        comparison_lines.append(f"{'-'*width}")

        all_categories = set()
        category_data = {}
        for i, (year, month) in enumerate(months):
            cats = self.bm.get_category_breakdown(year, month)
            category_data[i] = {cat['name']: cat['total_amount'] for cat in cats}
            all_categories.update([cat['name'] for cat in cats])

        for cat_name in sorted(all_categories):
            line = f"{cat_name:<15}"
            for i in range(len(months)):
                amount = category_data[i].get(cat_name, 0)
                if amount > 0:
                    line += f"¥{amount:>16,.2f}"
                else:
                    line += f"{'--':>18}"
            comparison_lines.append(line)

        comparison_lines.append(f"{'='*width}")
        return '\n'.join(comparison_lines)

    def detect_anomalies(self, year: int, month: int, 
                         threshold_percentage: float = 150.0) -> List[Dict]:
        anomalies = []
        
        current_cats = self.bm.get_category_breakdown(year, month)
        if not current_cats:
            return anomalies

        available_months = self.bm.get_available_months()
        previous_months = [
            (y, m) for y, m in available_months 
            if (y < year) or (y == year and m < month)
        ][:3]

        if not previous_months:
            return anomalies

        historical_averages = {}
        for cat_name in [cat['name'] for cat in current_cats]:
            total = 0
            count = 0
            for prev_year, prev_month in previous_months:
                prev_cats = self.bm.get_category_breakdown(prev_year, prev_month)
                for pc in prev_cats:
                    if pc['name'] == cat_name:
                        total += pc['total_amount']
                        count += 1
                        break
            if count > 0:
                historical_averages[cat_name] = total / count

        for cat in current_cats:
            cat_name = cat['name']
            current_amount = cat['total_amount']
            
            if cat_name in historical_averages:
                avg_amount = historical_averages[cat_name]
                if avg_amount > 0:
                    percentage = (current_amount / avg_amount) * 100
                    if percentage > threshold_percentage:
                        anomalies.append({
                            'category': cat_name,
                            'current_amount': current_amount,
                            'historical_average': avg_amount,
                            'percentage': percentage,
                            'message': f"警告：{cat_name}类别支出异常！当前: ¥{current_amount:.2f}，历史均: ¥{avg_amount:.2f}，超出{percentage-100:.1f}%"
                        })

        return anomalies

    def export_monthly_report(self, year: int, month: int, 
                              export_path: str = None) -> str:
        if export_path is None:
            export_path = os.path.join(
                os.path.dirname(__file__), 
                f"monthly_report_{year}_{month:02d}.csv"
            )

        summary = self.bm.get_monthly_summary(year, month)
        categories = self.bm.get_category_breakdown(year, month)
        transactions = self.bm.get_transactions(year, month)
        fixed_expenses = self.bm.get_fixed_expenses(year, month)

        with open(export_path, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)
            
            writer.writerow([f"{year}年{month}月 月度预算报告"])
            writer.writerow([])
            
            writer.writerow(["一、预算概览"])
            writer.writerow(["项目", "金额 (¥)", "备注"])
            writer.writerow(["总预算", summary.get('total_budget', 0)])
            writer.writerow(["固定支出总额", summary.get('total_fixed_expenses', 0)])
            writer.writerow(["日常支出总额", summary.get('total_daily_expenses', 0)])
            writer.writerow(["总支出", summary.get('total_expenses', 0)])
            writer.writerow(["剩余预算", summary.get('remaining_budget', 0)])
            writer.writerow(["预算使用率", f"{summary.get('budget_utilization', 0):.1f}%"])
            writer.writerow([])
            
            writer.writerow(["二、固定支出明细"])
            writer.writerow(["支出名称", "金额 (¥)", "类别", "是否固定"])
            for fe in fixed_expenses:
                writer.writerow([
                    fe['name'], 
                    fe['amount'], 
                    fe.get('category_name', '-'),
                    "是" if fe['is_recurring'] else "否"
                ])
            writer.writerow([])
            
            writer.writerow(["三、消费类别统计"])
            writer.writerow(["类别", "金额 (¥)", "交易笔数"])
            for cat in categories:
                writer.writerow([cat['name'], cat['total_amount'], cat['transaction_count']])
            writer.writerow([])
            
            writer.writerow(["四、交易明细"])
            writer.writerow(["日期", "金额 (¥)", "描述", "类别"])
            for t in transactions:
                writer.writerow([
                    t['transaction_date'],
                    t['amount'],
                    t['description'] or '-',
                    t.get('category_name', '未分类')
                ])

        return export_path

    def generate_full_report_text(self, year: int, month: int) -> str:
        width = 70
        report_lines = [
            f"{'='*width}",
            f"{' '*20}{year}年{month}月 月度预算报告",
            f"{'='*width}",
            f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"{'-'*width}"
        ]

        summary = self.bm.get_monthly_summary(year, month)
        if summary:
            report_lines.extend([
                "",
                "【一、预算概览】",
                f"{'-'*width}",
                f"  总预算:        ¥{summary.get('total_budget', 0):>15,.2f}",
                f"  固定支出:      ¥{summary.get('total_fixed_expenses', 0):>15,.2f}",
                f"  日常支出:      ¥{summary.get('total_daily_expenses', 0):>15,.2f}",
                f"{'-'*width}",
                f"  总支出:        ¥{summary.get('total_expenses', 0):>15,.2f}",
                f"  剩余预算:      ¥{summary.get('remaining_budget', 0):>15,.2f}",
                f"  预算使用率:    {summary.get('budget_utilization', 0):>14,.1f}%",
            ])

        budget_status = self.bm.check_budget_status(year, month)
        report_lines.extend([
            "",
            "【二、预算状态】",
            f"{'-'*width}",
            f"  {budget_status.get('message', '未知状态')}",
        ])

        anomalies = self.detect_anomalies(year, month)
        if anomalies:
            report_lines.extend([
                "",
                "【三、异常预警】",
                f"{'-'*width}",
            ])
            for anomaly in anomalies:
                report_lines.append(f"  ⚠️  {anomaly['message']}")
        else:
            report_lines.extend([
                "",
                "【三、异常预警】",
                f"{'-'*width}",
                "  ✓ 未检测到支出异常",
            ])

        report_lines.extend([
            "",
            "【四、类别占比分析】",
            f"{'-'*width}",
        ])
        pie_chart = self.generate_text_pie_chart(year, month, width-2)
        report_lines.extend(["  " + line for line in pie_chart.split('\n')])

        fixed_expenses = self.bm.get_fixed_expenses(year, month)
        if fixed_expenses:
            report_lines.extend([
                "",
                "【五、固定支出明细】",
                f"{'-'*width}",
                f"  {'名称':<15} {'金额':>12} {'类别':<10}",
                f"  {'-'*15} {'-'*12} {'-'*10}",
            ])
            for fe in fixed_expenses:
                report_lines.append(
                    f"  {fe['name']:<15} ¥{fe['amount']:>10,.2f} {fe.get('category_name', '-'):<10}"
                )

        transactions = self.bm.get_transactions(year, month)
        if transactions:
            report_lines.extend([
                "",
                "【六、最近交易记录】",
                f"{'-'*width}",
                f"  {'日期':<12} {'金额':>10} {'类别':<8} {'描述'}",
                f"  {'-'*12} {'-'*10} {'-'*8} {'-'*20}",
            ])
            for t in transactions[:15]:
                desc = (t['description'] or '-')[:20]
                report_lines.append(
                    f"  {t['transaction_date']:<12} ¥{t['amount']:>8,.2f} {t.get('category_name', '未分类'):<8} {desc}"
                )
            if len(transactions) > 15:
                report_lines.append(f"  ... 还有 {len(transactions)-15} 条记录")

        report_lines.extend([
            "",
            f"{'='*width}",
            "报告结束",
            f"{'='*width}"
        ])

        return '\n'.join(report_lines)
