import re
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from config.settings import settings


@dataclass
class ScoringCriteria:
    target_companies: List[str]
    target_universities: List[str]
    target_keywords: List[str]
    position_keywords: List[str]
    weights: Dict[str, float]


class ProfileScorer:
    def __init__(self):
        self.criteria = ScoringCriteria(
            target_companies=settings.target_companies,
            target_universities=settings.target_universities,
            target_keywords=settings.target_keywords,
            position_keywords=[
                "Neural", "Brain", "BCI", "Neurotechnology", "AI", "Machine Learning",
                "Data Scientist", "Research", "PhD", "Engineer", "Director", "VP",
                "Principal", "Senior", "Lead", "Manager"
            ],
            weights={
                'company_match': 0.25,
                'university_match': 0.20,
                'position_relevance': 0.20,
                'keyword_density': 0.15,
                'mutual_connections': 0.10,
                'experience_level': 0.10
            }
        )
    
    def score_profile(self, profile_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate relevance score for a profile"""
        scores = {
            'company_score': self._score_company(profile_data),
            'university_score': self._score_university(profile_data),
            'position_score': self._score_position(profile_data),
            'keyword_score': self._score_keywords(profile_data),
            'mutual_connections_score': self._score_mutual_connections(profile_data),
            'experience_score': self._score_experience(profile_data)
        }
        
        # Calculate weighted total score
        total_score = sum(
            scores[score_type.replace('_score', '') + '_score'] * self.criteria.weights[score_type.replace('_score', '') + '_match' if 'company' in score_type or 'university' in score_type else score_type.replace('_score', '') + ('_density' if 'keyword' in score_type else '_relevance' if 'position' in score_type else '_connections' if 'mutual' in score_type else '_level')]
            for score_type in scores.keys()
        )
        
        # Normalize to 0-100 scale
        total_score = min(100, max(0, total_score * 100))
        
        return {
            'relevance_score': round(total_score, 2),
            'component_scores': scores,
            'matching_reasons': self._get_matching_reasons(profile_data, scores),
            'priority_level': self._get_priority_level(total_score)
        }
    
    def _score_company(self, profile_data: Dict[str, Any]) -> float:
        """Score based on current company relevance"""
        current_company = profile_data.get('current_company', '').lower()
        
        if not current_company:
            return 0.0
        
        # Direct match with target companies
        for target_company in self.criteria.target_companies:
            if target_company.lower() in current_company:
                return 1.0
        
        # Partial matches or related companies
        neural_ai_indicators = [
            'neura', 'brain', 'ai', 'artificial intelligence', 'machine learning',
            'deep learning', 'cognitive', 'neural network', 'neurotechnology'
        ]
        
        score = 0.0
        for indicator in neural_ai_indicators:
            if indicator in current_company:
                score += 0.3
        
        # Tech companies bonus
        tech_companies = [
            'google', 'microsoft', 'apple', 'amazon', 'meta', 'facebook',
            'nvidia', 'intel', 'ibm', 'salesforce', 'tesla'
        ]
        
        for tech_company in tech_companies:
            if tech_company in current_company:
                score += 0.5
                break
        
        return min(1.0, score)
    
    def _score_university(self, profile_data: Dict[str, Any]) -> float:
        """Score based on educational background"""
        education = profile_data.get('education', [])
        
        if not education:
            return 0.0
        
        max_score = 0.0
        
        for edu in education:
            school = edu.get('school', '').lower()
            degree = edu.get('degree', '').lower()
            
            # Check for target universities
            for target_uni in self.criteria.target_universities:
                if target_uni.lower() in school:
                    max_score = max(max_score, 1.0)
                    break
            
            # Check for relevant degrees
            relevant_fields = [
                'computer science', 'electrical engineering', 'biomedical engineering',
                'neuroscience', 'cognitive science', 'artificial intelligence',
                'machine learning', 'data science', 'robotics', 'bioengineering'
            ]
            
            for field in relevant_fields:
                if field in degree:
                    max_score = max(max_score, 0.7)
                    break
            
            # PhD bonus
            if 'phd' in degree or 'ph.d' in degree or 'doctor' in degree:
                max_score = max(max_score, 0.8)
        
        return max_score
    
    def _score_position(self, profile_data: Dict[str, Any]) -> float:
        """Score based on current position relevance"""
        position = profile_data.get('position', '').lower()
        headline = profile_data.get('raw_data', {}).get('headline', '').lower()
        
        combined_text = f"{position} {headline}"
        
        if not combined_text.strip():
            return 0.0
        
        score = 0.0
        
        # Check for position keywords
        for keyword in self.criteria.position_keywords:
            if keyword.lower() in combined_text:
                if keyword.lower() in ['neural', 'brain', 'bci', 'neurotechnology']:
                    score += 0.4  # Higher weight for neural-specific terms
                else:
                    score += 0.2
        
        # Seniority bonus
        seniority_terms = ['senior', 'lead', 'principal', 'director', 'vp', 'head', 'chief']
        for term in seniority_terms:
            if term in combined_text:
                score += 0.3
                break
        
        # Research bonus
        if any(term in combined_text for term in ['research', 'scientist', 'phd']):
            score += 0.3
        
        return min(1.0, score)
    
    def _score_keywords(self, profile_data: Dict[str, Any]) -> float:
        """Score based on keyword density in profile content"""
        # Combine all text content
        text_sources = [
            profile_data.get('profile_summary', ''),
            profile_data.get('position', ''),
            profile_data.get('raw_data', {}).get('headline', ''),
        ]
        
        # Add experience descriptions
        for exp in profile_data.get('experience', []):
            text_sources.extend([
                exp.get('title', ''),
                exp.get('company', ''),
            ])
        
        combined_text = ' '.join(text_sources).lower()
        
        if not combined_text.strip():
            return 0.0
        
        # Count keyword matches
        keyword_matches = 0
        total_keywords = len(self.criteria.target_keywords)
        
        for keyword in self.criteria.target_keywords:
            if keyword.lower() in combined_text:
                keyword_matches += 1
        
        return keyword_matches / total_keywords if total_keywords > 0 else 0.0
    
    def _score_mutual_connections(self, profile_data: Dict[str, Any]) -> float:
        """Score based on mutual connections"""
        mutual_connections = profile_data.get('mutual_connections', 0)
        
        if mutual_connections == 0:
            return 0.0
        elif mutual_connections < 5:
            return 0.3
        elif mutual_connections < 10:
            return 0.6
        elif mutual_connections < 20:
            return 0.8
        else:
            return 1.0
    
    def _score_experience(self, profile_data: Dict[str, Any]) -> float:
        """Score based on experience level and career progression"""
        experience = profile_data.get('experience', [])
        
        if not experience:
            return 0.0
        
        # Count total positions
        num_positions = len(experience)
        
        # Look for career progression indicators
        progression_score = 0.0
        
        if num_positions >= 5:
            progression_score += 0.4
        elif num_positions >= 3:
            progression_score += 0.3
        elif num_positions >= 2:
            progression_score += 0.2
        
        # Look for relevant companies in experience
        relevant_experience = 0
        for exp in experience:
            company = exp.get('company', '').lower()
            title = exp.get('title', '').lower()
            
            # Check if worked at relevant companies
            for target_company in self.criteria.target_companies:
                if target_company.lower() in company:
                    relevant_experience += 0.3
                    break
            
            # Check for relevant titles
            for keyword in self.criteria.position_keywords:
                if keyword.lower() in title:
                    relevant_experience += 0.1
                    break
        
        return min(1.0, progression_score + relevant_experience)
    
    def _get_matching_reasons(self, profile_data: Dict[str, Any], scores: Dict[str, float]) -> List[str]:
        """Generate human-readable reasons for high relevance score"""
        reasons = []
        
        if scores['company_score'] > 0.7:
            company = profile_data.get('current_company', '')
            reasons.append(f"Works at relevant company: {company}")
        
        if scores['university_score'] > 0.7:
            education = profile_data.get('education', [])
            for edu in education:
                school = edu.get('school', '')
                if any(target.lower() in school.lower() for target in self.criteria.target_universities):
                    reasons.append(f"Studied at target university: {school}")
                    break
        
        if scores['position_score'] > 0.5:
            position = profile_data.get('position', '')
            if position:
                reasons.append(f"Relevant position: {position}")
        
        if scores['keyword_score'] > 0.3:
            reasons.append("Strong keyword match in profile content")
        
        if scores['mutual_connections_score'] > 0.5:
            mutual = profile_data.get('mutual_connections', 0)
            reasons.append(f"Good mutual connections: {mutual}")
        
        return reasons
    
    def _get_priority_level(self, score: float) -> str:
        """Assign priority level based on total score"""
        if score >= 80:
            return "high"
        elif score >= 60:
            return "medium"
        elif score >= 40:
            return "low"
        else:
            return "very_low"
    
    def batch_score_profiles(self, profiles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Score multiple profiles and sort by relevance"""
        scored_profiles = []
        
        for profile in profiles:
            scoring_result = self.score_profile(profile)
            profile.update(scoring_result)
            scored_profiles.append(profile)
        
        # Sort by relevance score (highest first)
        scored_profiles.sort(key=lambda x: x['relevance_score'], reverse=True)
        
        return scored_profiles