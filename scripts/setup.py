#!/usr/bin/env python3
"""
Setup script for NeuroConnect
Initializes the system and creates sample data
"""

import asyncio
import os
import sys
from pathlib import Path

# Add parent directory to Python path
sys.path.append(str(Path(__file__).parent.parent))

from sqlalchemy.orm import Session
from app.core.database import SessionLocal, create_tables
from app.models.profile import Profile
from config.settings import settings


def create_sample_profiles():
    """Create sample profiles for testing"""
    db = SessionLocal()
    
    try:
        sample_profiles = [
            {
                "linkedin_url": "https://linkedin.com/in/sample-neural-engineer",
                "name": "Dr. Sarah Chen",
                "current_company": "Neuralink",
                "position": "Senior Neural Engineer",
                "location": "San Francisco, CA",
                "profile_summary": "Neural engineer specializing in brain-computer interfaces and signal processing. PhD from Stanford in Electrical Engineering with focus on neural prosthetics.",
                "education": [
                    {
                        "school": "Stanford University",
                        "degree": "PhD, Electrical Engineering",
                        "years": "2015-2019"
                    },
                    {
                        "school": "Carnegie Mellon University", 
                        "degree": "BS, Biomedical Engineering",
                        "years": "2011-2015"
                    }
                ],
                "research_interests": ["Brain-Computer Interface", "Neural Signal Processing", "Machine Learning"],
                "mutual_connections": 12,
                "relevance_score": 95.5
            },
            {
                "linkedin_url": "https://linkedin.com/in/sample-ai-researcher",
                "name": "Dr. Michael Rodriguez",
                "current_company": "Meta Reality Labs",
                "position": "AI Research Scientist",
                "location": "Menlo Park, CA",
                "profile_summary": "AI researcher focused on neural networks and their applications in brain-computer interfaces. Published 30+ papers in top-tier venues.",
                "education": [
                    {
                        "school": "MIT",
                        "degree": "PhD, Computer Science",
                        "years": "2016-2020"
                    }
                ],
                "research_interests": ["Artificial Intelligence", "Neural Networks", "Computational Neuroscience"],
                "mutual_connections": 8,
                "relevance_score": 87.3
            },
            {
                "linkedin_url": "https://linkedin.com/in/sample-neurotechnology-ceo",
                "name": "Emma Thompson",
                "current_company": "Kernel",
                "position": "CEO & Co-Founder",
                "location": "Los Angeles, CA", 
                "profile_summary": "Serial entrepreneur building the future of neurotechnology. Previously founded two successful startups in the AI space.",
                "education": [
                    {
                        "school": "Carnegie Mellon University",
                        "degree": "MS, Robotics",
                        "years": "2012-2014"
                    }
                ],
                "research_interests": ["Neurotechnology", "Entrepreneurship", "Neural Interfaces"],
                "mutual_connections": 15,
                "relevance_score": 92.1
            },
            {
                "linkedin_url": "https://linkedin.com/in/sample-bci-professor",
                "name": "Prof. David Kim",
                "current_company": "University of California, Berkeley",
                "position": "Professor of Bioengineering",
                "location": "Berkeley, CA",
                "profile_summary": "Professor researching brain-computer interfaces and neural prosthetics. Leading the BCI lab with 20+ PhD students and postdocs.",
                "education": [
                    {
                        "school": "Caltech",
                        "degree": "PhD, Bioengineering",
                        "years": "2005-2010"
                    }
                ],
                "research_interests": ["Brain-Computer Interface", "Neural Prosthetics", "Bioengineering"],
                "mutual_connections": 6,
                "relevance_score": 89.7
            }
        ]
        
        for profile_data in sample_profiles:
            # Check if profile already exists
            existing = db.query(Profile).filter(Profile.linkedin_url == profile_data["linkedin_url"]).first()
            if not existing:
                profile = Profile(**profile_data)
                db.add(profile)
        
        db.commit()
        print("✅ Sample profiles created successfully")
        
    except Exception as e:
        print(f"❌ Error creating sample profiles: {e}")
        db.rollback()
    finally:
        db.close()


def check_environment():
    """Check if all required environment variables are set"""
    required_vars = [
        "DATABASE_URL",
        "REDIS_URL", 
        "ANTHROPIC_API_KEY"
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print("❌ Missing required environment variables:")
        for var in missing_vars:
            print(f"   - {var}")
        print("\nPlease set these variables in your .env file")
        return False
    
    print("✅ All required environment variables are set")
    return True


def main():
    """Main setup function"""
    print("🚀 Setting up NeuroConnect...")
    
    # Check environment
    if not check_environment():
        sys.exit(1)
    
    # Create database tables
    print("📊 Creating database tables...")
    try:
        create_tables()
        print("✅ Database tables created")
    except Exception as e:
        print(f"❌ Error creating tables: {e}")
        sys.exit(1)
    
    # Create sample data
    print("👥 Creating sample profiles...")
    create_sample_profiles()
    
    print("\n🎉 NeuroConnect setup complete!")
    print("\nNext steps:")
    print("1. Start the API server: python main.py")
    print("2. Start the Streamlit dashboard: streamlit run streamlit_app.py")
    print("3. Visit the dashboard at: http://localhost:8501")
    print("4. API documentation at: http://localhost:8000/docs")


if __name__ == "__main__":
    main()