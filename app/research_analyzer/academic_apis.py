import asyncio
import aiohttp
import arxiv
from typing import List, Dict, Any, Optional
from scholarly import scholarly
from loguru import logger
from config.settings import settings
import time
from datetime import datetime


class SemanticScholarAPI:
    def __init__(self):
        self.base_url = "https://api.semanticscholar.org/graph/v1"
        self.api_key = settings.semantic_scholar_api_key
        self.session = None
    
    async def __aenter__(self):
        headers = {
            'User-Agent': settings.user_agent
        }
        if self.api_key:
            headers['x-api-key'] = self.api_key
            
        self.session = aiohttp.ClientSession(headers=headers)
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def search_author_by_name(self, name: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search for authors by name"""
        try:
            url = f"{self.base_url}/author/search"
            params = {
                'query': name,
                'limit': limit,
                'fields': 'name,affiliations,paperCount,citationCount,hIndex,papers.title,papers.year,papers.citationCount,papers.abstract'
            }
            
            async with self.session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get('data', [])
                else:
                    logger.error(f"Semantic Scholar API error: {response.status}")
                    return []
                    
        except Exception as e:
            logger.error(f"Error searching author {name}: {e}")
            return []
    
    async def get_author_papers(self, author_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get papers by author ID"""
        try:
            url = f"{self.base_url}/author/{author_id}/papers"
            params = {
                'limit': limit,
                'fields': 'title,year,abstract,citationCount,authors,venue,externalIds,url'
            }
            
            async with self.session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get('data', [])
                else:
                    logger.error(f"Error getting papers for author {author_id}: {response.status}")
                    return []
                    
        except Exception as e:
            logger.error(f"Error getting author papers: {e}")
            return []
    
    async def search_papers_by_keywords(self, keywords: str, year_range: Optional[tuple] = None, limit: int = 20) -> List[Dict[str, Any]]:
        """Search papers by keywords"""
        try:
            url = f"{self.base_url}/paper/search"
            params = {
                'query': keywords,
                'limit': limit,
                'fields': 'title,year,abstract,citationCount,authors,venue,externalIds,url'
            }
            
            if year_range:
                params['year'] = f"{year_range[0]}-{year_range[1]}"
            
            async with self.session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get('data', [])
                else:
                    logger.error(f"Error searching papers: {response.status}")
                    return []
                    
        except Exception as e:
            logger.error(f"Error searching papers by keywords: {e}")
            return []


class ArxivAPI:
    def __init__(self):
        self.client = arxiv.Client()
    
    async def search_papers_by_author(self, author_name: str, max_results: int = 20) -> List[Dict[str, Any]]:
        """Search arXiv papers by author name"""
        try:
            # Run the synchronous arxiv search in a thread pool
            loop = asyncio.get_event_loop()
            search = arxiv.Search(
                query=f"au:{author_name}",
                max_results=max_results,
                sort_by=arxiv.SortCriterion.SubmittedDate,
                sort_order=arxiv.SortOrder.Descending
            )
            
            results = await loop.run_in_executor(None, list, self.client.results(search))
            
            papers = []
            for result in results:
                paper = {
                    'title': result.title,
                    'authors': [author.name for author in result.authors],
                    'abstract': result.summary,
                    'published': result.published.isoformat(),
                    'updated': result.updated.isoformat(),
                    'categories': result.categories,
                    'arxiv_id': result.entry_id.split('/')[-1],
                    'pdf_url': result.pdf_url,
                    'journal_reference': result.journal_ref,
                    'doi': result.doi
                }
                papers.append(paper)
            
            return papers
            
        except Exception as e:
            logger.error(f"Error searching arXiv for author {author_name}: {e}")
            return []
    
    async def search_papers_by_keywords(self, keywords: str, max_results: int = 20) -> List[Dict[str, Any]]:
        """Search arXiv papers by keywords"""
        try:
            loop = asyncio.get_event_loop()
            search = arxiv.Search(
                query=keywords,
                max_results=max_results,
                sort_by=arxiv.SortCriterion.Relevance
            )
            
            results = await loop.run_in_executor(None, list, self.client.results(search))
            
            papers = []
            for result in results:
                paper = {
                    'title': result.title,
                    'authors': [author.name for author in result.authors],
                    'abstract': result.summary,
                    'published': result.published.isoformat(),
                    'categories': result.categories,
                    'arxiv_id': result.entry_id.split('/')[-1],
                    'pdf_url': result.pdf_url
                }
                papers.append(paper)
            
            return papers
            
        except Exception as e:
            logger.error(f"Error searching arXiv by keywords: {e}")
            return []


class GoogleScholarAPI:
    def __init__(self):
        self.rate_limit_delay = 5  # seconds between requests
        self.last_request_time = 0
    
    async def _rate_limit(self):
        """Implement rate limiting"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.rate_limit_delay:
            await asyncio.sleep(self.rate_limit_delay - time_since_last)
        self.last_request_time = time.time()
    
    async def search_author_by_name(self, name: str) -> Dict[str, Any]:
        """Search for author profile on Google Scholar"""
        try:
            await self._rate_limit()
            
            # Run scholarly search in thread pool (it's synchronous)
            loop = asyncio.get_event_loop()
            
            def search_author():
                try:
                    search_query = scholarly.search_author(name)
                    author = next(search_query)
                    # Fill in additional details
                    return scholarly.fill(author)
                except StopIteration:
                    return None
                except Exception as e:
                    logger.error(f"Error in scholarly search: {e}")
                    return None
            
            author = await loop.run_in_executor(None, search_author)
            
            if author:
                return {
                    'name': author.get('name', ''),
                    'affiliation': author.get('affiliation', ''),
                    'interests': author.get('interests', []),
                    'citedby': author.get('citedby', 0),
                    'hindex': author.get('hindex', 0),
                    'i10index': author.get('i10index', 0),
                    'email': author.get('email_domain', ''),
                    'scholar_id': author.get('scholar_id', ''),
                    'publications': self._extract_publications(author.get('publications', []))
                }
            
            return {}
            
        except Exception as e:
            logger.error(f"Error searching Google Scholar for {name}: {e}")
            return {}
    
    def _extract_publications(self, publications: List[Dict], limit: int = 10) -> List[Dict[str, Any]]:
        """Extract publication information"""
        extracted = []
        
        for i, pub in enumerate(publications[:limit]):
            try:
                publication = {
                    'title': pub.get('bib', {}).get('title', ''),
                    'year': pub.get('bib', {}).get('pub_year', ''),
                    'venue': pub.get('bib', {}).get('venue', ''),
                    'authors': pub.get('bib', {}).get('author', ''),
                    'citations': pub.get('num_citations', 0),
                    'url': pub.get('pub_url', ''),
                    'abstract': pub.get('bib', {}).get('abstract', '')
                }
                extracted.append(publication)
                
            except Exception as e:
                logger.error(f"Error extracting publication {i}: {e}")
                continue
        
        return extracted


class CrossRefAPI:
    def __init__(self):
        self.base_url = "https://api.crossref.org/works"
        self.session = None
    
    async def __aenter__(self):
        headers = {
            'User-Agent': settings.user_agent
        }
        self.session = aiohttp.ClientSession(headers=headers)
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def search_papers_by_author(self, author_name: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Search papers by author name"""
        try:
            params = {
                'query.author': author_name,
                'rows': limit,
                'sort': 'relevance',
                'order': 'desc'
            }
            
            async with self.session.get(self.base_url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    items = data.get('message', {}).get('items', [])
                    
                    papers = []
                    for item in items:
                        paper = {
                            'title': ' '.join(item.get('title', [''])),
                            'authors': [f"{author.get('given', '')} {author.get('family', '')}" 
                                      for author in item.get('author', [])],
                            'published': self._extract_date(item.get('published-print', item.get('published-online', {}))),
                            'journal': item.get('container-title', [''])[0] if item.get('container-title') else '',
                            'doi': item.get('DOI', ''),
                            'url': item.get('URL', ''),
                            'citation_count': item.get('is-referenced-by-count', 0),
                            'type': item.get('type', ''),
                            'publisher': item.get('publisher', '')
                        }
                        papers.append(paper)
                    
                    return papers
                else:
                    logger.error(f"CrossRef API error: {response.status}")
                    return []
                    
        except Exception as e:
            logger.error(f"Error searching CrossRef for author {author_name}: {e}")
            return []
    
    def _extract_date(self, date_parts: Dict) -> str:
        """Extract date from CrossRef date format"""
        if not date_parts:
            return ""
        
        parts = date_parts.get('date-parts', [[]])[0]
        if parts:
            year = parts[0] if len(parts) > 0 else ""
            month = parts[1] if len(parts) > 1 else ""
            day = parts[2] if len(parts) > 2 else ""
            
            if year and month and day:
                return f"{year}-{month:02d}-{day:02d}"
            elif year and month:
                return f"{year}-{month:02d}"
            elif year:
                return str(year)
        
        return ""