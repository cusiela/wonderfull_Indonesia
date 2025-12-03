# import scrapy
# import json
# import os
# import re
# import hashlib
# from datetime import datetime
# from urllib.parse import urlparse, urljoin
# from bs4 import BeautifulSoup


# class IndonesiaTravelSpider(scrapy.Spider):
#     name = "indonesia_travel"
#     allowed_domains = ["indonesia.travel", "www.indonesia.travel", "dev.indonesia.travel"]
    
#     custom_settings = {
#         'FEEDS': {
#             'data/output/data_indonesia_travel.jsonl': {
#                 'format': 'jsonlines',
#                 'encoding': 'utf8',
#                 'overwrite': False,  # Append mode
#             },

#             'data/output/data_indonesia_travel.json': {
#                 'format': 'json',
#                 'encoding': 'utf8',
#                 'overwrite': True,
#                 'indent': 4
#             },
#         },
#         'DOWNLOAD_TIMEOUT': 60,
#         'RETRY_TIMES': 3,
#         'CONCURRENT_REQUESTS': 4,  # Bisa lebih tinggi karena tidak pakai Selenium
#         'DOWNLOAD_DELAY': 1,
#         'RANDOMIZE_DOWNLOAD_DELAY': True,
#         'LOG_LEVEL': 'INFO',
#         'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
#         'DEFAULT_REQUEST_HEADERS': {
#             'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
#             'Accept-Language': 'id-ID,id;q=0.9,en-US;q=0.8,en;q=0.7',
#         },
#         # Tidak perlu Selenium middleware
#         'DOWNLOADER_MIDDLEWARES': {
#             'scrapy.downloadermiddlewares.useragent.UserAgentMiddleware': None,
#             'scrapy.downloadermiddlewares.retry.RetryMiddleware': 90,
#             'scrapy.downloadermiddlewares.httpcompression.HttpCompressionMiddleware': 810,
#         },
#     }

#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
        
#         # Paths
#         self.base_dir = os.path.dirname(os.path.abspath(__file__))
#         self.project_root = os.path.abspath(os.path.join(self.base_dir, "../../.."))
#         self.progress_dir = os.path.join(self.project_root, "data", "progress")
#         self.output_dir = os.path.join(self.project_root, "data", "output")
#         self.config_dir = os.path.join(self.project_root, "config")
        
#         # Ensure directories exist
#         os.makedirs(self.progress_dir, exist_ok=True)
#         os.makedirs(self.output_dir, exist_ok=True)
        
#         # Files
#         self.progress_file = os.path.join(self.progress_dir, "progress_indonesia_travel.json")
#         self.output_file = os.path.join(self.output_dir, "data_indonesia_travel.jsonl")
        
#         # Load scraped URLs
#         self.scraped_urls = self.load_scraped_urls()
        
#         # Load progress
#         self.progress = self.load_progress()
        
#         # Stats
#         self.stats = {
#             'urls_found': 0,
#             'urls_scraped': 0,
#             'duplicates': 0,
#             'errors': 0
#         }
        
#         self.logger.info(f"[INIT] Loaded {len(self.scraped_urls)} existing URLs")

#     def load_scraped_urls(self):
#         """Load URLs yang sudah di-scrape dari file output"""
#         urls = set()
        
#         if os.path.exists(self.output_file):
#             try:
#                 with open(self.output_file, 'r', encoding='utf-8') as f:
#                     for line in f:
#                         try:
#                             data = json.loads(line.strip())
#                             if 'url' in data:
#                                 urls.add(data['url'])
#                         except:
#                             continue
#                 self.logger.info(f"[INIT] Loaded {len(urls)} URLs from existing data")
#             except Exception as e:
#                 self.logger.warning(f"[INIT] Could not load existing data: {e}")
        
#         return urls

#     def load_progress(self):
#         """Load progress"""
#         if os.path.exists(self.progress_file):
#             try:
#                 with open(self.progress_file, 'r', encoding='utf-8') as f:
#                     return json.load(f)
#             except:
#                 pass
        
