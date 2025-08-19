import re
import html

def clean_text(text):
    """
    Clean text by removing HTML tags, URLs, and special characters
    
    Args:
        text (str): Input text to clean
        
    Returns:
        str: Cleaned text
    """
    if not text or not isinstance(text, str):
        return ""
    
    # Decode HTML entities
    text = html.unescape(text)
    
    # Remove HTML tags
    text = re.sub(r'<[^>]*?>', '', text)
    
    # Remove URLs
    text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', text)
    
    # Remove special characters but keep basic punctuation
    text = re.sub(r'[^\w\s.,!?;:-]', '', text)
    
    # Replace multiple spaces with a single space
    text = re.sub(r'\s{2,}', ' ', text)
    
    # Trim leading and trailing whitespace
    text = text.strip()
    
    return text

def validate_email(email_text):
    """
    Validate that generated email has proper structure
    
    Args:
        email_text (str): Generated email text
        
    Returns:
        bool: True if email appears valid
    """
    if not email_text:
        return False
    
    # Check for basic email components
    has_greeting = bool(re.search(r'(dear|hello|hi|greetings)', email_text.lower()))
    has_intro = bool(re.search(r'(introduc|my name|i am|we are)', email_text.lower()))
    has_body = len(email_text.split()) > 50  # At least 50 words
    has_closing = bool(re.search(r'(sincerely|regards|best|thank you)', email_text.lower()))
    
    return has_greeting and has_intro and has_body and has_closing

def extract_skills(text):
    """
    Extract potential skills from text
    
    Args:
        text (str): Text to extract skills from
        
    Returns:
        list: List of potential skills
    """
    # Common tech skills pattern
    skill_patterns = [
        r'\b(?:python|javascript|java|typescript|html|css|react|angular|vue|node\.js|express)\b',
        r'\b(?:aws|azure|gcp|cloud|docker|kubernetes|terraform|ansible)\b',
        r'\b(?:sql|nosql|mysql|postgresql|mongodb|redis|elasticsearch)\b',
        r'\b(?:machine learning|ml|ai|deep learning|nlp|computer vision|tensorflow|pytorch)\b',
        r'\b(?:agile|scrum|devops|ci\/cd|tdd|bdd)\b'
    ]
    
    skills = set()
    text_lower = text.lower()
    
    for pattern in skill_patterns:
        matches = re.findall(pattern, text_lower)
        skills.update(matches)
    
    return list(skills)