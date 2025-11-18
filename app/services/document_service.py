# 文档处理服务

import re
import uuid
import httpx
import random
import asyncio
from typing import Dict, Any, Tuple, Optional
from datetime import datetime, timedelta
from loguru import logger
from urllib.parse import urlparse


# 临时文档存储（生产环境应使用Redis）
_document_cache: Dict[str, Dict[str, Any]] = {}


# User-Agent 池（轮换使用，避免被识别）
USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
]


class DocumentService:
    """文档处理服务"""
    
    def __init__(self):
        self.cache_ttl = timedelta(hours=1)  # 文档缓存1小时
        self.max_retries = 3  # 最大重试次数
        self.retry_delay = 2  # 重试延迟（秒）
    
    def _get_random_user_agent(self) -> str:
        """获取随机 User-Agent"""
        return random.choice(USER_AGENTS)
    
    def _build_headers(self, url: str, referer: Optional[str] = None) -> Dict[str, str]:
        """
        构建请求头
        
        Args:
            url: 目标URL
            referer: 来源URL（可选）
        
        Returns:
            请求头字典
        """
        parsed_url = urlparse(url)
        domain = parsed_url.netloc
        
        headers = {
            'User-Agent': self._get_random_user_agent(),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none' if not referer else 'same-origin',
            'Sec-Fetch-User': '?1',
            'Cache-Control': 'max-age=0',
            'DNT': '1'  # Do Not Track
        }
        
        # 添加 Referer（某些网站需要）
        if referer:
            headers['Referer'] = referer
        else:
            # 使用网站主页作为 Referer
            headers['Referer'] = f"{parsed_url.scheme}://{domain}/"
        
        # 针对特定网站的优化
        if 'zhihu.com' in domain:
            headers['Origin'] = f"{parsed_url.scheme}://{domain}"
            headers['X-Requested-With'] = 'XMLHttpRequest'
        elif 'weixin.qq.com' in domain or 'mp.weixin.qq.com' in domain:
            headers['Accept'] = 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8'
        
        return headers
    
    def generate_document_id(self) -> str:
        """生成文档ID"""
        return f"doc_{uuid.uuid4().hex[:10]}"
    
    def detect_language(self, text: str) -> str:
        """检测语言"""
        # 简单的语言检测：检查中文字符比例
        chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
        total_chars = len(text)
        
        if chinese_chars / total_chars > 0.3:
            return "zh-CN"
        return "en-US"
    
    def detect_document_type(self, text: str) -> str:
        """检测文档类型"""
        # 关键词检测
        if any(keyword in text for keyword in ['摘要', '关键词', '引言', '参考文献', 'Abstract', 'Keywords']):
            return "academic_paper"
        elif any(keyword in text for keyword in ['新闻', '报道', '记者', '本报讯']):
            return "news"
        elif any(keyword in text for keyword in ['教程', '步骤', '如何', 'Tutorial', 'How to']):
            return "tutorial"
        elif any(keyword in text for keyword in ['报告', '分析', '数据', 'Report', 'Analysis']):
            return "report"
        else:
            return "general"
    
    def _extract_main_content(self, html: str) -> Tuple[str, str]:
        """
        智能提取网页正文内容
        
        Args:
            html: HTML内容
            
        Returns:
            Tuple[标题, 正文内容]
        """
        # 提取标题
        title_match = re.search(r'<title>(.*?)</title>', html, re.IGNORECASE | re.DOTALL)
        title = title_match.group(1).strip() if title_match else "无标题"
        title = re.sub(r'<[^>]+>', '', title)  # 清理标题中的HTML标签
        
        # 移除 script 和 style 标签
        text = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL | re.IGNORECASE)
        text = re.sub(r'<style[^>]*>.*?</style>', '', text, flags=re.DOTALL | re.IGNORECASE)
        
        # 移除导航、侧边栏、页脚等不相关内容
        text = re.sub(r'<nav[^>]*>.*?</nav>', '', text, flags=re.DOTALL | re.IGNORECASE)
        text = re.sub(r'<header[^>]*>.*?</header>', '', text, flags=re.DOTALL | re.IGNORECASE)
        text = re.sub(r'<footer[^>]*>.*?</footer>', '', text, flags=re.DOTALL | re.IGNORECASE)
        text = re.sub(r'<aside[^>]*>.*?</aside>', '', text, flags=re.DOTALL | re.IGNORECASE)
        
        # 尝试提取 article 或 main 标签的内容
        article_match = re.search(r'<article[^>]*>(.*?)</article>', text, re.DOTALL | re.IGNORECASE)
        if article_match:
            text = article_match.group(1)
        else:
            main_match = re.search(r'<main[^>]*>(.*?)</main>', text, re.DOTALL | re.IGNORECASE)
            if main_match:
                text = main_match.group(1)
        
        # 移除所有HTML标签
        text = re.sub(r'<[^>]+>', ' ', text)
        
        # 清理多余的空白
        text = re.sub(r'&nbsp;', ' ', text)
        text = re.sub(r'&[a-z]+;', ' ', text)  # 移除HTML实体
        text = re.sub(r'\s+', ' ', text).strip()
        
        # 按句子分割，过滤短句和无意义内容
        sentences = []
        for sentence in re.split(r'[。！？\n.!?]', text):
            sentence = sentence.strip()
            # 过滤太短的句子和可能是导航/菜单的内容
            if len(sentence) > 20 and not re.match(r'^(首页|关于|联系|登录|注册|搜索|分享).*', sentence):
                sentences.append(sentence)
        
        # 重组文本
        content = '。'.join(sentences)
        
        return title, content
    
    def calculate_statistics(self, text: str) -> Dict[str, Any]:
        """计算文档统计信息"""
        # 总字符数
        total_chars = len(text)
        
        # 总词数（中文按字数，英文按单词数）
        language = self.detect_language(text)
        if language == "zh-CN":
            # 中文：去除标点符号后的字数
            chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
            total_words = chinese_chars
        else:
            # 英文：单词数
            words = re.findall(r'\b\w+\b', text)
            total_words = len(words)
        
        # 段落数
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
        total_paragraphs = len(paragraphs)
        
        # 预计阅读时间（中文：400字/分钟，英文：250词/分钟）
        reading_speed = 400 if language == "zh-CN" else 250
        estimated_read_time = int((total_words / reading_speed) * 60)  # 秒
        
        return {
            "total_chars": total_chars,
            "total_words": total_words,
            "total_paragraphs": total_paragraphs,
            "language": language,
            "estimated_read_time": estimated_read_time
        }
    
    def parse_text(self, text: str) -> Tuple[str, Dict[str, Any]]:
        """
        解析文本
        
        Returns:
            Tuple[文档ID, 文档信息]
        """
        doc_id = self.generate_document_id()
        
        # 清理文本
        text = text.strip()
        
        # 计算统计信息
        statistics = self.calculate_statistics(text)
        
        # 检测文档类型
        detected_type = self.detect_document_type(text)
        
        # 生成预览
        preview = text[:500] + ("..." if len(text) > 500 else "")
        
        # 存储到缓存
        doc_info = {
            "document_id": doc_id,
            "content": text,
            "statistics": statistics,
            "detected_type": detected_type,
            "preview": preview,
            "created_at": datetime.now(),
            "expires_at": datetime.now() + self.cache_ttl
        }
        
        _document_cache[doc_id] = doc_info
        
        logger.info(f"Parsed document {doc_id}: {statistics['total_words']} words, type: {detected_type}")
        
        return doc_id, doc_info
    
    async def fetch_url_content(self, url: str, extract_mode: str = "article") -> Dict[str, Any]:
        """
        抓取URL内容（带重试机制）
        
        Args:
            url: URL地址
            extract_mode: 提取模式 article/full
            
        Returns:
            文档信息
        """
        last_error = None
        
        for attempt in range(self.max_retries):
            try:
                # 添加随机延迟（避免请求过快）
                if attempt > 0:
                    delay = self.retry_delay * (attempt + random.uniform(0.5, 1.5))
                    logger.info(f"Retry {attempt + 1}/{self.max_retries} after {delay:.1f}s delay")
                    await asyncio.sleep(delay)
                
                # 构建请求头
                headers = self._build_headers(url)
                
                # 创建HTTP客户端（增加超时时间，启用自动重定向）
                async with httpx.AsyncClient(
                    timeout=httpx.Timeout(30.0, connect=10.0),
                    follow_redirects=True,
                    limits=httpx.Limits(max_keepalive_connections=5, max_connections=10)
                ) as client:
                    logger.info(f"Fetching URL: {url} (attempt {attempt + 1})")
                    response = await client.get(str(url), headers=headers)
                    response.raise_for_status()
                    
                    # 检测编码
                    if response.encoding == 'ISO-8859-1':
                        # 尝试从HTML中检测编码
                        encoding_match = re.search(
                            r'<meta[^>]+charset=["\']?([^"\'>\s]+)',
                            response.text[:1000],
                            re.IGNORECASE
                        )
                        if encoding_match:
                            response.encoding = encoding_match.group(1)
                        else:
                            response.encoding = 'utf-8'
                    
                    html = response.text
                    
                    # 使用智能内容提取
                    title, content = self._extract_main_content(html)
                    
                    # 如果提取的内容太短，可能提取失败，尝试全文提取
                    if len(content) < 100:
                        logger.warning(f"Extracted content too short ({len(content)} chars), trying full mode")
                        # 简单的全文提取
                        text = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL | re.IGNORECASE)
                        text = re.sub(r'<style[^>]*>.*?</style>', '', text, flags=re.DOTALL | re.IGNORECASE)
                        text = re.sub(r'<[^>]+>', ' ', text)
                        text = re.sub(r'\s+', ' ', text).strip()
                        content = text
                    
                    # 限制内容长度（避免过长）
                    if len(content) > 50000:
                        content = content[:50000] + "..."
                        logger.info(f"Content truncated to 50000 chars")
                    
                    # 生成文档ID并存储
                    doc_id, doc_info = self.parse_text(content)
                    
                    # 添加额外信息
                    doc_info['url'] = str(url)
                    doc_info['title'] = title
                    doc_info['author'] = None
                    doc_info['publish_date'] = None
                    
                    logger.info(f"Successfully fetched URL: {url}, content length: {len(content)}")
                    
                    return doc_info
            
            except httpx.HTTPStatusError as e:
                status_code = e.response.status_code
                last_error = e
                
                logger.warning(f"HTTP {status_code} error on attempt {attempt + 1}: {url}")
                
                # 对于某些错误码，不重试
                if status_code in [404, 410]:  # Not Found, Gone
                    raise ValueError("页面不存在（404）：请检查URL是否正确")
                elif status_code == 401:  # Unauthorized
                    raise ValueError("需要身份验证（401）：该页面需要登录访问")
                elif status_code == 403 and attempt >= self.max_retries - 1:
                    # 403在最后一次尝试时才抛出
                    raise ValueError("访问被拒绝（403）：该网站限制了爬虫访问，建议使用浏览器手动复制内容")
                elif status_code == 429:  # Too Many Requests
                    # 请求过于频繁，增加等待时间
                    await asyncio.sleep(5)
                    continue
                elif status_code >= 500:  # Server Error
                    # 服务器错误，可以重试
                    continue
                else:
                    # 其他错误，继续重试
                    continue
            
            except httpx.TimeoutException as e:
                last_error = e
                logger.warning(f"Timeout on attempt {attempt + 1}: {url}")
                if attempt >= self.max_retries - 1:
                    raise ValueError("URL访问超时（多次尝试失败）：请检查网络连接或稍后重试")
                continue
            
            except httpx.ConnectError as e:
                last_error = e
                logger.warning(f"Connection error on attempt {attempt + 1}: {url}")
                if attempt >= self.max_retries - 1:
                    raise ValueError("无法连接到目标网站：请检查URL是否正确或网络连接")
                continue
            
            except Exception as e:
                last_error = e
                logger.error(f"Unexpected error on attempt {attempt + 1}: {e}", exc_info=True)
                if attempt >= self.max_retries - 1:
                    raise ValueError(f"抓取URL失败: {str(e)}")
                continue
        
        # 所有重试都失败
        if last_error:
            if isinstance(last_error, httpx.HTTPStatusError):
                raise ValueError(f"抓取失败（HTTP {last_error.response.status_code}）：已尝试 {self.max_retries} 次")
            else:
                raise ValueError(f"抓取失败：{str(last_error)}")
        else:
            raise ValueError("抓取失败：未知错误")
    
    def get_document(self, doc_id: str) -> Dict[str, Any]:
        """获取文档"""
        doc_info = _document_cache.get(doc_id)
        
        if not doc_info:
            raise ValueError("文档不存在或已过期")
        
        # 检查是否过期
        if datetime.now() > doc_info['expires_at']:
            del _document_cache[doc_id]
            raise ValueError("文档已过期")
        
        return doc_info
    
    def cleanup_expired_documents(self):
        """清理过期文档"""
        now = datetime.now()
        expired_ids = [
            doc_id for doc_id, doc_info in _document_cache.items()
            if now > doc_info['expires_at']
        ]
        
        for doc_id in expired_ids:
            del _document_cache[doc_id]
        
        if expired_ids:
            logger.info(f"Cleaned up {len(expired_ids)} expired documents")


# 全局实例
document_service = DocumentService()