#         return {
#             'urls_scraped': [],
#             'last_update': None
#         }

#     def save_progress(self):
#         """Save progress"""
#         try:
#             self.progress['last_update'] = datetime.now().isoformat()
#             with open(self.progress_file, 'w', encoding='utf-8') as f:
#                 json.dump(self.progress, f, indent=2)
#         except Exception as e:
#             self.logger.error(f"[PROGRESS] Failed to save: {e}")

#     def extract_urls_from_json(self, json_path):
#         """Extract URLs dari file JSON hasil Google search"""
#         urls = set()
        
#         try:
#             with open(json_path, 'r', encoding='utf-8') as f:
#                 data = json.load(f)
            
#             # Handle both list and single object
#             if isinstance(data, dict):
#                 data = [data]
            
#             for entry in data:
#                 organic_results = entry.get('organicResults', [])
#                 for result in organic_results:
#                     url = result.get('url', '')
#                     if url and 'indonesia.travel' in url:
#                         # Normalize URL
#                         clean_url = url.split('?')[0].split('#')[0].rstrip('/')
#                         # Filter hanya halaman konten
#                         if '/id/id/' in clean_url:
#                             urls.add(clean_url)
            
#             self.logger.info(f"[EXTRACT] Found {len(urls)} URLs from {json_path}")
            
#         except Exception as e:
#             self.logger.error(f"[EXTRACT] Error reading {json_path}: {e}")
        
#         return urls

#     def start_requests(self):
#         """Load URLs dari semua file JSON"""
#         all_urls = set()
        
#         # File JSON yang akan dibaca
#         json_files = [
#             'indonesiaTravel1.json',
#             'indonesiaTravel2.json',
#             'indonesiaTravel3.json',
#         ]
        
#         for json_file in json_files:
#             json_path = os.path.join(self.config_dir, json_file)
#             if os.path.exists(json_path):
#                 urls = self.extract_urls_from_json(json_path)
#                 all_urls.update(urls)
#             else:
#                 self.logger.warning(f"[INIT] File not found: {json_path}")
        
#         # Filter URLs yang sudah di-scrape
#         new_urls = [u for u in all_urls if u not in self.scraped_urls]
        
#         self.logger.info(f"[INIT] ========================================")
#         self.logger.info(f"[INIT] Total URLs found: {len(all_urls)}")
#         self.logger.info(f"[INIT] Already scraped: {len(self.scraped_urls)}")
#         self.logger.info(f"[INIT] Remaining: {len(new_urls)}")
#         self.logger.info(f"[INIT] ========================================")
        
#         self.stats['urls_found'] = len(all_urls)
        
#         for url in new_urls:
#             yield scrapy.Request(
#                 url=url,
#                 callback=self.parse_page,
#                 errback=self.handle_error,
#                 meta={'url': url}
#             )

#     def clean_text(self, text):
#         """Clean and normalize text"""
#         if not text:
#             return ""
#         # Remove extra whitespace
#         text = ' '.join(text.split())
#         # Remove special characters but keep punctuation
#         text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]', '', text)
#         return text.strip()

#     def extract_category_from_url(self, url):
#         """Extract kategori dari URL"""
#         parsed = urlparse(url)
#         path_parts = parsed.path.strip('/').split('/')
        
#         # Pattern: /id/id/explore-indonesia/... atau /id/id/travel-ideas/...
#         if len(path_parts) >= 3:
#             if 'explore-indonesia' in path_parts:
#                 return 'explore-indonesia'
#             elif 'travel-ideas' in path_parts:
#                 return 'travel-ideas'
#             elif 'trip-ideas' in path_parts:
#                 return 'trip-ideas'
#             elif 'destinations' in path_parts:
#                 return 'destinations'
        
#         return 'other'

#     def extract_region_from_url(self, url):
#         """Extract region dan sub-region dari URL"""
#         parsed = urlparse(url)
#         path_parts = parsed.path.strip('/').split('/')
        
