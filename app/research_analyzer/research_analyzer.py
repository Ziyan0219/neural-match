import asyncio
from typing import Dict, Any, List, Optional
from loguru import logger

from .academic_apis import SemanticScholarAPI, ArxivAPI, GoogleScholarAPI, CrossRefAPI
from .paper_analyzer import PaperAnalyzer
from app.models.profile import Profile


class ResearchAnalyzer:
    def __init__(self):
        self.paper_analyzer = PaperAnalyzer()
        
    async def analyze_researcher_profile(self, profile_data: Dict[str, Any]) -> Dict[str, Any]:
        """Comprehensive analysis of a researcher's profile"""
        logger.info(f"Analyzing research profile for: {profile_data.get('name', 'Unknown')}")
        
        name = profile_data.get('name', '')
        if not name:
            logger.warning("No name provided for research analysis")
            return self._empty_research_profile()
        
        # Gather papers from multiple sources
        all_papers = await self._gather_papers_from_all_sources(name)
        
        if not all_papers:
            logger.warning(f"No papers found for {name}")
            return self._empty_research_profile()
        
        # Analyze the collected papers
        paper_analysis = self.paper_analyzer.analyze_papers(all_papers)
        
        # Generate research insights
        research_insights = self._generate_research_insights(profile_data, paper_analysis)
        
        # Identify collaboration potential
        collaboration_potential = self._assess_collaboration_potential(paper_analysis)
        
        # Generate conversation starters
        conversation_starters = self._generate_conversation_starters(paper_analysis)
        
        return {
            'researcher_name': name,
            'total_papers_found': len(all_papers),
            'papers_by_source': self._count_papers_by_source(all_papers),
            'paper_analysis': paper_analysis,
            'research_insights': research_insights,
            'collaboration_potential': collaboration_potential,
            'conversation_starters': conversation_starters,
            'recent_papers': self._get_recent_papers(all_papers, limit=5),
            'top_cited_papers': self._get_top_cited_papers(all_papers, limit=5),
            'research_keywords': self._extract_key_research_terms(all_papers),
            'neural_ai_alignment': self._calculate_neural_ai_alignment(paper_analysis),
            'networking_priority': self._calculate_networking_priority(paper_analysis, collaboration_potential)
        }
    
    async def _gather_papers_from_all_sources(self, researcher_name: str) -> List[Dict[str, Any]]:
        """Gather papers from all available academic sources"""
        all_papers = []
        
        # Semantic Scholar
        try:
            async with SemanticScholarAPI() as semantic_api:
                authors = await semantic_api.search_author_by_name(researcher_name, limit=5)
                for author in authors:
                    if self._is_name_match(researcher_name, author.get('name', '')):
                        author_id = author.get('authorId', '')
                        if author_id:
                            papers = await semantic_api.get_author_papers(author_id, limit=50)
                            for paper in papers:
                                paper['source'] = 'semantic_scholar'
                                all_papers.append(paper)
                            break
        except Exception as e:
            logger.error(f"Error fetching from Semantic Scholar: {e}")
        
        # ArXiv
        try:
            arxiv_api = ArxivAPI()
            arxiv_papers = await arxiv_api.search_papers_by_author(researcher_name, max_results=30)
            for paper in arxiv_papers:
                paper['source'] = 'arxiv'
                all_papers.append(paper)
        except Exception as e:
            logger.error(f"Error fetching from ArXiv: {e}")
        
        # Google Scholar
        try:
            scholar_api = GoogleScholarAPI()
            scholar_data = await scholar_api.search_author_by_name(researcher_name)
            if scholar_data:
                publications = scholar_data.get('publications', [])
                for paper in publications:
                    paper['source'] = 'google_scholar'
                    all_papers.append(paper)
        except Exception as e:
            logger.error(f"Error fetching from Google Scholar: {e}")
        
        # CrossRef
        try:
            async with CrossRefAPI() as crossref_api:
                crossref_papers = await crossref_api.search_papers_by_author(researcher_name, limit=30)
                for paper in crossref_papers:
                    paper['source'] = 'crossref'
                    all_papers.append(paper)
        except Exception as e:
            logger.error(f"Error fetching from CrossRef: {e}")
        
        # Deduplicate papers based on title similarity
        unique_papers = self._deduplicate_papers(all_papers)
        
        logger.info(f"Found {len(unique_papers)} unique papers for {researcher_name}")
        return unique_papers
    
    def _is_name_match(self, query_name: str, found_name: str, threshold: float = 0.8) -> bool:
        """Check if two names are likely referring to the same person"""
        query_parts = set(query_name.lower().split())
        found_parts = set(found_name.lower().split())
        
        # Calculate Jaccard similarity
        intersection = len(query_parts.intersection(found_parts))
        union = len(query_parts.union(found_parts))
        
        similarity = intersection / union if union > 0 else 0
        return similarity >= threshold
    
    def _deduplicate_papers(self, papers: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicate papers based on title similarity"""
        if not papers:
            return []
        
        unique_papers = []
        seen_titles = set()
        
        for paper in papers:
            title = paper.get('title', '').lower().strip()
            if not title:
                continue
            
            # Simple deduplication based on title
            title_words = set(title.split())
            
            is_duplicate = False
            for seen_title in seen_titles:
                seen_words = set(seen_title.split())
                
                # Calculate Jaccard similarity
                intersection = len(title_words.intersection(seen_words))
                union = len(title_words.union(seen_words))
                similarity = intersection / union if union > 0 else 0
                
                if similarity > 0.8:  # 80% similarity threshold
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                seen_titles.add(title)
                unique_papers.append(paper)
        
        return unique_papers
    
    def _empty_research_profile(self) -> Dict[str, Any]:
        """Return empty research profile structure"""
        return {
            'researcher_name': '',
            'total_papers_found': 0,
            'papers_by_source': {},
            'paper_analysis': {},
            'research_insights': [],
            'collaboration_potential': {'score': 0, 'reasons': []},
            'conversation_starters': [],
            'recent_papers': [],
            'top_cited_papers': [],
            'research_keywords': [],
            'neural_ai_alignment': 0.0,
            'networking_priority': 'low'
        }
    
    def _count_papers_by_source(self, papers: List[Dict[str, Any]]) -> Dict[str, int]:
        """Count papers by source"""
        source_counts = {}
        for paper in papers:
            source = paper.get('source', 'unknown')
            source_counts[source] = source_counts.get(source, 0) + 1
        return source_counts
    
    def _generate_research_insights(self, profile_data: Dict[str, Any], paper_analysis: Dict[str, Any]) -> List[str]:
        """Generate human-readable research insights"""
        insights = []
        
        # Publication productivity
        total_papers = paper_analysis.get('total_papers', 0)
        if total_papers > 20:
            insights.append(f"Highly prolific researcher with {total_papers} publications")
        elif total_papers > 10:
            insights.append(f"Active researcher with {total_papers} publications")
        
        # Research impact
        impact = paper_analysis.get('impact_analysis', {})
        h_index = impact.get('h_index', 0)
        if h_index > 15:
            insights.append(f"High-impact researcher (h-index: {h_index})")
        elif h_index > 8:
            insights.append(f"Notable research impact (h-index: {h_index})")
        
        # Neural AI relevance
        neural_ai_relevance = paper_analysis.get('neural_ai_relevance', 0)
        if neural_ai_relevance > 0.7:
            insights.append("Strong focus on Neural AI and related fields")
        elif neural_ai_relevance > 0.4:
            insights.append("Moderate involvement in Neural AI research")
        
        # Recent activity
        temporal = paper_analysis.get('temporal_analysis', {})
        trend = temporal.get('productivity_trend', 'unknown')
        if trend == 'increasing':
            insights.append("Research activity is increasing in recent years")
        elif trend == 'decreasing':
            insights.append("Research activity has decreased recently")
        
        # Collaboration patterns
        collab = paper_analysis.get('collaboration_analysis', {})
        collab_rate = collab.get('collaboration_rate', 0)
        if collab_rate > 0.8:
            insights.append("Highly collaborative researcher")
        elif collab_rate < 0.3:
            insights.append("Tends to work independently")
        
        # Research focus
        recent_focus = paper_analysis.get('recent_focus', [])
        if recent_focus:
            focus_areas = ', '.join(recent_focus[:2]).replace('_', ' ').title()
            insights.append(f"Recent research focus: {focus_areas}")
        
        return insights
    
    def _assess_collaboration_potential(self, paper_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Assess potential for collaboration"""
        score = 0
        reasons = []
        
        # Neural AI relevance
        neural_ai_relevance = paper_analysis.get('neural_ai_relevance', 0)
        if neural_ai_relevance > 0.6:
            score += 30
            reasons.append("Strong Neural AI research background")
        elif neural_ai_relevance > 0.3:
            score += 15
            reasons.append("Some Neural AI research experience")
        
        # Research activity
        temporal = paper_analysis.get('temporal_analysis', {})
        trend = temporal.get('productivity_trend', 'stable')
        if trend == 'increasing':
            score += 20
            reasons.append("Increasing research productivity")
        elif trend == 'stable':
            score += 10
            reasons.append("Consistent research output")
        
        # Collaboration history
        collab = paper_analysis.get('collaboration_analysis', {})
        collab_rate = collab.get('collaboration_rate', 0)
        if collab_rate > 0.7:
            score += 25
            reasons.append("Strong history of collaboration")
        elif collab_rate > 0.4:
            score += 15
            reasons.append("Some collaborative experience")
        
        # Research impact
        impact = paper_analysis.get('impact_analysis', {})
        h_index = impact.get('h_index', 0)
        if h_index > 10:
            score += 15
            reasons.append("High research impact")
        elif h_index > 5:
            score += 10
            reasons.append("Notable research contributions")
        
        # Complementary research areas
        opportunities = paper_analysis.get('collaboration_opportunities', [])
        if opportunities:
            score += 10
            reasons.append("Identified complementary research opportunities")
        
        return {
            'score': min(100, score),
            'level': 'high' if score > 70 else 'medium' if score > 40 else 'low',
            'reasons': reasons
        }
    
    def _generate_conversation_starters(self, paper_analysis: Dict[str, Any]) -> List[str]:
        """Generate conversation starters based on research"""
        starters = []
        
        # Recent papers
        recent_focus = paper_analysis.get('recent_focus', [])
        if recent_focus:
            focus = recent_focus[0].replace('_', ' ').title()
            starters.append(f"I noticed your recent work in {focus} - fascinating area!")
        
        # Top papers
        impact = paper_analysis.get('impact_analysis', {})
        top_papers = impact.get('top_papers', [])
        if top_papers:
            top_paper = top_papers[0]
            title = top_paper.get('title', '')[:50] + '...' if len(top_paper.get('title', '')) > 50 else top_paper.get('title', '')
            starters.append(f"Your paper '{title}' caught my attention - great work!")
        
        # Collaboration opportunities
        opportunities = paper_analysis.get('collaboration_opportunities', [])
        if opportunities:
            opportunity = opportunities[0]
            starters.append(f"I'm working on {opportunity.lower()} and think there might be synergy with your research")
        
        # Venue overlap
        venues = paper_analysis.get('venue_analysis', {})
        top_venues = venues.get('top_venues', {})
        if top_venues:
            venue = list(top_venues.keys())[0]
            starters.append(f"I see you've published in {venue} - I'm familiar with that venue too")
        
        # Neural AI connection
        neural_ai_relevance = paper_analysis.get('neural_ai_relevance', 0)
        if neural_ai_relevance > 0.5:
            starters.append("Your Neural AI research aligns well with my interests in brain-computer interfaces")
        
        # General networking
        starters.append("I'd love to connect and learn more about your research")
        starters.append("Fellow Neural AI researcher here - would love to connect!")
        
        return starters[:5]  # Return top 5 conversation starters
    
    def _get_recent_papers(self, papers: List[Dict[str, Any]], limit: int = 5) -> List[Dict[str, Any]]:
        """Get most recent papers"""
        papers_with_years = []
        
        for paper in papers:
            year = self._extract_year_from_paper(paper)
            if year:
                papers_with_years.append((paper, year))
        
        # Sort by year (most recent first)
        papers_with_years.sort(key=lambda x: x[1], reverse=True)
        
        return [paper for paper, year in papers_with_years[:limit]]
    
    def _get_top_cited_papers(self, papers: List[Dict[str, Any]], limit: int = 5) -> List[Dict[str, Any]]:
        """Get most cited papers"""
        papers_with_citations = []
        
        for paper in papers:
            citations = paper.get('citationCount', paper.get('citations', paper.get('num_citations', 0)))
            if isinstance(citations, (int, float)):
                papers_with_citations.append((paper, citations))
        
        # Sort by citations (highest first)
        papers_with_citations.sort(key=lambda x: x[1], reverse=True)
        
        return [paper for paper, citations in papers_with_citations[:limit]]
    
    def _extract_key_research_terms(self, papers: List[Dict[str, Any]], limit: int = 10) -> List[str]:
        """Extract key research terms from papers"""
        if not papers:
            return []
        
        keyword_analysis = self.paper_analyzer._analyze_keywords(papers)
        top_keywords = keyword_analysis.get('top_keywords', {})
        
        return list(top_keywords.keys())[:limit]
    
    def _calculate_neural_ai_alignment(self, paper_analysis: Dict[str, Any]) -> float:
        """Calculate alignment with Neural AI field"""
        return paper_analysis.get('neural_ai_relevance', 0.0)
    
    def _calculate_networking_priority(self, paper_analysis: Dict[str, Any], collaboration_potential: Dict[str, Any]) -> str:
        """Calculate overall networking priority"""
        neural_ai_score = paper_analysis.get('neural_ai_relevance', 0) * 100
        collab_score = collaboration_potential.get('score', 0)
        
        # Weighted average (60% Neural AI alignment, 40% collaboration potential)
        combined_score = (neural_ai_score * 0.6) + (collab_score * 0.4)
        
        if combined_score > 70:
            return 'high'
        elif combined_score > 40:
            return 'medium'
        else:
            return 'low'
    
    def _extract_year_from_paper(self, paper: Dict[str, Any]) -> Optional[int]:
        """Extract year from paper data"""
        year_fields = ['year', 'published', 'pub_year']
        
        for field in year_fields:
            year_value = paper.get(field)
            if year_value:
                if isinstance(year_value, int):
                    return year_value
                elif isinstance(year_value, str):
                    import re
                    year_match = re.search(r'(\d{4})', year_value)
                    if year_match:
                        return int(year_match.group(1))
        
        return None
    
    async def batch_analyze_researchers(self, profile_ids: List[int]) -> Dict[int, Dict[str, Any]]:
        """Analyze multiple researchers in batch"""
        from app.core.database import get_db
        
        db = next(get_db())
        results = {}
        
        try:
            profiles = db.query(Profile).filter(Profile.id.in_(profile_ids)).all()
            
            for profile in profiles:
                profile_data = {
                    'name': profile.name,
                    'current_company': profile.current_company,
                    'position': profile.position,
                    'education': profile.education or []
                }
                
                analysis = await self.analyze_researcher_profile(profile_data)
                results[profile.id] = analysis
                
                # Update profile with research data
                profile.papers = analysis.get('recent_papers', [])
                profile.research_interests = analysis.get('research_keywords', [])
                
                # Small delay to respect API rate limits
                await asyncio.sleep(2)
            
            db.commit()
            
        except Exception as e:
            logger.error(f"Error in batch analysis: {e}")
            db.rollback()
        finally:
            db.close()
        
        return results