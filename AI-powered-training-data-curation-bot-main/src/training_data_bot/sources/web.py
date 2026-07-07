from playwright.sync_api import sync_playwright

def scrape_visible_text(url: str) -> str:
    """Scrape only visible text from a web page using Playwright."""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url, timeout=60000)
        # Extract visible text only
        text = page.inner_text("body")
        browser.close()
        return text
"""
Web content loader.

This module handles loading content from URLs and web pages using Decodo's
professional web scraping service with intelligent fallbacks.
"""

import asyncio
import re
from typing import Union, Optional, List, Tuple
import httpx
from bs4 import BeautifulSoup

from .base import BaseLoader
from ..core.models import Document, DocumentType
from ..core.exceptions import DocumentLoadError
from ..core.logging import LogContext, get_logger
from ..decodo import DecodoClient


class WebLoader(BaseLoader):
    """
    Loader for web content from URLs using Decodo's professional scraping service.
    
    Features:
    - Professional web scraping with Decodo API
    - Intelligent fallback to basic scraping
    - JavaScript rendering and dynamic content
    - Bypass bot detection and rate limiting
    - Clean text extraction from any website
    """

    def __init__(self, use_decodo: bool = True, **decodo_kwargs):
        """
        Initialize WebLoader with Decodo integration.
        
        Args:
            use_decodo: Whether to use Decodo for scraping (default: True)
            **decodo_kwargs: Additional arguments for Decodo client
        """
        super().__init__()
        self.supported_formats = [DocumentType.URL]
        self.logger = get_logger("web_loader")
        
        # Initialize Decodo client
        self.use_decodo = use_decodo
        self.decodo_client: Optional[DecodoClient] = None
        
        if self.use_decodo:
            try:
                self.decodo_client = DecodoClient()
                self.logger.info("🌐 WebLoader initialized with Decodo professional scraping")
            except Exception as e:
                self.logger.warning(f"Failed to initialize Decodo client: {e}")
                self.logger.info("🔄 WebLoader will use fallback scraping")
                self.use_decodo = False

    async def load_single(
        self,
        source: str,
        **kwargs
    ) -> Document:
        """
        Load content from a URL using Decodo's professional scraping.
        """
        if not isinstance(source, str) or not source.startswith(('http://', 'https://')):
            raise DocumentLoadError(f"Invalid URL: {source}")
        
        with LogContext("load_url", url=source, method="decodo" if self.use_decodo else "fallback"):
            try:
                # Try Decodo professional scraping first
                if self.use_decodo and self.decodo_client:
                    content, extraction_method = await self._fetch_with_decodo(source, **kwargs)
                else:
                    content, extraction_method = await self._fetch_with_fallback(source)
                
                # Validate extracted content
                content_length = len(content.strip()) if content else 0
                if not content or content_length < 200:
                    self.logger.warning(
                        f"⚠️ Extracted content from {source} is too short: {content_length} chars "
                        f"(minimum 200 required)"
                    )
                    raise DocumentLoadError(
                        "Input contains noisy web markup and no extractable educational content.",
                        file_path=source
                    )
                
                # Final Safety Check: Ensure no raw HTML leaked through
                # Check for common HTML tags that shouldn't be in plain text
                if "<!doctype" in content.lower() or "<html" in content.lower() or "<body" in content.lower():
                    self.logger.warning(f"⚠️ Raw HTML detected in final content for {source}. Force cleaning.")
                    content = self._extract_html_text(content)
                    
                    # Re-validate after forced cleaning
                    if not content or len(content.strip()) < 200:
                         raise DocumentLoadError(
                            "Input contains noisy web markup and no extractable educational content.",
                            file_path=source
                        )
                
                self.logger.debug(f"✅ Content validation passed: {content_length} characters extracted")
                
                # Extract title from content or URL
                title = self._extract_title(source, content)
                
                document = self.create_document(
                    title=title,
                    content=content,
                    source=source,
                    doc_type=DocumentType.URL,
                    extraction_method=extraction_method,
                )
                
                self.logger.info(f"✅ Successfully extracted {len(content)} characters of meaningful content from {source}")
                return document
                
            except Exception as e:
                self.logger.error(f"❌ Failed to load URL {source}: {e}")
                raise DocumentLoadError(
                    f"Failed to load URL: {source}",
                    file_path=source,
                    cause=e
                )

    async def _fetch_with_decodo(self, url: str, **kwargs) -> Tuple[str, str]:
        """Fetch content using Decodo's professional scraping service."""
        try:
            self.logger.debug(f"🌐 Using Decodo professional scraping for {url}")
            
            scrape_params = {
                "target": kwargs.get("target", "universal"),
                "locale": kwargs.get("locale", "en-us"),
                "geo": kwargs.get("geo", "United States"),
                "device_type": kwargs.get("device_type", "desktop"),
                "output_format": kwargs.get("output_format", "html")
            }
            
            result = await self.decodo_client.scrape_url(url, **scrape_params)
            
            if isinstance(result, dict):
                if "content" in result:
                    content = result["content"]
                    # Even if Decodo says it extracted content, double check for raw HTML leaking through
                    if content and ("<html" in content.lower() or "<body" in content.lower() or "<div" in content.lower()):
                        self.logger.info("⚠️ Raw HTML detected in Decodo content field, triggering mandatory cleaning")
                        raw_html = content  # Store raw HTML for title extraction
                        content = self._extract_html_text(content)
                    else:
                        raw_html = None
                    
                    if content and len(content.strip()) > 0:
                        self.logger.debug(f"✅ Decodo cleaned content: {len(content)} characters")
                        return content, "WebLoader.Decodo.Cleaned"
                
                if "html" in result or "data" in result:
                    html = result.get("html") or result.get("data", "")
                    if html:
                        content = self._extract_html_text(html)
                        self.logger.debug(f"✅ Extracted {len(content)} chars from Decodo HTML")
                        return content, "WebLoader.Decodo.HTML"
            
            return await self._fetch_with_fallback(url)
            
        except Exception as e:
            self.logger.warning(f"⚠️ Decodo scraping failed for {url}: {e}")
            return await self._fetch_with_fallback(url)

    async def _fetch_with_fallback(self, url: str) -> Tuple[str, str]:
        """Fallback method using basic HTTP scraping."""
        self.logger.debug(f"🔄 Using fallback scraping for {url}")
        
        # Enable redirects to handle 301/302
        async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
            response = await client.get(url, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            })
            response.raise_for_status()
            
            content_type = response.headers.get('content-type', '').lower()
            
            if 'text/html' in content_type:
                content = self._extract_html_text(response.text)
                return content, "WebLoader.Fallback.HTML"
            else:
                return response.text, "WebLoader.Fallback.Text"

    def _extract_html_text(self, html: str) -> str:
        """
        Extract semantically meaningful content from raw HTML (First Principles).
        """
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            # 1. DELETE noise aggressively (Tags)
            for tag in soup(["script", "style", "meta", "head", "noscript", "iframe", "svg", "canvas", "link", "video", "audio", "source"]):
                tag.decompose()
            
            for tag in soup.find_all(["nav", "footer", "header", "aside", "form", "button"]):
                tag.decompose()
                
            # Remove elements with specific roles
            for tag in soup.find_all(attrs={"role": ["navigation", "banner", "contentinfo", "search", "complementary", "dialog", "alert"]}):
                tag.decompose()
            
            # 2. TARGET the content
            # Try to find the most likely content container
            targets = [
                soup.find("main"),
                soup.find("article"),
                soup.find("div", id="mw-content-text"),
                soup.find("div", id="content"),
                soup.find("div", class_=re.compile(r'content|article|post|document-body|main-content', re.I))
            ]
            
            content_node = next((t for t in targets if t), soup.body or soup)
            
            # 3. Specific Noise Pruning (Classes/IDs)
            # Expanded pattern list
            ui_patterns = re.compile(
                r'share|social|comment|ads|advertisement|cookie|popup|modal|login|signup|cart|promo|banner|sidebar|widget|menu|navigation|nav|header|footer|related|recommend|crumb|breadcrumb|author-bio|newsletter',
                re.IGNORECASE
            )
            
            # Prune by class/id
            for tag in content_node.find_all(lambda t: t.get('class') or t.get('id')):
                class_list = tag.get('class', [])
                class_str = " ".join(class_list) if isinstance(class_list, list) else str(class_list)
                id_str = str(tag.get('id', ''))
                
                # If class or ID matches noise pattern
                if ui_patterns.search(class_str) or ui_patterns.search(id_str):
                    # Be careful not to remove the main content container itself if it has a generic name like "main-content"
                    # But "main-content" shouldn't match "menu" or "navigation" usually.
                    tag.decompose()
                    continue
                
                # Heuristic: Remove divs with many links and little text (likely link lists/menus)
                if tag.name == 'div' or tag.name == 'ul':
                    links = tag.find_all('a')
                    text_len = len(tag.get_text(strip=True))
                    if len(links) > 3 and text_len < 200:
                         link_text_len = sum(len(a.get_text(strip=True)) for a in links)
                         if link_text_len / (text_len + 1) > 0.6: # Mostly links
                             tag.decompose()

            # 4. Clean text
            text = content_node.get_text(separator=' ')
            text = re.sub(r'\[\d+\]', '', text)
            text = re.sub(r'[\r\n\t]+', ' ', text)
            text = re.sub(r'\s{2,}', ' ', text)
            text = text.strip()
            
            # 5. Semantic Validation
            if not self._is_content_meaningful(text):
                return ""
            
            return text
            
        except Exception as e:
            self.logger.error(f"HTML extraction failed: {e}")
            return ""

    def _is_content_meaningful(self, text: str) -> bool:
        """
        Validate if the extracted text is semantically meaningful.
        """
        # Minimum length check (relaxed from 500 to 200)
        if len(text) < 200:
            self.logger.debug(f"Content too short: {len(text)} chars (min 200)")
            return False
        
        # Word count check (at least 50 words)
        words = text.split()
        if len(words) < 50:
            self.logger.debug(f"Too few words: {len(words)} (min 50)")
            return False
            
        # Sentence check (relaxed from 3 to 2)
        sentences = [s for s in re.split(r'[.!?]+', text) if len(s.strip()) > 20]
        if len(sentences) < 2:
            self.logger.debug(f"Too few sentences: {len(sentences)} (min 2)")
            return False
            
        # Code character ratio (relaxed from 5% to 10% to allow technical content)
        code_chars = len(re.findall(r'[{}[\]<>/=]', text))
        code_ratio = code_chars / len(text) if len(text) > 0 else 0
        if code_ratio > 0.10:
            self.logger.debug(f"Too many code chars: {code_ratio:.1%} (max 10%)")
            return False
        
        self.logger.debug(f"Content validation passed: {len(text)} chars, {len(words)} words, {len(sentences)} sentences")
        return True

    def _extract_title(self, url: str, content: str) -> str:
        """Extract title from content or derive from URL."""
        try:
            soup = BeautifulSoup(content, 'html.parser')
            title_tag = soup.find('title')
            if title_tag and title_tag.text.strip():
                title = title_tag.text.strip()
                if len(title) > 100:
                    title = title[:97] + "..."
                return title
        except Exception:
            pass
        
        from urllib.parse import urlparse
        parsed = urlparse(url)
        domain = parsed.netloc.replace('www.', '')
        path = parsed.path.strip('/').replace('/', ' - ')
        
        return f"{domain}: {path}" if path else domain or url

    async def load_multiple_urls(
        self,
        urls: List[str],
        max_concurrent: int = 5,
        **kwargs
    ) -> List[Document]:
        """Load multiple URLs concurrently."""
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def load_with_semaphore(url: str) -> Optional[Document]:
            async with semaphore:
                try:
                    return await self.load_single(url, **kwargs)
                except Exception as e:
                    self.logger.error(f"Failed to load {url}: {e}")
                    return None
        
        tasks = [load_with_semaphore(url) for url in urls]
        results = await asyncio.gather(*tasks)
        
        return [doc for doc in results if isinstance(doc, Document)]

    async def close(self):
        """Clean up resources."""
        if self.decodo_client:
            await self.decodo_client.close()

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()