#         region = ""
#         sub_region = ""
        
#         # Find position of main category
#         try:
#             if 'explore-indonesia' in path_parts:
#                 idx = path_parts.index('explore-indonesia')
#                 if len(path_parts) > idx + 1:
#                     region = path_parts[idx + 1].replace('-', ' ').title()
#                 if len(path_parts) > idx + 2:
#                     sub_region = path_parts[idx + 2].replace('-', ' ').title()
#             elif 'travel-ideas' in path_parts:
#                 idx = path_parts.index('travel-ideas')
#                 if len(path_parts) > idx + 1:
#                     region = path_parts[idx + 1].replace('-', ' ').title()
#         except:
#             pass
        
#         return region, sub_region

#     def generate_id(self, url):
#         """Generate unique ID dari URL"""
#         return hashlib.md5(url.encode()).hexdigest()[:12]

#     def parse_page(self, response):
#         """Parse halaman Indonesia Travel"""
#         url = response.meta.get('url', response.url)
        
#         # Skip jika sudah ada
#         if url in self.scraped_urls:
#             self.stats['duplicates'] += 1
#             return
        
#         self.logger.info(f"[PARSE] Processing: {url[:80]}...")
        
#         soup = BeautifulSoup(response.text, 'html.parser')
        
#         # Extract data
#         item = {
#             'id': self.generate_id(url),
#             'judul': '',
#             'url': url,
#             'kategori': self.extract_category_from_url(url),
#             'region': '',
#             'sub_region': '',
#             'konten': '',
#             'konten_sections': [],
#             'gambar': [],
#             'meta_description': '',
#             'tanggal_scrape': datetime.now().isoformat(),
#             'konteks_rag': ''
#         }
        
#         # Extract region
#         item['region'], item['sub_region'] = self.extract_region_from_url(url)
        
#         # ============================================================
#         # JUDUL
#         # ============================================================
#         # Try multiple selectors
#         title_selectors = [
#             ('h1#article-title', 'text'),
#             ('h1.title-section', 'text'),
#             ('h1', 'text'),
#             ('meta[property="og:title"]', 'content'),
#             ('title', 'text'),
#         ]
        
#         for selector, attr in title_selectors:
#             elem = soup.select_one(selector)
#             if elem:
#                 if attr == 'text':
#                     item['judul'] = self.clean_text(elem.get_text())
#                 else:
#                     item['judul'] = self.clean_text(elem.get(attr, ''))
#                 if item['judul']:
#                     break
        
#         # ============================================================
#         # META DESCRIPTION
#         # ============================================================
#         meta_selectors = [
#             'meta[name="description"]',
#             'meta[property="og:description"]',
#         ]
        
#         for selector in meta_selectors:
#             elem = soup.select_one(selector)
#             if elem and elem.get('content'):
#                 item['meta_description'] = self.clean_text(elem.get('content'))
#                 break
        
#         # ============================================================
#         # KONTEN - Handle berbagai struktur
#         # ============================================================
#         content_parts = []
        
#         # Struktur 1: Article content (#article-content)
#         article_content = soup.select_one('#article-content')
#         if article_content:
#             content_parts.extend(self.extract_content_from_element(article_content))
        
#         # Struktur 2: Main detail (#main-dtl)
#         main_dtl = soup.select_one('#main-dtl')
#         if main_dtl and not article_content:
#             content_parts.extend(self.extract_content_from_element(main_dtl))
        
#         # Struktur 3: Section explore (.s-explore)
#         s_explore = soup.select('.s-explore')
#         for section in s_explore:
#             content_parts.extend(self.extract_content_from_element(section))
        
#         # Struktur 4: Generic content sections
#         if not content_parts:
#             # Try common content containers
#             content_containers = soup.select('article, .content, .article-body, .post-content, main')
#             for container in content_containers:
#                 content_parts.extend(self.extract_content_from_element(container))
        
