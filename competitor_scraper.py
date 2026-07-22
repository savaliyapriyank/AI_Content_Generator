import time         
from firecrawl import Firecrawl         
from database import SessionLocal        
from models import CompetitorArticle  
import os       

def scrape_competitor_articles(state: ContentRunState):
    app = Firecrawl(api_key=os.getenv("FIRECRAWL_API_KEY"))  

    db = SessionLocal()                   

    all_articles = []    

    blog_urls = state["blog_urls"]     

    for url in blog_urls:           

        print(f"\nCrawling: {url}")     

        success = False             

        while not success:            

            try:

                crawl_result = app.crawl(
                    url,
                    limit=10,
                    crawl_entire_domain=False,
                    sitemap="include",
                    max_discovery_depth=2,
                    scrape_options={
                        "formats": ["markdown"],
                        "onlyMainContent": True         
                    }
                )

                pages = crawl_result.data or []

                print("Pages Crawled:", len(pages))

                for page in pages:

                    data = page.model_dump()

                    markdown = data.get("markdown", "")

                    if markdown and markdown.strip():
                        all_articles.append({
                            "url": data.get("metadata", {}).get("sourceURL", ""),
                            "content": markdown
                        })
                
                success = True

            except Exception as e:      

                if "Rate Limit" in str(e):      
                    print("Rate limit hit. Waiting 15 seconds...")          
                    time.sleep(15)

                else:
                    print(f"Crawl Error: {e}")
                    success = True 
                          
    article = CompetitorArticle(
    user_requests_id=state["user_request_id"],
    article_content=all_articles
    )

    db.add(article)

    try:

        # all crawling code

        db.commit() 

    finally:

        db.close()     

    state["competitor_articles"] = all_articles

    return state                     