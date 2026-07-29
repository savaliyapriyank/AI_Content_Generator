import time         
from firecrawl import Firecrawl         
from database import SessionLocal        
from models import CompetitorArticle  
import os       

def scrape_competitor_articles(state):
    app = Firecrawl(api_key=os.getenv("FIRECRAWL_API_KEY"))  

    db = SessionLocal()                   

    print("\n" + "=" * 60)
    print("           ARTICLE CRAWLING")
    print("=" * 60)

    all_articles = []
    blog_urls = state["blog_urls"]

    for index, url in enumerate(blog_urls, start=1):

        print(f"\n{index}. Crawling : {url}")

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

                print(f"   Pages Found : {len(pages)}")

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
                    print("   Rate limit hit. Waiting 15 seconds...")
                    time.sleep(15)
                else:
                    print(f"   Crawl Error : {e}")
                    success = True
                          
    article = CompetitorArticle(
    user_requests_id=state["user_request_id"],
    article_content=all_articles
    )

    db.add(article)

    try:
        db.commit() 

        print("\n" + "=" * 60)
        print("          CRAWLING RESULT")
        print("=" * 60)
        print(f"Blog URLs Crawled : {len(blog_urls)}")
        print(f"Articles Saved    : {len(all_articles)}")
        print("Status            : Saved successfully")
        print("=" * 60)

    finally:
        db.close()     

    state["competitor_articles"] = all_articles

    if not state["competitor_articles"]:
        state["workflow_success"] = False
        state["message"] = "No articles scraped."
        return state

    state["workflow_success"] = True
    return state                    