#         # Combine content
#         item['konten'] = '\n\n'.join([p for p in content_parts if p])
        
#         # ============================================================
#         # GAMBAR
#         # ============================================================
#         images = set()
        
#         # From content
#         for img in soup.select('img[src]'):
#             src = img.get('src', '')
#             if src and not self.is_icon_or_logo(src):
#                 full_url = urljoin(url, src)
#                 if 'indonesia.travel' in full_url or full_url.startswith('http'):
#                     images.add(full_url)
        
#         # From og:image
#         og_image = soup.select_one('meta[property="og:image"]')
#         if og_image and og_image.get('content'):
#             images.add(og_image.get('content'))
        
#         # From srcset
#         for img in soup.select('img[srcset]'):
#             srcset = img.get('srcset', '')
#             for part in srcset.split(','):
#                 src = part.strip().split()[0]
#                 if src and not self.is_icon_or_logo(src):
#                     full_url = urljoin(url, src)
#                     images.add(full_url)
        
#         item['gambar'] = list(images)[:20]  # Limit 20 images
        
#         # ============================================================
#         # RAG CONTEXT
#         # ============================================================
#         # Create summary untuk RAG
#         konten_preview = item['konten'][:500] if item['konten'] else item['meta_description']
        
#         item['konteks_rag'] = (
#             f"{item['judul']}. "
#             f"Kategori: {item['kategori']}. "
#             f"Lokasi: {item['region']}"
#             f"{', ' + item['sub_region'] if item['sub_region'] else ''}. "
#             f"{konten_preview}"
#         )[:1000]  # Limit RAG context
        
#         # Validate - skip jika tidak ada konten
#         if not item['judul'] and not item['konten']:
#             self.logger.warning(f"[PARSE] No content found: {url}")
#             self.stats['errors'] += 1
#             return
        
#         # Mark as scraped
#         self.scraped_urls.add(url)
#         self.progress['urls_scraped'].append(url)
#         self.stats['urls_scraped'] += 1
        
#         # Save progress periodically
#         if self.stats['urls_scraped'] % 10 == 0:
#             self.save_progress()
#             self.logger.info(f"[PROGRESS] Scraped: {self.stats['urls_scraped']} | Errors: {self.stats['errors']}")
        
#         yield item

#     def extract_content_from_element(self, element):
#         """Extract text content dari element, preserving structure"""
#         parts = []
        
#         # Process paragraphs
#         for p in element.find_all(['p', 'h2', 'h3', 'h4', 'li']):
#             text = self.clean_text(p.get_text())
#             if text and len(text) > 10:  # Skip very short text
#                 parts.append(text)
        
#         # If no paragraphs found, get all text
#         if not parts:
#             text = self.clean_text(element.get_text())
#             if text:
#                 parts.append(text)
        
#         return parts

#     def is_icon_or_logo(self, src):
#         """Check if image is icon or logo (skip these)"""
#         skip_patterns = [
#             'icon', 'logo', 'favicon', 'sprite', 'avatar',
#             'button', 'arrow', 'social', 'share', 'loading',
#             '.svg', 'pixel', 'tracking', 'analytics'
#         ]
#         src_lower = src.lower()
#         return any(pattern in src_lower for pattern in skip_patterns)

#     def handle_error(self, failure):
#         """Handle request errors"""
#         self.logger.error(f"[ERROR] Request failed: {failure.request.url}")
#         self.stats['errors'] += 1

#     def closed(self, reason):
#         """Spider closed"""
#         self.save_progress()
        
#         self.logger.info("")
#         self.logger.info("="*60)
#         self.logger.info("FINAL STATISTICS")
#         self.logger.info("="*60)
#         self.logger.info(f"URLs found: {self.stats['urls_found']}")
#         self.logger.info(f"URLs scraped: {self.stats['urls_scraped']}")
#         self.logger.info(f"Duplicates: {self.stats['duplicates']}")
#         self.logger.info(f"Errors: {self.stats['errors']}")
#         self.logger.info(f"Reason: {reason}")
#         self.logger.info("="*60)


