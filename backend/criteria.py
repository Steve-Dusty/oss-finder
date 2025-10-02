"""
Hardcoded criteria for GitHub repository search based on parsed PDF content.
This defines what we look for when matching repositories to project documentation.
"""

SEARCH_CRITERIA = {
    "primary_topics": [
        # Extract these from PDF: main research areas, methodologies, technologies mentioned
        "machine-learning",
        "deep-learning", 
        "neural-networks",
        "computer-vision",
        "natural-language-processing",
        "data-science",
        "reinforcement-learning"
    ],
    
    "programming_languages": [
        # Prefer repos in these languages
        "Python",
        "JavaScript", 
        "TypeScript",
        "C++",
        "Java",
        "Go",
        "Rust"
    ],
    
    "repository_filters": {
        "min_stars": 100,           # Minimum GitHub stars
        "min_forks": 10,            # Minimum forks
        "max_age_days": 1825,       # Max 5 years old
        "must_have_readme": True,    # Must have README
        "must_be_active": True,      # Updated in last 12 months
        "exclude_archived": True,    # Skip archived repos
        "preferred_licenses": [      # Open source licenses
            "MIT",
            "Apache-2.0", 
            "BSD-3-Clause",
            "GPL-3.0",
            "MPL-2.0"
        ]
    },
    
    "matching_weights": {
        # How to score repository relevance
        "topic_match": 0.4,          # 40% weight on topic matching
        "description_similarity": 0.3, # 30% weight on description similarity to project
        "readme_similarity": 0.2,     # 20% weight on README similarity
        "popularity": 0.1             # 10% weight on stars/forks
    },
    
    "extraction_targets": {
        # What to extract from PDF
        "abstract": True,
        "keywords": True,
        "methodology": True,
        "technologies": True,
        "frameworks_mentioned": True,
        "datasets": True,
        "algorithms": True,
        "citations": False  # Optional: might be useful later
    },
    
    "search_strategy": {
        "max_results_per_query": 10,
        "max_total_results": 30,
        "use_semantic_search": True,
        "use_keyword_search": True,
        "combine_results": True
    }
}

# Domain-specific keyword mappings
DOMAIN_KEYWORDS = {
    "machine_learning": [
        "tensorflow", "pytorch", "scikit-learn", "keras", "xgboost",
        "lightgbm", "catboost", "mlflow", "model-training", "neural-network"
    ],
    "computer_vision": [
        "opencv", "yolo", "detectron", "mmdetection", "image-processing",
        "object-detection", "semantic-segmentation", "image-classification"
    ],
    "nlp": [
        "transformers", "bert", "gpt", "spacy", "nltk", "huggingface",
        "language-model", "text-processing", "sentiment-analysis"
    ],
    "data_science": [
        "pandas", "numpy", "matplotlib", "seaborn", "jupyter",
        "data-analysis", "visualization", "statistics"
    ],
    "web_frameworks": [
        "react", "nextjs", "vue", "angular", "django", "flask",
        "fastapi", "express", "spring-boot"
    ]
}

def get_search_keywords(domain: str) -> list[str]:
    """Get relevant keywords for a specific domain."""
    return DOMAIN_KEYWORDS.get(domain.lower().replace("-", "_").replace(" ", "_"), [])

def should_include_repo(repo_data: dict) -> bool:
    """
    Determine if a repository meets our criteria.
    
    Args:
        repo_data: Dictionary with repo info (stars, forks, last_updated, etc.)
    
    Returns:
        bool: True if repo meets criteria
    """
    filters = SEARCH_CRITERIA["repository_filters"]
    
    # Check stars
    if repo_data.get("stars", 0) < filters["min_stars"]:
        return False
    
    # Check forks
    if repo_data.get("forks", 0) < filters["min_forks"]:
        return False
    
    # Check if archived
    if filters["exclude_archived"] and repo_data.get("archived", False):
        return False
    
    # Check README
    if filters["must_have_readme"] and not repo_data.get("has_readme", False):
        return False
    
    return True
