use reqwest::header::{HeaderMap, HeaderValue, USER_AGENT};use reqwest::Client;use select::document::Document;use select::predicate::{Class, Name};use std::fs::File;use std::io::{BufWriter, Write};use rand::Rng;use std::time::Duration;

#[tokio::main]async fn main() -> Result<(), Box<dyn std::error::Error>> {
    // 初始化HTTP客户端
    let client = Client::builder()
        .timeout(Duration::from_secs(10))
        .build()?;

    // 定义分类映射
    let category_map = vec![
        ("玄幻", "xuanhuan"),
        ("科幻", "kehuan"),
        ("仙侠", "xianxia"),
        ("奇幻", "qihuan"),
    ];

    // 定义用户代理列表
    let user_agents = vec![
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/90.0.4430.212 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/89.0.4389.128 Safari/537.36",
    ];

    // 打开CSV文件进行写入
    let file = File::create("qidian_hot_novels.csv")?;
    let mut writer = BufWriter::new(file);

    // 写入CSV表头
    writer.write_all(b"平台名称,分类,小说名,作者,小说简介\n")?;

    // 遍历所有分类
    for (category_name, category_id) in category_map {
        println!("开始爬取 {} 榜单...", category_name);

        // 随机选择一个用户代理
        let user_agent = user_agents[rand::thread_rng().gen_range(0..user_agents.len())];

        // 构建请求头
        let mut headers = HeaderMap::new();
        headers.insert(USER_AGENT, HeaderValue::from_str(user_agent)?);
        headers.insert("Referer", HeaderValue::from_str("https://www.qidian.com/")?);
        headers.insert("Accept", HeaderValue::from_str("text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8")?);
        headers.insert("Accept-Language", HeaderValue::from_str("zh-CN,zh;q=0.8,en-US;q=0.5,en;q=0.3")?);
        headers.insert("Connection", HeaderValue::from_str("keep-alive")?);
        headers.insert("Upgrade-Insecure-Requests", HeaderValue::from_str("1")?);

        // 构建分类URL
        let category_url = format!("https://www.qidian.com/rank/hotsales/?style=1&page=1&cat={}", category_id);

        // 发送HTTP GET请求
        let response = client.get(&category_url)
            .headers(headers)
            .send()
            .await?;

        // 检查响应状态码
        if !response.status().is_success() {
            println!("{} 榜单爬取失败，状态码: {}", category_name, response.status());
            continue;
        }

        // 读取响应内容
        let html = response.text().await?;

        // 解析HTML内容
        let document = Document::from(html.as_str());

        // 找到小说列表
        let mut novels = Vec::new();
        for item in document.find(Class("rank-item")) {
            // 获取小说名称
            let novel_name = item.find(Class("book-name")).next().map(|e| e.text()).unwrap_or_default();
            
            // 获取作者
            let author = item.find(Class("author")).next().map(|e| e.text()).unwrap_or_default();
            let author = author.split_whitespace().next().unwrap_or_default();

            // 获取小说简介
            let intro = item.find(Class("intro")).next().map(|e| e.text()).unwrap_or_default();

            // 添加到小说列表
            novels.push((category_name, novel_name, author, intro));
        }

        // 检查是否有小说
        if novels.is_empty() {
            println!("{} 榜单解析失败，没有找到小说", category_name);
            continue;
        }

        // 写入CSV文件
        for (category, novel_name, author, intro) in novels {
            // 转义CSV字段中的逗号和引号
            let novel_name = novel_name.replace('"', "\"").replace(',', "\\,");
            let author = author.replace('"', "\"").replace(',', "\\,");
            let intro = intro.replace('"', "\"").replace(',', "\\,");

            // 写入CSV行
            writer.write_all(format!("起点中文网,{},{},{},{}\n", category, novel_name, author, intro).as_bytes())?;
        }

        println!("{} 榜单爬取成功，共 {} 本小说", category_name, novels.len());

        // 随机延迟，避免反爬
        let delay = rand::thread_rng().gen_range(1000..3000);
        tokio::time::sleep(Duration::from_millis(delay)).await;
    }

    // 刷新CSV文件
    writer.flush()?;

    println!("所有榜单爬取完成");

    Ok(())
}