import scrapy
import json
import os
import re
import hashlib
from datetime import datetime
from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup


class IndonesiaTravelSpider(scrapy.Spider):
    name = "indonesia_travel"
    allowed_domains = ["indonesia.travel", "www.indonesia.travel", "dev.indonesia.travel"]
    
    custom_settings = {
        'FEEDS': {
            'data/output/data_indonesia_travel.jsonl': {
                'format': 'jsonlines',
                'encoding': 'utf8',
                'overwrite': False,
            },

            'data/output/data_indonesia_travel.json': {
                'format': 'json',
                'encoding': 'utf8',
                'overwrite': True,
                'indent': 4
            }
        },
        'DOWNLOAD_TIMEOUT': 60,
        'RETRY_TIMES': 3,
        'CONCURRENT_REQUESTS': 4,
        'DOWNLOAD_DELAY': 1,
        'RANDOMIZE_DOWNLOAD_DELAY': True,
        'LOG_LEVEL': 'INFO',
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'DEFAULT_REQUEST_HEADERS': {
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'id-ID,id;q=0.9,en-US;q=0.8,en;q=0.7',
        },
        'DOWNLOADER_MIDDLEWARES': {
            'scrapy.downloadermiddlewares.useragent.UserAgentMiddleware': None,
            'scrapy.downloadermiddlewares.retry.RetryMiddleware': 90,
            'scrapy.downloadermiddlewares.httpcompression.HttpCompressionMiddleware': 810,
        },
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # ============================================================
        # PATH SESUAI STRUKTUR FOLDER
        # ============================================================
        # Struktur: INDONESIA_TRAVEL/src/crawler/spiders/indonesia_travel_spider.py
        # Project root: INDONESIA_TRAVEL/
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.project_root = os.path.abspath(os.path.join(self.base_dir, "../../.."))
        self.progress_dir = os.path.join(self.project_root, "data", "progress")
        self.output_dir = os.path.join(self.project_root, "data", "output")
        self.config_dir = os.path.join(self.project_root, "config")
        
        # Ensure directories exist
        os.makedirs(self.progress_dir, exist_ok=True)
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Files
        self.progress_file = os.path.join(self.progress_dir, "progress_indonesia_travel.json")
        self.output_file = os.path.join(self.output_dir, "data_indonesia_travel.jsonl")
        
        # Load scraped URLs
        self.scraped_urls = self.load_scraped_urls()
        
        # Load progress
        self.progress = self.load_progress()
        
        # Stats
        self.stats = {
            'urls_found': 0,
            'urls_scraped': 0,
            'duplicates': 0,
            'errors': 0
        }
        
        self.logger.info(f"[INIT] Project root: {self.project_root}")
        self.logger.info(f"[INIT] Config dir: {self.config_dir}")
        self.logger.info(f"[INIT] Output dir: {self.output_dir}")
        self.logger.info(f"[INIT] Loaded {len(self.scraped_urls)} existing URLs")

    def load_scraped_urls(self):
        """Load URLs yang sudah di-scrape dari file output"""
        urls = set()
        
        if os.path.exists(self.output_file):
            try:
                with open(self.output_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        try:
                            data = json.loads(line.strip())
                            if 'url' in data:
                                urls.add(data['url'])
                        except:
                            continue
                self.logger.info(f"[INIT] Loaded {len(urls)} URLs from existing data")
            except Exception as e:
                self.logger.warning(f"[INIT] Could not load existing data: {e}")
        
        return urls

    def load_progress(self):
        """Load progress"""
        if os.path.exists(self.progress_file):
            try:
                with open(self.progress_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        
        return {
            'urls_scraped': [],
            'last_update': None
        }

    def save_progress(self):
        """Save progress"""
        try:
            self.progress['last_update'] = datetime.now().isoformat()
            with open(self.progress_file, 'w', encoding='utf-8') as f:
                json.dump(self.progress, f, indent=2)
        except Exception as e:
            self.logger.error(f"[PROGRESS] Failed to save: {e}")

    def extract_urls_from_json(self, json_path):
        """Extract URLs dari file JSON hasil Google search"""
        urls = set()
        
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if isinstance(data, dict):
                data = [data]
            
            for entry in data:
                organic_results = entry.get('organicResults', [])
                for result in organic_results:
                    url = result.get('url', '')
                    if url and 'indonesia.travel' in url:
                        clean_url = url.split('?')[0].split('#')[0].rstrip('/')
                        if '/id/id/' in clean_url:
                            urls.add(clean_url)
            
            self.logger.info(f"[EXTRACT] Found {len(urls)} URLs from {os.path.basename(json_path)}")
            
        except Exception as e:
            self.logger.error(f"[EXTRACT] Error reading {json_path}: {e}")
        
        return urls

    def start_requests(self):
        """Load URLs dari semua file JSON"""
        all_urls = set()
        
        json_files = [
            'indonesiaTravel1.json',
            'indonesiaTravel2.json',
            'indonesiaTravel3.json',
        ]
        
        for json_file in json_files:
            json_path = os.path.join(self.config_dir, json_file)
            if os.path.exists(json_path):
                urls = self.extract_urls_from_json(json_path)
                all_urls.update(urls)
            else:
                self.logger.warning(f"[INIT] File not found: {json_path}")
        
        new_urls = [u for u in all_urls if u not in self.scraped_urls]
        
        self.logger.info(f"[INIT] ========================================")
        self.logger.info(f"[INIT] Total URLs found: {len(all_urls)}")
        self.logger.info(f"[INIT] Already scraped: {len(self.scraped_urls)}")
        self.logger.info(f"[INIT] Remaining: {len(new_urls)}")
        self.logger.info(f"[INIT] ========================================")
        
        self.stats['urls_found'] = len(all_urls)
        
        for url in new_urls:
            yield scrapy.Request(
                url=url,
                callback=self.parse_page,
                errback=self.handle_error,
                meta={'url': url}
            )

    def clean_text(self, text):
        """Clean and normalize text - hapus newline berlebih"""
        if not text:
            return ""
        
        # Remove special characters
        text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]', '', text)
        
        # Replace multiple newlines with single space
        text = re.sub(r'\n+', ' ', text)
        
        # Replace multiple spaces with single space
        text = re.sub(r'\s+', ' ', text)
        
        return text.strip()

    def clean_content(self, text):
        """Clean content - preserve paragraph structure tapi bersihkan noise"""
        if not text:
            return ""
        
        # Remove special characters
        text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]', '', text)
        
        # Normalize newlines - replace 3+ newlines with 2
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        # Replace single newlines (not paragraph breaks) with space
        # Keep double newlines as paragraph separator
        lines = text.split('\n\n')
        cleaned_lines = []
        for line in lines:
            # Clean each paragraph
            clean_line = re.sub(r'\s+', ' ', line).strip()
            if clean_line:
                cleaned_lines.append(clean_line)
        
        return ' '.join(cleaned_lines)

    def extract_category_from_url(self, url):
        """Extract kategori dari URL"""
        parsed = urlparse(url)
        path_parts = parsed.path.strip('/').split('/')
        
        if 'explore-indonesia' in path_parts:
            return 'explore-indonesia'
        elif 'travel-ideas' in path_parts:
            return 'travel-ideas'
        elif 'trip-ideas' in path_parts:
            return 'trip-ideas'
        elif 'destinations' in path_parts:
            return 'destinations'
        
        return 'other'

    def extract_region_from_url(self, url):
        """Extract region dan sub-region dari URL"""
        parsed = urlparse(url)
        path_parts = parsed.path.strip('/').split('/')
        
        region = ""
        sub_region = ""
        
        try:
            if 'explore-indonesia' in path_parts:
                idx = path_parts.index('explore-indonesia')
                if len(path_parts) > idx + 1:
                    region = path_parts[idx + 1].replace('-', ' ').title()
                if len(path_parts) > idx + 2:
                    sub_region = path_parts[idx + 2].replace('-', ' ').title()
            elif 'travel-ideas' in path_parts:
                idx = path_parts.index('travel-ideas')
                if len(path_parts) > idx + 1:
                    region = path_parts[idx + 1].replace('-', ' ').title()
                if len(path_parts) > idx + 2:
                    sub_region = path_parts[idx + 2].replace('-', ' ').title()
        except:
            pass
        
        return region, sub_region

    def generate_id(self, url):
        """Generate unique ID dari URL"""
        return hashlib.md5(url.encode()).hexdigest()[:12]

    def parse_page(self, response):
        """Parse halaman Indonesia Travel"""
        url = response.meta.get('url', response.url)
        
        if url in self.scraped_urls:
            self.stats['duplicates'] += 1
            return
        
        self.logger.info(f"[PARSE] Processing: {url[:80]}...")
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # ============================================================
        # STRUKTUR DATA - Simplified
        # ============================================================
        item = {
            'id': self.generate_id(url),
            'judul': '',
            'url': url,
            'kategori': self.extract_category_from_url(url),
            'region': '',
            'sub_region': '',
            'konten': '',
            'gambar': [],
            'tanggal_scrape': datetime.now().isoformat(),
            'konteks_rag': ''
        }
        
        item['region'], item['sub_region'] = self.extract_region_from_url(url)
        
        # ============================================================
        # JUDUL
        # ============================================================
        title_selectors = [
            ('h1#article-title', 'text'),
            ('h1.title-section', 'text'),
            ('h1', 'text'),
            ('meta[property="og:title"]', 'content'),
            ('title', 'text'),
        ]
        
        for selector, attr in title_selectors:
            elem = soup.select_one(selector)
            if elem:
                if attr == 'text':
                    item['judul'] = self.clean_text(elem.get_text())
                else:
                    item['judul'] = self.clean_text(elem.get(attr, ''))
                if item['judul']:
                    break
        
        # ============================================================
        # KONTEN - Cleaned dari newline noise
        # ============================================================
        content_parts = []
        
        # Struktur 1: Article content (#article-content)
        article_content = soup.select_one('#article-content')
        if article_content:
            content_parts.extend(self.extract_content_from_element(article_content))
        
        # Struktur 2: Main detail (#main-dtl)
        main_dtl = soup.select_one('#main-dtl')
        if main_dtl and not article_content:
            content_parts.extend(self.extract_content_from_element(main_dtl))
        
        # Struktur 3: Section explore (.s-explore)
        s_explore = soup.select('.s-explore')
        for section in s_explore:
            content_parts.extend(self.extract_content_from_element(section))
        
        # Struktur 4: Generic content
        if not content_parts:
            content_containers = soup.select('article, .content, .article-body, .post-content, main')
            for container in content_containers:
                content_parts.extend(self.extract_content_from_element(container))
        
        # Combine dan clean content
        raw_content = ' '.join([p for p in content_parts if p])
        item['konten'] = self.clean_content(raw_content)
        
        # ============================================================
        # GAMBAR - HANYA dari #section-hero
        # ============================================================
        images = []
        
        # Prioritas 1: Section hero
        section_hero = soup.select_one('#section-hero')
        if section_hero:
            # Get from picture > source
            for source in section_hero.select('picture source[srcset]'):
                srcset = source.get('srcset', '')
                if srcset:
                    img_url = urljoin(url, srcset.split()[0])
                    if img_url not in images:
                        images.append(img_url)
            
            # Get from picture > img
            for img in section_hero.select('picture img[src]'):
                src = img.get('src', '')
                if src:
                    img_url = urljoin(url, src)
                    if img_url not in images:
                        images.append(img_url)
            
            # Get from direct img
            for img in section_hero.select('img[src]'):
                src = img.get('src', '')
                if src:
                    img_url = urljoin(url, src)
                    if img_url not in images:
                        images.append(img_url)
        
        # Prioritas 2: Gambar di dalam konten artikel (bukan header/footer)
        if not images:
            article_content = soup.select_one('#article-content, #main-dtl, .s-explore')
            if article_content:
                for img in article_content.select('img[src]'):
                    src = img.get('src', '')
                    if src and self.is_content_image(src):
                        img_url = urljoin(url, src)
                        if img_url not in images:
                            images.append(img_url)
        
        # Prioritas 3: og:image sebagai fallback
        if not images:
            og_image = soup.select_one('meta[property="og:image"]')
            if og_image and og_image.get('content'):
                images.append(og_image.get('content'))
        
        item['gambar'] = images[:5]  # Limit 5 gambar relevan
        
        # ============================================================
        # RAG CONTEXT - Clean
        # ============================================================
        konten_preview = item['konten'][:500] if item['konten'] else ''
        
        lokasi = item['region']
        if item['sub_region']:
            lokasi += f", {item['sub_region']}"
        
        item['konteks_rag'] = self.clean_text(
            f"{item['judul']}. "
            f"Kategori: {item['kategori']}. "
            f"Lokasi: {lokasi}. "
            f"{konten_preview}"
        )[:1000]
        
        # Validate
        if not item['judul'] and not item['konten']:
            self.logger.warning(f"[PARSE] No content found: {url}")
            self.stats['errors'] += 1
            return
        
        # Mark as scraped
        self.scraped_urls.add(url)
        self.progress['urls_scraped'].append(url)
        self.stats['urls_scraped'] += 1
        
        # Save progress periodically
        if self.stats['urls_scraped'] % 10 == 0:
            self.save_progress()
            self.logger.info(f"[PROGRESS] Scraped: {self.stats['urls_scraped']} | Errors: {self.stats['errors']}")
        
        yield item

    def extract_content_from_element(self, element):
        """Extract text content dari element"""
        parts = []
        
        for p in element.find_all(['p', 'h2', 'h3', 'h4', 'li']):
            text = self.clean_text(p.get_text())
            if text and len(text) > 10:
                parts.append(text)
        
        if not parts:
            text = self.clean_text(element.get_text())
            if text:
                parts.append(text)
        
        return parts

    def is_content_image(self, src):
        """Check if image adalah content image (bukan icon/logo/flag)"""
        src_lower = src.lower()
        
        # Skip patterns
        skip_patterns = [
            'icon', 'logo', 'favicon', 'sprite', 'avatar',
            'button', 'arrow', 'social', 'share', 'loading',
            '.svg', 'pixel', 'tracking', 'analytics',
            'flag', 'flags',  # Skip flag images
            'brand-guideline', 'partnership', 'regulation',
            'general-information', 'e-booklet', 'latest-news'
        ]
        
        if any(pattern in src_lower for pattern in skip_patterns):
            return False
        
        # Must be from contentassets (actual content)
        if '/contentassets/' in src_lower:
            return True
        
        # Or has image extension
        if any(ext in src_lower for ext in ['.jpg', '.jpeg', '.png', '.webp']):
            return True
        
        return False

    def handle_error(self, failure):
        """Handle request errors"""
        self.logger.error(f"[ERROR] Request failed: {failure.request.url}")
        self.stats['errors'] += 1

    def closed(self, reason):
        """Spider closed"""
        self.save_progress()
        
        self.logger.info("")
        self.logger.info("="*60)
        self.logger.info("FINAL STATISTICS")
        self.logger.info("="*60)
        self.logger.info(f"URLs found: {self.stats['urls_found']}")
        self.logger.info(f"URLs scraped: {self.stats['urls_scraped']}")
        self.logger.info(f"Duplicates: {self.stats['duplicates']}")
        self.logger.info(f"Errors: {self.stats['errors']}")
        self.logger.info(f"Reason: {reason}")
        self.logger.info("="*60)