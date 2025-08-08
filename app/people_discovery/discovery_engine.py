import asyncio
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from loguru import logger

from .linkedin_scraper import LinkedInScraper
from .profile_scorer import ProfileScorer
from app.models.profile import Profile, ProfileCreate
from app.core.database import get_db
from config.settings import settings


class DiscoveryEngine:
    def __init__(self):
        self.scraper = None
        self.scorer = ProfileScorer()
        
    async def discover_profiles(self, 
                              search_criteria: Dict[str, Any],
                              limit: int = 50,
                              save_to_db: bool = True) -> List[Dict[str, Any]]:
        """Main method to discover and score profiles"""
        logger.info(f"Starting profile discovery with criteria: {search_criteria}")
        
        discovered_profiles = []
        
        try:
            # Initialize LinkedIn scraper
            async with LinkedInScraper() as scraper:
                self.scraper = scraper
                
                # Search for profiles
                raw_profiles = await scraper.search_profiles(
                    company=search_criteria.get('company'),
                    position=search_criteria.get('position'),
                    school=search_criteria.get('school'),
                    keywords=search_criteria.get('keywords'),
                    location=search_criteria.get('location'),
                    limit=limit
                )
                
                logger.info(f"Found {len(raw_profiles)} raw profiles")
                
                # Score profiles
                scored_profiles = self.scorer.batch_score_profiles(raw_profiles)
                
                # Filter by minimum score threshold
                min_score = search_criteria.get('min_relevance_score', 40)
                filtered_profiles = [
                    profile for profile in scored_profiles 
                    if profile['relevance_score'] >= min_score
                ]
                
                logger.info(f"Filtered to {len(filtered_profiles)} profiles above score threshold {min_score}")
                
                if save_to_db:
                    await self._save_profiles_to_db(filtered_profiles)
                
                discovered_profiles = filtered_profiles
                
        except Exception as e:
            logger.error(f"Error during profile discovery: {e}")
            raise
        
        return discovered_profiles
    
    async def discover_by_company(self, 
                                company_names: List[str],
                                positions: Optional[List[str]] = None,
                                limit_per_company: int = 25) -> List[Dict[str, Any]]:
        """Discover profiles by target companies"""
        all_profiles = []
        
        for company in company_names:
            logger.info(f"Discovering profiles from company: {company}")
            
            search_criteria = {
                'company': company,
                'position': ' OR '.join(positions) if positions else None,
                'keywords': ' OR '.join(settings.target_keywords),
                'min_relevance_score': 50
            }
            
            company_profiles = await self.discover_profiles(
                search_criteria=search_criteria,
                limit=limit_per_company,
                save_to_db=True
            )
            
            all_profiles.extend(company_profiles)
            
            # Delay between companies to avoid rate limiting
            await asyncio.sleep(10)
        
        # Remove duplicates based on LinkedIn URL
        unique_profiles = {}
        for profile in all_profiles:
            url = profile['linkedin_url']
            if url not in unique_profiles or profile['relevance_score'] > unique_profiles[url]['relevance_score']:
                unique_profiles[url] = profile
        
        return list(unique_profiles.values())
    
    async def discover_by_university(self, 
                                   university_names: List[str],
                                   graduation_years: Optional[List[int]] = None,
                                   limit_per_university: int = 30) -> List[Dict[str, Any]]:
        """Discover profiles by target universities"""
        all_profiles = []
        
        for university in university_names:
            logger.info(f"Discovering profiles from university: {university}")
            
            search_criteria = {
                'school': university,
                'keywords': ' OR '.join(settings.target_keywords),
                'min_relevance_score': 45
            }
            
            university_profiles = await self.discover_profiles(
                search_criteria=search_criteria,
                limit=limit_per_university,
                save_to_db=True
            )
            
            all_profiles.extend(university_profiles)
            
            # Delay between universities
            await asyncio.sleep(10)
        
        # Remove duplicates
        unique_profiles = {}
        for profile in all_profiles:
            url = profile['linkedin_url']
            if url not in unique_profiles or profile['relevance_score'] > unique_profiles[url]['relevance_score']:
                unique_profiles[url] = profile
        
        return list(unique_profiles.values())
    
    async def discover_by_keywords(self, 
                                 keywords: List[str],
                                 location: Optional[str] = None,
                                 limit: int = 100) -> List[Dict[str, Any]]:
        """Discover profiles by specific keywords"""
        search_criteria = {
            'keywords': ' AND '.join(keywords),
            'location': location,
            'min_relevance_score': 30
        }
        
        return await self.discover_profiles(
            search_criteria=search_criteria,
            limit=limit,
            save_to_db=True
        )
    
    async def rediscover_existing_profiles(self, profile_ids: Optional[List[int]] = None) -> int:
        """Re-scrape existing profiles to update their information"""
        db = next(get_db())
        
        try:
            # Get profiles to update
            if profile_ids:
                profiles = db.query(Profile).filter(Profile.id.in_(profile_ids)).all()
            else:
                # Get all active profiles that haven't been updated in the last 7 days
                from datetime import datetime, timedelta
                cutoff_date = datetime.utcnow() - timedelta(days=7)
                profiles = db.query(Profile).filter(
                    Profile.is_active == True,
                    Profile.updated_at < cutoff_date
                ).limit(50).all()  # Limit to avoid overwhelming LinkedIn
            
            updated_count = 0
            
            async with LinkedInScraper() as scraper:
                for profile in profiles:
                    try:
                        logger.info(f"Updating profile: {profile.name}")
                        
                        # Re-scrape profile
                        updated_data = await scraper.scrape_profile(profile.linkedin_url)
                        
                        if updated_data:
                            # Re-score profile
                            scoring_result = self.scorer.score_profile(updated_data)
                            updated_data.update(scoring_result)
                            
                            # Update database record
                            profile.name = updated_data.get('name', profile.name)
                            profile.current_company = updated_data.get('current_company')
                            profile.position = updated_data.get('position')
                            profile.location = updated_data.get('location')
                            profile.profile_summary = updated_data.get('profile_summary')
                            profile.relevance_score = updated_data.get('relevance_score', 0)
                            profile.education = updated_data.get('education', [])
                            
                            db.commit()
                            updated_count += 1
                            
                            logger.info(f"Updated profile {profile.name} (score: {profile.relevance_score})")
                        
                        # Delay between profiles
                        await asyncio.sleep(5)
                        
                    except Exception as e:
                        logger.error(f"Error updating profile {profile.id}: {e}")
                        db.rollback()
                        continue
            
            return updated_count
            
        finally:
            db.close()
    
    async def _save_profiles_to_db(self, profiles: List[Dict[str, Any]]):
        """Save discovered profiles to database"""
        db = next(get_db())
        
        try:
            saved_count = 0
            
            for profile_data in profiles:
                # Check if profile already exists
                existing_profile = db.query(Profile).filter(
                    Profile.linkedin_url == profile_data['linkedin_url']
                ).first()
                
                if existing_profile:
                    # Update existing profile if new score is higher
                    if profile_data['relevance_score'] > existing_profile.relevance_score:
                        existing_profile.relevance_score = profile_data['relevance_score']
                        existing_profile.current_company = profile_data.get('current_company')
                        existing_profile.position = profile_data.get('position')
                        existing_profile.profile_summary = profile_data.get('profile_summary')
                        existing_profile.education = profile_data.get('education', [])
                        existing_profile.research_interests = profile_data.get('research_interests', [])
                        existing_profile.mutual_connections = profile_data.get('mutual_connections', 0)
                        
                        logger.info(f"Updated existing profile: {existing_profile.name}")
                else:
                    # Create new profile
                    new_profile = Profile(
                        linkedin_url=profile_data['linkedin_url'],
                        name=profile_data.get('name', ''),
                        current_company=profile_data.get('current_company'),
                        position=profile_data.get('position'),
                        location=profile_data.get('location'),
                        profile_summary=profile_data.get('profile_summary'),
                        education=profile_data.get('education', []),
                        research_interests=profile_data.get('research_interests', []),
                        mutual_connections=profile_data.get('mutual_connections', 0),
                        relevance_score=profile_data['relevance_score']
                    )
                    
                    db.add(new_profile)
                    saved_count += 1
                    
                    logger.info(f"Saved new profile: {new_profile.name} (score: {new_profile.relevance_score})")
            
            db.commit()
            logger.info(f"Saved {saved_count} new profiles to database")
            
        except Exception as e:
            logger.error(f"Error saving profiles to database: {e}")
            db.rollback()
            raise
        finally:
            db.close()
    
    def get_discovery_statistics(self) -> Dict[str, Any]:
        """Get statistics about discovered profiles"""
        db = next(get_db())
        
        try:
            total_profiles = db.query(Profile).filter(Profile.is_active == True).count()
            
            high_priority = db.query(Profile).filter(
                Profile.is_active == True,
                Profile.relevance_score >= 80
            ).count()
            
            medium_priority = db.query(Profile).filter(
                Profile.is_active == True,
                Profile.relevance_score >= 60,
                Profile.relevance_score < 80
            ).count()
            
            connected = db.query(Profile).filter(
                Profile.connection_status == 'connected'
            ).count()
            
            pending = db.query(Profile).filter(
                Profile.connection_status == 'pending'
            ).count()
            
            return {
                'total_profiles': total_profiles,
                'high_priority': high_priority,
                'medium_priority': medium_priority,
                'connected': connected,
                'pending_connections': pending,
                'connection_rate': (connected / max(connected + pending, 1)) * 100
            }
            
        finally:
            db.close()