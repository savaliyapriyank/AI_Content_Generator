from competitor_search import find_competitors, find_blog_urls            
from competitor_scraper import scrape_competitor_articles     
from competitor_titles import generate_titles           

def run_competitor_pipeline(state):

    state = find_competitors(state)

    if not state.get("competitor_urls"):
        state["workflow_success"] = False
        state["message"] = "No competitors found."
        return state

    state = find_blog_urls(state)

    if not state.get("blog_urls"):
        state["workflow_success"] = False
        state["message"] = "No blog URLs found."
        return state

    state = scrape_competitor_articles(state)

    if not state.get("competitor_articles"):
        state["workflow_success"] = False
        state["message"] = "No competitor articles found."
        return state

    state = generate_titles(state)

    if not state.get("titles"):
        state["workflow_success"] = False
        state["message"] = "No SEO titles generated."
        return state

    state["workflow_success"] = True

    return state   

    