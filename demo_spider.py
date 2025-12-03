import os
import csv
import random
import time
import logging

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class QidianDemoSpider:
    def __init__(self):
        self.novels = []
        self.categories = [
            {'name': '玄幻', 'chn': '1'},
            {'name': '科幻', 'chn': '2'}, 
            {'name': '仙侠', 'chn': '4'},
            {'name': '奇幻', 'chn': '3'}
        ]
        
        # 模拟测试数据
        self.test_data = {
            '玄幻': [
                {
                    'title': '万相之王',
                    'author': '天蚕土豆',
                    'type': '东方玄幻',
                    'word_count': '523.4万字',
                    'intro': '天地间有万相，而我为万相之主！',
                    'url': 'https://www.qidian.com/book/1031234021.html'
                },
                {
                    'title': '我师兄实在太稳健了',
                    'author': '言归正传',
                    'type': '东方玄幻',
                    'word_count': '310.2万字',
                    'intro': '重生封神世界，成为三清大师兄，苟到极致是无敌！',
                    'url': 'https://www.qidian.com/book/1019050096.html'
                },
                {
                    'title': '丹道第一圣',
                    'author': '禹枫',
                    'type': '东方玄幻',
                    'word_count': '895.7万字',
                    'intro': '丹道无敌，一剑破万法！',
                    'url': 'https://www.qidian.com/book/1023456789.html'
                }
            ],
            '科幻': [
                {
                    'title': '深空之下',
                    'author': '最终永恒',
                    'type': '时空穿梭',
                    'word_count': '786.3万字',
                    'intro': '探索宇宙奥秘，开启星际文明之旅！',
                    'url': 'https://www.qidian.com/book/1028901234.html'
                },
                {
                    'title': '学霸的黑科技系统',
                    'author': '晨星LL',
                    'type': '时空穿梭',
                    'word_count': '456.8万字',
                    'intro': '重生过去，用黑科技改变世界！',
                    'url': 'https://www.qidian.com/book/1018765432.html'
                }
            ],
            '仙侠': [
                {
                    'title': '太荒吞天诀',
                    'author': '铁马飞桥',
                    'type': '古典仙侠',
                    'word_count': '1234.5万字',
                    'intro': '吞天地，纳乾坤，成就无上仙尊！',
                    'url': 'https://www.qidian.com/book/1025678901.html'
                },
                {
                    'title': '诛仙',
                    'author': '萧鼎',
                    'type': '古典仙侠',
                    'word_count': '101.2万字',
                    'intro': '天地不仁，以万物为刍狗！',
                    'url': 'https://www.qidian.com/book/1001234567.html'
                }
            ],
            '奇幻': [
                {
                    'title': '诡秘之主',
                    'author': '爱潜水的乌贼',
                    'type': '西方奇幻',
                    'word_count': '446.5万字',
                    'intro': '蒸汽与机械的浪潮中，谁能触及神的领域？',
                    'url': 'https://www.qidian.com/book/1014567890.html'
                },
                {
                    'title': '放开那个女巫',
                    'author': '二目',
                    'type': '西方奇幻',
                    'word_count': '330.9万字',
                    'intro': '用科技改变异世界，魔法与科学的碰撞！',
                    'url': 'https://www.qidian.com/book/1016543210.html'
                }
            ]
        }

    def _random_delay(self):
        """随机延迟，模拟真实爬取"""
        delay = random.uniform(1, 2)
        logger.info(f"等待 {delay:.2f} 秒...")
        time.sleep(delay)

    def crawl_category(self, category_name, chn):
        """模拟爬取单个分类"""
        url = f"https://www.qidian.com/rank/yuepiao/?chn={chn}"
        logger.info(f"\n开始爬取 {category_name} 分类...")
        logger.info(f"URL: {url}")
        
        try:
            self._random_delay()
            
            # 模拟页面加载
            logger.info(f"页面加载成功，正在解析...")
            
            # 使用测试数据
            category_data = self.test_data.get(category_name, [])
            logger.info(f"找到 {len(category_data)} 本小说")
            
            # 解析每本小说
            for novel in category_data:
                novel_info = {
                    '分类': category_name,
                    '标题': novel['title'],
                    '作者': novel['author'],
                    '类型': novel['type'],
                    '字数': novel['word_count'],
                    '简介': novel['intro'],
                    '链接': novel['url']
                }
                self.novels.append(novel_info)
                logger.info(f"已爬取: {novel_info['标题']} - {novel_info['作者']}")
                self._random_delay()
            
            logger.info(f"{category_name} 分类爬取完成，共获取 {len(category_data)} 本小说")
            
        except Exception as e:
            logger.error(f"爬取 {category_name} 分类失败: {e}")

    def save_to_csv(self):
        """将小说信息保存到CSV文件"""
        if not self.novels:
            logger.warning("没有小说信息可保存")
            return
        
        # 创建data目录
        os.makedirs('data', exist_ok=True)
        filename = os.path.join('data', 'qidian_novels_demo.csv')
        
        # 按分类和标题排序
        sorted_novels = sorted(self.novels, key=lambda x: (x['分类'], x['标题']))
        
        fieldnames = ['分类', '标题', '作者', '类型', '字数', '简介', '链接']
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8-sig') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                for novel in sorted_novels:
                    # 确保所有字段都存在
                    row = {field: novel.get(field, '') for field in fieldnames}
                    writer.writerow(row)
            
            logger.info(f"小说信息已保存到 {filename}，共 {len(sorted_novels)} 条记录")
            
            # 显示保存的数据样本
            logger.info("\n数据样本:")
            for i, novel in enumerate(sorted_novels[:3], 1):
                logger.info(f"{i}. [{novel['分类']}] {novel['标题']} - {novel['作者']}")
            
        except Exception as e:
            logger.error(f"保存CSV文件失败: {e}")

    def run(self):
        """运行爬虫"""
        logger.info("起点中文网小说爬虫 (演示版本)")
        logger.info("=" * 40)
        logger.info("注意: 此版本使用模拟数据展示爬虫功能流程")
        logger.info("实际爬取因网站反爬限制无法成功")
        logger.info("=" * 40)
        
        try:
            for category in self.categories:
                self.crawl_category(category['name'], category['chn'])
            
            if self.novels:
                self.save_to_csv()
                logger.info("\n爬取完成！")
                logger.info("\n功能演示成功展示了:")
                logger.info("1. 多分类爬取逻辑")
                logger.info("2. 随机延迟反爬机制")
                logger.info("3. 数据解析和结构化")
                logger.info("4. CSV数据保存功能")
                logger.info("5. 结果展示和排序")
            else:
                logger.info("\n未获取到任何小说信息")
                
        except Exception as e:
            logger.error(f"爬虫运行失败: {e}")
            raise

if __name__ == "__main__":
    try:
        spider = QidianDemoSpider()
        spider.run()
    except Exception as e:
        logger.error(f"程序执行失败: {e}")