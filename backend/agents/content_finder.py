"""
Agent 2: Content Finder
Searches for relevant content using Google Custom Search and YouTube APIs.
"""
from typing import List, Dict
import logging
import requests
from datetime import datetime

logger = logging.getLogger(__name__)


class ContentFinderAgent:
    """Agent responsible for finding relevant content from various sources."""
    
    def __init__(self, google_api_key: str, google_cx_id: str):
        """
        Initialize the content finder agent.
        
        Args:
            google_api_key: Google API key for Custom Search and YouTube
            google_cx_id: Google Custom Search Engine ID
        """
        self.google_api_key = google_api_key
        self.google_cx_id = google_cx_id
        self.search_api_url = "https://www.googleapis.com/customsearch/v1"
        self.youtube_api_url = "https://www.googleapis.com/youtube/v3/search"
    
    def generate_search_queries(self, skills: List[str]) -> List[str]:
        """
        Generate effective search queries from skills.
        Prioritizes queries that combine multiple skills.
        
        Args:
            skills: List of technical skills
            
        Returns:
            List of search queries
        """
        queries = []
        top_skills = skills[:10]
        
        # Priority 1: Multi-skill combinations (high value!)
        # Combine 2-3 related skills for comprehensive articles
        if len(top_skills) >= 3:
            # DevOps/Cloud combinations
            queries.append(f"{top_skills[0]} {top_skills[1]} {top_skills[2]} integration 2024")
            queries.append(f"{top_skills[0]} with {top_skills[1]} best practices 2024")
        
        if len(top_skills) >= 2:
            queries.append(f"{top_skills[0]} and {top_skills[1]} tutorial 2024")
        
        # Priority 2: Single skill queries with recency focus
        for i in range(0, min(len(top_skills), 4)):
            skill = top_skills[i]
            queries.append(f"{skill} latest features 2024")
            if i < 2:
                queries.append(f"{skill} advanced guide 2024")
        
        return queries[:7]  # Return 5-7 queries
    
    def search_articles(self, query: str, num_results: int = 3) -> List[Dict]:
        """
        Search for articles using Google Custom Search API.
        Filters out documentation and prioritizes recent content.
        
        Args:
            query: Search query
            num_results: Number of results to fetch
            
        Returns:
            List of article results
        """
        try:
            params = {
                "key": self.google_api_key,
                "cx": self.google_cx_id,
                "q": query,
                "num": num_results,
                "dateRestrict": "y1",  # Last year only - ensures recency!
                "sort": "date"  # Sort by date
            }
            
            response = requests.get(self.search_api_url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            articles = []
            
            # Documentation domains to avoid
            docs_domains = [
                'docs.', '/docs/', '/documentation/', 
                'readthedocs', 'api-docs', 'reference',
                'javadoc', 'godoc', 'man7.org'
            ]
            
            if "items" in data:
                for item in data["items"]:
                    url = item.get("link", "")
                    display_link = item.get("displayLink", "")
                    
                    # Skip documentation pages
                    is_docs = any(doc in url.lower() or doc in display_link.lower() 
                                  for doc in docs_domains)
                    if is_docs:
                        logger.info(f"Skipping documentation: {display_link}")
                        continue
                    
                    articles.append({
                        "title": item.get("title", ""),
                        "snippet": item.get("snippet", ""),
                        "url": url,
                        "source": "article",
                        "displayLink": display_link,
                        "publishedDate": item.get("pagemap", {}).get("metatags", [{}])[0].get("article:published_time", None)
                    })
            
            return articles
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Google Custom Search API error for query '{query}': {str(e)}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error in article search: {str(e)}")
            return []
    
    def search_youtube(self, query: str, num_results: int = 2) -> List[Dict]:
        """
        Search for videos using YouTube Data API v3.
        Prioritizes recent videos.
        
        Args:
            query: Search query
            num_results: Number of results to fetch
            
        Returns:
            List of video results
        """
        try:
            # Calculate date for 1 year ago
            from datetime import datetime, timedelta
            one_year_ago = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%dT%H:%M:%SZ')
            
            params = {
                "key": self.google_api_key,
                "q": query,
                "part": "snippet",
                "type": "video",
                "order": "date",  # Order by date (most recent first)
                "maxResults": num_results,
                "relevanceLanguage": "en",
                "publishedAfter": one_year_ago  # Only videos from last year
            }
            
            response = requests.get(self.youtube_api_url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            videos = []
            
            if "items" in data:
                for item in data["items"]:
                    video_id = item["id"].get("videoId", "")
                    snippet = item.get("snippet", {})
                    
                    videos.append({
                        "title": snippet.get("title", ""),
                        "snippet": snippet.get("description", "")[:200],  # Truncate description
                        "url": f"https://www.youtube.com/watch?v={video_id}",
                        "source": "video",
                        "displayLink": "youtube.com",
                        "channelTitle": snippet.get("channelTitle", ""),
                        "publishedDate": snippet.get("publishedAt", None)
                    })
            
            return videos
            
        except requests.exceptions.RequestException as e:
            logger.error(f"YouTube API error for query '{query}': {str(e)}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error in YouTube search: {str(e)}")
            return []
    
    def find_content(self, skills: List[str], use_alternative_queries: bool = False, 
                    alternative_queries: List[str] = None) -> List[Dict]:
        """
        Find relevant content from multiple sources.
        
        Args:
            skills: List of user skills
            use_alternative_queries: Whether to use alternative queries
            alternative_queries: Pre-generated alternative queries
            
        Returns:
            Combined list of content items (15-20 results)
        """
        logger.info("Starting content search...")
        
        # Generate or use queries
        if use_alternative_queries and alternative_queries:
            queries = alternative_queries[:5]
            logger.info(f"Using alternative queries: {queries}")
        else:
            queries = self.generate_search_queries(skills)
            logger.info(f"Generated {len(queries)} search queries")
        
        all_content = []
        
        # Search articles and videos for each query
        for query in queries:
            # Get articles
            articles = self.search_articles(query, num_results=2)
            all_content.extend(articles)
            
            # Get videos (less videos than articles)
            if len(all_content) < 15:
                videos = self.search_youtube(query, num_results=1)
                all_content.extend(videos)
        
        logger.info(f"Found {len(all_content)} total content items")
        
        # Return up to 20 items
        return all_content[:20]

