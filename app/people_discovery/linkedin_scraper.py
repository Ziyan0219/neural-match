import asyncio
import random
import time
from typing import List, Dict, Optional, Any
from playwright.async_api import async_playwright, Browser, Page
from bs4 import BeautifulSoup
from loguru import logger
from config.settings import settings


class LinkedInScraper:
    def __init__(self):
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
        self.is_authenticated = False
        
    async def __aenter__(self):
        await self.initialize()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()

    async def initialize(self):
        """Initialize the browser and authenticate with LinkedIn"""
        playwright = await async_playwright().start()
        
        # Launch browser with stealth settings
        self.browser = await playwright.chromium.launch(
            headless=False,  # Set to True for production
            args=[
                '--no-sandbox',
                '--disable-blink-features=AutomationControlled',
                '--disable-web-security',
                '--disable-features=VizDisplayCompositor'
            ]
        )
        
        # Create context with realistic settings
        context = await self.browser.new_context(
            user_agent=settings.user_agent,
            viewport={'width': 1920, 'height': 1080},
            extra_http_headers={
                'Accept-Language': 'en-US,en;q=0.9',
                'Accept-Encoding': 'gzip, deflate, br',
            }
        )
        
        self.page = await context.new_page()
        
        # Set up request/response interception for stealth
        await self.page.route('**/*', self._intercept_requests)
        
        # Navigate to LinkedIn and authenticate
        await self.authenticate()

    async def _intercept_requests(self, route, request):
        """Intercept requests to add realistic headers"""
        headers = {
            **request.headers,
            'sec-fetch-dest': 'document' if request.resource_type == 'document' else request.headers.get('sec-fetch-dest', ''),
            'sec-fetch-mode': 'navigate' if request.resource_type == 'document' else 'cors',
            'sec-fetch-site': 'same-origin',
        }
        await route.continue_(headers=headers)

    async def authenticate(self):
        """Authenticate with LinkedIn using provided credentials"""
        if not settings.linkedin_username or not settings.linkedin_password:
            logger.warning("LinkedIn credentials not provided. Manual authentication required.")
            return False
            
        try:
            await self.page.goto('https://www.linkedin.com/login')
            await self.page.wait_for_load_state('networkidle')
            
            # Fill login form
            await self.page.fill('#username', settings.linkedin_username)
            await self.page.fill('#password', settings.linkedin_password)
            
            # Add random delay to simulate human behavior
            await asyncio.sleep(random.uniform(1, 3))
            
            # Click login
            await self.page.click('button[type="submit"]')
            await self.page.wait_for_load_state('networkidle')
            
            # Check if we're on the home page (successful login)
            current_url = self.page.url
            if 'feed' in current_url or 'mynetwork' in current_url:
                self.is_authenticated = True
                logger.info("Successfully authenticated with LinkedIn")
                return True
            else:
                logger.error("Authentication failed - not redirected to home page")
                return False
                
        except Exception as e:
            logger.error(f"Authentication error: {e}")
            return False

    async def search_profiles(self, 
                            company: Optional[str] = None,
                            position: Optional[str] = None,
                            school: Optional[str] = None,
                            keywords: Optional[str] = None,
                            location: Optional[str] = None,
                            limit: int = 50) -> List[Dict[str, Any]]:
        """Search for profiles based on criteria"""
        if not self.is_authenticated:
            logger.error("Not authenticated with LinkedIn")
            return []

        search_url = self._build_search_url(
            company=company,
            position=position, 
            school=school,
            keywords=keywords,
            location=location
        )
        
        profiles = []
        page_num = 1
        
        try:
            while len(profiles) < limit:
                logger.info(f"Scraping search results page {page_num}")
                
                # Navigate to search results
                current_search_url = f"{search_url}&page={page_num}"
                await self.page.goto(current_search_url)
                await self.page.wait_for_load_state('networkidle')
                
                # Extract profile links from search results
                profile_links = await self._extract_profile_links()
                
                if not profile_links:
                    logger.info("No more profiles found")
                    break
                
                # Process each profile
                for profile_url in profile_links:
                    if len(profiles) >= limit:
                        break
                        
                    profile_data = await self.scrape_profile(profile_url)
                    if profile_data:
                        profiles.append(profile_data)
                    
                    # Random delay between profiles
                    await asyncio.sleep(random.uniform(2, 5))
                
                page_num += 1
                
                # Random delay between pages
                await asyncio.sleep(random.uniform(5, 10))
                
        except Exception as e:
            logger.error(f"Error during profile search: {e}")
            
        return profiles

    def _build_search_url(self, **kwargs) -> str:
        """Build LinkedIn search URL with filters"""
        base_url = "https://www.linkedin.com/search/results/people/?"
        params = []
        
        # Add search filters
        if kwargs.get('keywords'):
            params.append(f"keywords={kwargs['keywords'].replace(' ', '%20')}")
        
        if kwargs.get('company'):
            # This would need to be enhanced to get company ID
            params.append(f"currentCompany=[{kwargs['company']}]")
            
        if kwargs.get('school'):
            # This would need to be enhanced to get school ID  
            params.append(f"school=[{kwargs['school']}]")
            
        if kwargs.get('position'):
            params.append(f"title={kwargs['position'].replace(' ', '%20')}")
            
        if kwargs.get('location'):
            params.append(f"geoUrn=[{kwargs['location']}]")
        
        return base_url + "&".join(params)

    async def _extract_profile_links(self) -> List[str]:
        """Extract profile links from search results page"""
        try:
            # Wait for search results to load
            await self.page.wait_for_selector('.reusable-search__result-container', timeout=10000)
            
            # Extract profile URLs
            profile_links = await self.page.evaluate('''
                () => {
                    const results = document.querySelectorAll('.reusable-search__result-container');
                    const links = [];
                    results.forEach(result => {
                        const link = result.querySelector('a[href*="/in/"]');
                        if (link) {
                            links.push(link.href.split('?')[0]); // Remove query params
                        }
                    });
                    return links;
                }
            ''')
            
            return profile_links
            
        except Exception as e:
            logger.error(f"Error extracting profile links: {e}")
            return []

    async def scrape_profile(self, profile_url: str) -> Optional[Dict[str, Any]]:
        """Scrape detailed information from a LinkedIn profile"""
        try:
            logger.info(f"Scraping profile: {profile_url}")
            
            await self.page.goto(profile_url)
            await self.page.wait_for_load_state('networkidle')
            
            # Wait for profile content to load
            await self.page.wait_for_selector('.pv-text-details__left-panel', timeout=10000)
            
            profile_data = await self.page.evaluate('''
                () => {
                    const data = {};
                    
                    // Name
                    const nameEl = document.querySelector('h1.text-heading-xlarge');
                    data.name = nameEl ? nameEl.textContent.trim() : '';
                    
                    // Current position and company
                    const headlineEl = document.querySelector('.text-body-medium.break-words');
                    data.headline = headlineEl ? headlineEl.textContent.trim() : '';
                    
                    // Location
                    const locationEl = document.querySelector('.text-body-small.inline.t-black--light.break-words');
                    data.location = locationEl ? locationEl.textContent.trim() : '';
                    
                    // About section
                    const aboutEl = document.querySelector('#about + * .inline-show-more-text span[aria-hidden="true"]');
                    data.about = aboutEl ? aboutEl.textContent.trim() : '';
                    
                    // Experience
                    const experienceEls = document.querySelectorAll('#experience + * .pvs-list__item');
                    data.experience = [];
                    experienceEls.forEach(exp => {
                        const titleEl = exp.querySelector('.mr1.t-bold span[aria-hidden="true"]');
                        const companyEl = exp.querySelector('.t-14.t-normal span[aria-hidden="true"]');
                        const durationEl = exp.querySelector('.pvs-entity__caption-wrapper span[aria-hidden="true"]');
                        
                        if (titleEl) {
                            data.experience.push({
                                title: titleEl.textContent.trim(),
                                company: companyEl ? companyEl.textContent.trim() : '',
                                duration: durationEl ? durationEl.textContent.trim() : ''
                            });
                        }
                    });
                    
                    // Education
                    const educationEls = document.querySelectorAll('#education + * .pvs-list__item');
                    data.education = [];
                    educationEls.forEach(edu => {
                        const schoolEl = edu.querySelector('.mr1.t-bold span[aria-hidden="true"]');
                        const degreeEl = edu.querySelector('.t-14.t-normal span[aria-hidden="true"]');
                        const yearsEl = edu.querySelector('.pvs-entity__caption-wrapper span[aria-hidden="true"]');
                        
                        if (schoolEl) {
                            data.education.push({
                                school: schoolEl.textContent.trim(),
                                degree: degreeEl ? degreeEl.textContent.trim() : '',
                                years: yearsEl ? yearsEl.textContent.trim() : ''
                            });
                        }
                    });
                    
                    // Mutual connections
                    const mutualEl = document.querySelector('.dist-value');
                    data.mutual_connections = mutualEl ? 
                        parseInt(mutualEl.textContent.replace(/\\D/g, '')) || 0 : 0;
                    
                    return data;
                }
            ''')
            
            # Parse current position and company from headline
            current_position, current_company = self._parse_headline(profile_data.get('headline', ''))
            
            # Structure the profile data
            structured_data = {
                'linkedin_url': profile_url,
                'name': profile_data.get('name', ''),
                'current_company': current_company,
                'position': current_position,
                'location': profile_data.get('location', ''),
                'profile_summary': profile_data.get('about', ''),
                'experience': profile_data.get('experience', []),
                'education': profile_data.get('education', []),
                'mutual_connections': profile_data.get('mutual_connections', 0),
                'raw_data': profile_data
            }
            
            return structured_data
            
        except Exception as e:
            logger.error(f"Error scraping profile {profile_url}: {e}")
            return None

    def _parse_headline(self, headline: str) -> tuple[str, str]:
        """Parse position and company from LinkedIn headline"""
        position = ""
        company = ""
        
        if " at " in headline:
            parts = headline.split(" at ", 1)
            position = parts[0].strip()
            company = parts[1].strip()
        elif " @ " in headline:
            parts = headline.split(" @ ", 1)
            position = parts[0].strip()
            company = parts[1].strip()
        else:
            position = headline.strip()
        
        return position, company

    async def get_profile_activities(self, profile_url: str) -> List[Dict[str, Any]]:
        """Get recent activities/posts from a profile"""
        try:
            activity_url = f"{profile_url}/recent-activity/"
            await self.page.goto(activity_url)
            await self.page.wait_for_load_state('networkidle')
            
            activities = await self.page.evaluate('''
                () => {
                    const posts = document.querySelectorAll('.feed-shared-update-v2');
                    const activities = [];
                    
                    posts.forEach(post => {
                        const textEl = post.querySelector('.feed-shared-text span[dir="ltr"]');
                        const timeEl = post.querySelector('.feed-shared-actor__sub-description time');
                        
                        if (textEl) {
                            activities.push({
                                text: textEl.textContent.trim(),
                                time: timeEl ? timeEl.getAttribute('datetime') : null,
                                type: 'post'
                            });
                        }
                    });
                    
                    return activities;
                }
            ''')
            
            return activities
            
        except Exception as e:
            logger.error(f"Error getting profile activities: {e}")
            return []

    async def close(self):
        """Close browser and clean up resources"""
        if self.browser:
            await self.browser.close()
            logger.info("Browser closed")