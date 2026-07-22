from competitor_search import find_competitors, find_blog_urls            
from competitor_scraper import scrape_competitor_articles     
from competitor_titles import generate_titles           

def run_competitor_pipeline(state):       

    state = find_competitors(state)

    state = find_blog_urls(state)       

    state = scrape_competitor_articles(state)       

    state = generate_titles(state)

    return state    