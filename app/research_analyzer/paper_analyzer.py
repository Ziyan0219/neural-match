import re
from typing import List, Dict, Any, Optional, Set
from collections import Counter
from datetime import datetime, timedelta
import numpy as np
from loguru import logger


class PaperAnalyzer:
    def __init__(self):
        self.neural_ai_keywords = {
            'brain_computer_interface': [
                'brain-computer interface', 'bci', 'brain machine interface', 'bmi',
                'neural interface', 'neural prosthetic', 'neural implant'
            ],
            'neurotechnology': [
                'neurotechnology', 'neurotechnologies', 'neural technology',
                'brain technology', 'neural engineering', 'neuroengineering'
            ],
            'neural_networks': [
                'neural network', 'artificial neural network', 'deep neural network',
                'convolutional neural network', 'cnn', 'recurrent neural network',
                'rnn', 'transformer', 'attention mechanism'
            ],
            'machine_learning': [
                'machine learning', 'deep learning', 'artificial intelligence',
                'ai', 'reinforcement learning', 'supervised learning',
                'unsupervised learning', 'transfer learning'
            ],
            'neuroscience': [
                'neuroscience', 'computational neuroscience', 'cognitive neuroscience',
                'systems neuroscience', 'neural dynamics', 'brain activity',
                'neural signal', 'eeg', 'fmri', 'meg', 'electrocorticography', 'ecog'
            ],
            'neural_decoding': [
                'neural decoding', 'brain decoding', 'neural signal decoding',
                'motor decoding', 'speech decoding', 'thought decoding'
            ],
            'neural_stimulation': [
                'neural stimulation', 'brain stimulation', 'deep brain stimulation',
                'dbs', 'optogenetics', 'neural modulation', 'neurostimulation'
            ]
        }
        
        # Flatten keywords for easier searching
        self.all_keywords = []
        for category_keywords in self.neural_ai_keywords.values():
            self.all_keywords.extend([kw.lower() for kw in category_keywords])
    
    def analyze_papers(self, papers: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze a collection of papers for research insights"""
        if not papers:
            return self._empty_analysis()
        
        analysis = {
            'total_papers': len(papers),
            'keyword_analysis': self._analyze_keywords(papers),
            'temporal_analysis': self._analyze_temporal_patterns(papers),
            'collaboration_analysis': self._analyze_collaborations(papers),
            'impact_analysis': self._analyze_impact(papers),
            'venue_analysis': self._analyze_venues(papers),
            'research_trajectory': self._analyze_research_trajectory(papers),
            'neural_ai_relevance': self._calculate_neural_ai_relevance(papers),
            'recent_focus': self._analyze_recent_focus(papers),
            'collaboration_opportunities': self._identify_collaboration_opportunities(papers)
        }
        
        return analysis
    
    def _empty_analysis(self) -> Dict[str, Any]:
        """Return empty analysis structure"""
        return {
            'total_papers': 0,
            'keyword_analysis': {},
            'temporal_analysis': {},
            'collaboration_analysis': {},
            'impact_analysis': {},
            'venue_analysis': {},
            'research_trajectory': [],
            'neural_ai_relevance': 0.0,
            'recent_focus': [],
            'collaboration_opportunities': []
        }
    
    def _analyze_keywords(self, papers: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze keyword frequency and categorization"""
        keyword_counts = Counter()
        category_counts = {category: 0 for category in self.neural_ai_keywords.keys()}
        
        for paper in papers:
            text = self._extract_text_content(paper).lower()
            
            # Count individual keywords
            for keyword in self.all_keywords:
                if keyword in text:
                    keyword_counts[keyword] += 1
            
            # Count by category
            for category, keywords in self.neural_ai_keywords.items():
                for keyword in keywords:
                    if keyword.lower() in text:
                        category_counts[category] += 1
                        break  # Only count once per paper per category
        
        return {
            'top_keywords': dict(keyword_counts.most_common(20)),
            'category_distribution': category_counts,
            'neural_ai_density': sum(category_counts.values()) / len(papers) if papers else 0
        }
    
    def _analyze_temporal_patterns(self, papers: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze publication patterns over time"""
        years = []
        citations_by_year = {}
        
        for paper in papers:
            year = self._extract_year(paper)
            if year:
                years.append(year)
                citations = paper.get('citations', paper.get('citationCount', paper.get('num_citations', 0)))
                if year not in citations_by_year:
                    citations_by_year[year] = []
                citations_by_year[year].append(citations)
        
        if not years:
            return {'publication_timeline': [], 'productivity_trend': 'unknown', 'peak_years': []}
        
        year_counts = Counter(years)
        
        # Calculate productivity trend (last 3 years vs previous 3 years)
        current_year = datetime.now().year
        recent_years = [y for y in years if current_year - 3 <= y <= current_year]
        older_years = [y for y in years if current_year - 6 <= y < current_year - 3]
        
        trend = 'stable'
        if len(recent_years) > len(older_years) * 1.2:
            trend = 'increasing'
        elif len(recent_years) < len(older_years) * 0.8:
            trend = 'decreasing'
        
        return {
            'publication_timeline': dict(sorted(year_counts.items())),
            'productivity_trend': trend,
            'peak_years': [year for year, count in year_counts.most_common(3)],
            'total_years_active': max(years) - min(years) + 1 if years else 0,
            'average_citations_by_year': {
                year: np.mean(citations) for year, citations in citations_by_year.items()
            }
        }
    
    def _analyze_collaborations(self, papers: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze collaboration patterns"""
        coauthors = Counter()
        institutions = Counter()
        collaboration_sizes = []
        
        for paper in papers:
            authors = self._extract_authors(paper)
            
            if len(authors) > 1:
                collaboration_sizes.append(len(authors))
                
                for author in authors:
                    if author:  # Skip empty author names
                        coauthors[author] += 1
        
        return {
            'top_collaborators': dict(coauthors.most_common(10)),
            'average_collaboration_size': np.mean(collaboration_sizes) if collaboration_sizes else 1,
            'collaboration_rate': len(collaboration_sizes) / len(papers) if papers else 0,
            'single_author_papers': len(papers) - len(collaboration_sizes),
            'largest_collaboration': max(collaboration_sizes) if collaboration_sizes else 1
        }
    
    def _analyze_impact(self, papers: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze research impact metrics"""
        citations = []
        
        for paper in papers:
            citation_count = paper.get('citations', paper.get('citationCount', paper.get('num_citations', 0)))
            if isinstance(citation_count, (int, float)):
                citations.append(citation_count)
        
        if not citations:
            return {'total_citations': 0, 'average_citations': 0, 'h_index': 0, 'top_papers': []}
        
        total_citations = sum(citations)
        h_index = self._calculate_h_index(citations)
        
        # Identify top papers
        papers_with_citations = [(paper, citation) for paper, citation in zip(papers, citations)]
        top_papers = sorted(papers_with_citations, key=lambda x: x[1], reverse=True)[:5]
        
        return {
            'total_citations': total_citations,
            'average_citations': np.mean(citations),
            'median_citations': np.median(citations),
            'h_index': h_index,
            'top_papers': [{'title': paper['title'], 'citations': citations} for paper, citations in top_papers],
            'highly_cited_papers': len([c for c in citations if c > 50])
        }
    
    def _analyze_venues(self, papers: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze publication venues"""
        venues = []
        
        for paper in papers:
            venue = paper.get('venue', paper.get('journal', paper.get('container-title', '')))
            if isinstance(venue, list):
                venue = venue[0] if venue else ''
            if venue:
                venues.append(venue)
        
        venue_counts = Counter(venues)
        
        # Classify venue types
        conference_indicators = ['conference', 'workshop', 'symposium', 'proceedings', 'acm', 'ieee']
        journal_indicators = ['journal', 'transactions', 'letters', 'review']
        
        conferences = 0
        journals = 0
        
        for venue in venues:
            venue_lower = venue.lower()
            if any(indicator in venue_lower for indicator in conference_indicators):
                conferences += 1
            elif any(indicator in venue_lower for indicator in journal_indicators):
                journals += 1
        
        return {
            'top_venues': dict(venue_counts.most_common(10)),
            'venue_diversity': len(set(venues)),
            'conference_papers': conferences,
            'journal_papers': journals,
            'venue_preference': 'conferences' if conferences > journals else 'journals' if journals > conferences else 'balanced'
        }
    
    def _analyze_research_trajectory(self, papers: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Analyze how research focus has evolved over time"""
        yearly_keywords = {}
        
        for paper in papers:
            year = self._extract_year(paper)
            if year:
                if year not in yearly_keywords:
                    yearly_keywords[year] = Counter()
                
                text = self._extract_text_content(paper).lower()
                for category, keywords in self.neural_ai_keywords.items():
                    for keyword in keywords:
                        if keyword.lower() in text:
                            yearly_keywords[year][category] += 1
        
        trajectory = []
        for year in sorted(yearly_keywords.keys()):
            if yearly_keywords[year]:
                top_category = yearly_keywords[year].most_common(1)[0][0]
                trajectory.append({
                    'year': year,
                    'primary_focus': top_category,
                    'category_distribution': dict(yearly_keywords[year])
                })
        
        return trajectory
    
    def _calculate_neural_ai_relevance(self, papers: List[Dict[str, Any]]) -> float:
        """Calculate overall relevance to Neural AI field"""
        if not papers:
            return 0.0
        
        relevance_scores = []
        
        for paper in papers:
            text = self._extract_text_content(paper).lower()
            score = 0.0
            
            # Category-based scoring with different weights
            category_weights = {
                'brain_computer_interface': 1.0,
                'neurotechnology': 0.9,
                'neural_decoding': 0.9,
                'neural_stimulation': 0.8,
                'neuroscience': 0.7,
                'neural_networks': 0.6,
                'machine_learning': 0.4
            }
            
            for category, keywords in self.neural_ai_keywords.items():
                weight = category_weights.get(category, 0.5)
                for keyword in keywords:
                    if keyword.lower() in text:
                        score += weight
                        break  # Only count once per category per paper
            
            # Normalize by number of categories
            relevance_scores.append(min(1.0, score / len(category_weights)))
        
        return np.mean(relevance_scores)
    
    def _analyze_recent_focus(self, papers: List[Dict[str, Any]], years: int = 3) -> List[str]:
        """Identify research focus in recent years"""
        current_year = datetime.now().year
        cutoff_year = current_year - years
        
        recent_papers = [
            paper for paper in papers 
            if self._extract_year(paper) and self._extract_year(paper) >= cutoff_year
        ]
        
        if not recent_papers:
            return []
        
        category_counts = Counter()
        for paper in recent_papers:
            text = self._extract_text_content(paper).lower()
            for category, keywords in self.neural_ai_keywords.items():
                for keyword in keywords:
                    if keyword.lower() in text:
                        category_counts[category] += 1
                        break
        
        return [category for category, count in category_counts.most_common(3)]
    
    def _identify_collaboration_opportunities(self, papers: List[Dict[str, Any]]) -> List[str]:
        """Identify potential collaboration opportunities based on research"""
        opportunities = []
        
        # Analyze recent research trends
        analysis = self._analyze_keywords(papers)
        recent_focus = self._analyze_recent_focus(papers)
        
        # Suggest complementary research areas
        if 'brain_computer_interface' in recent_focus:
            opportunities.extend([
                'Neural signal processing optimization',
                'Real-time BCI applications',
                'Clinical BCI translation'
            ])
        
        if 'machine_learning' in recent_focus:
            opportunities.extend([
                'Neural data interpretation',
                'Adaptive learning algorithms for BCI',
                'Personalized neural interfaces'
            ])
        
        if 'neurotechnology' in recent_focus:
            opportunities.extend([
                'Hardware-software integration',
                'Miniaturized neural devices',
                'Wireless neural communication'
            ])
        
        # Add general Neural AI opportunities
        opportunities.extend([
            'Cross-disciplinary neural AI research',
            'Neural AI ethics and safety',
            'Commercialization of neural technologies'
        ])
        
        return opportunities[:5]  # Return top 5 opportunities
    
    def _extract_text_content(self, paper: Dict[str, Any]) -> str:
        """Extract all text content from paper for analysis"""
        text_parts = []
        
        # Title
        title = paper.get('title', '')
        if isinstance(title, list):
            title = ' '.join(title)
        text_parts.append(title)
        
        # Abstract
        abstract = paper.get('abstract', paper.get('summary', ''))
        text_parts.append(abstract)
        
        # Keywords if available
        keywords = paper.get('keywords', paper.get('categories', []))
        if keywords:
            if isinstance(keywords, list):
                text_parts.extend(keywords)
            else:
                text_parts.append(str(keywords))
        
        return ' '.join(text_parts)
    
    def _extract_year(self, paper: Dict[str, Any]) -> Optional[int]:
        """Extract publication year from paper"""
        # Try different year fields
        year_fields = ['year', 'published', 'pub_year', 'date']
        
        for field in year_fields:
            year_value = paper.get(field)
            if year_value:
                if isinstance(year_value, int):
                    return year_value
                elif isinstance(year_value, str):
                    # Extract year from date string
                    year_match = re.search(r'(\d{4})', year_value)
                    if year_match:
                        return int(year_match.group(1))
        
        return None
    
    def _extract_authors(self, paper: Dict[str, Any]) -> List[str]:
        """Extract author names from paper"""
        authors = paper.get('authors', [])
        
        if not authors:
            return []
        
        author_names = []
        for author in authors:
            if isinstance(author, str):
                author_names.append(author)
            elif isinstance(author, dict):
                name = author.get('name', author.get('given', '') + ' ' + author.get('family', ''))
                if name.strip():
                    author_names.append(name.strip())
        
        return author_names
    
    def _calculate_h_index(self, citations: List[int]) -> int:
        """Calculate h-index from citation counts"""
        if not citations:
            return 0
        
        citations_sorted = sorted(citations, reverse=True)
        h_index = 0
        
        for i, citation_count in enumerate(citations_sorted, 1):
            if citation_count >= i:
                h_index = i
            else:
                break
        
        return h_index