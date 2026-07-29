import json
import re

from openai import OpenAI
from database import SessionLocal
from models import Url  

client = OpenAI()

def find_competitors(state):   

    brand_name = state["brand_name"]
    niche = state["niche"]
    target_audience = state["target_audience"]

    system_prompt = """
    You are a Market Intelligence Analyst.

    Use the web_search tool.

    Rules:

    - Return ONLY a JSON array.
    - No explanation.
    - No markdown.
    - No citations.
    - No bullet points.
    - No text before or after the JSON.
    - Return the company website only.
    - Do not return blog URLs.
    - Do not return article URLs.
    - Do not return comparison pages.
    - Do not return resource pages.
    - Return exactly 5 unique competitor root domains.  

    Example:

    [
    "https://copy.ai",
    "https://writesonic.com",
    "https://jasper.ai"
    ]
    """     
    user_prompt = f"Find 5 direct competitors for '{brand_name}' in the '{niche}' sector and the following target auidence:'{target_audience}' , You need to use the web_search tool to find relevant results, make sure all the competitors fall in the same sector and share The same target audience, make sure all the results come from the tool, dont make anything up,"       

    try:

        response = client.responses.create(     
            model="gpt-4o",
            instructions=system_prompt,
            tools=[
                {
                    "type": "web_search"
                }
            ],
            input=user_prompt
        )   

        raw = response.output_text.strip()

        match = re.search(r"\[\s*(?:\".*?\"\s*,?\s*)+\]", raw, re.DOTALL)

        if match:
            raw = match.group(0)

        raw = raw.replace("```json", "").replace("```", "").strip()

        competitors = json.loads(raw)

        cleaned_urls = []  

        for url in competitors:

            if not url.startswith("http"):
                url = "https://" + url

            cleaned_urls.append(url.rstrip("/"))

        state["competitor_urls"] = cleaned_urls

        db = SessionLocal()

        try:
            for url in cleaned_urls:

                row = Url(
                    user_requests_id=state["user_request_id"],
                    competitor_urls=url
                )

                db.add(row)

            db.commit()

        except Exception as e:

            db.rollback()
            print("DB Error:", e)

        finally:

            db.close()          

        print("\n" + "=" * 60)
        print("               COMPETITOR RESULTS")
        print("=" * 60)

        for index, url in enumerate(cleaned_urls, start=1):
            print(f"{index}. {url}")

        print("\n" + "=" * 60)
        print(f"Total Competitors : {len(cleaned_urls)}")
        print("Status            : Saved successfully")
        print("=" * 60)

    except Exception as e:

        print("Competitor Search Error")
        print(e)

        state["competitor_urls"] = []

    if not state["competitor_urls"]:
        state["workflow_success"] = False
        state["message"] = "No competitors found."
        return state

    state["workflow_success"] = True
    return state    

def find_blog_urls(state):      

    competitors = state["competitor_urls"]

    system_prompt = """
    You are an expert web research assistant.

    You MUST use the web_search tool.

    Your task is to find the OFFICIAL BLOG URL for each competitor website.

    Rules:

    1. Search EACH competitor website independently.
    2. The returned blog URL MUST belong to the EXACT SAME root domain as the competitor website.
    3. The root domain must match exactly.
    4. Never substitute a similar company or similar domain.
    5. Never return a blog from another company.
    6. Never invent URLs.
    7. Verify the blog URL exists before returning it.
    8. If no official blog exists, return null.

    Allowed blog sections include:

    - /blog
    - /blogs
    - /articles
    - /resources
    - /insights
    - /news
    - /knowledge-center
    - /learning-center

    Do NOT return:

    - Homepage
    - Product pages
    - Pricing pages
    - Contact pages
    - Login pages
    - Documentation
    - Support pages
    - Community pages
    - Third-party websites
    - Review websites
    - Wikipedia
    - Comparison articles

    Examples

    Competitor:
    https://copy.ai

    Correct:
    https://copy.ai/blog

    Wrong:
    https://medium.com/copy-ai

    Wrong:
    https://copyai.co/blog

    Competitor:
    https://beaconthermography.com

    Correct:
    https://beaconthermography.com/blog

    Wrong:
    https://beaconcrm.org/blog

    Competitor:
    https://company.com

    If no official blog exists:

    null

    Output Requirements:

    - Return ONLY valid JSON.
    - Keep every competitor URL exactly as the JSON key.
    - Do not omit competitors.
    - Use null when no official blog exists.
    - No markdown.
    - No explanation.
    - No extra text.
    """

    user_prompt = f"""
    Find the OFFICIAL blog URL for every competitor website below.

    Competitors:

    {json.dumps(competitors, indent=2)}

    Instructions:

    - Search every competitor independently.
    - Verify the returned blog belongs to the SAME root domain.
    - Do NOT guess.
    - Do NOT use similar company names.
    - Do NOT use third-party websites.
    - If no official blog exists, return null.
    - Preserve every competitor as a JSON key.
    - Return ONLY valid JSON.

    Expected format:

    {{
        "https://copy.ai": "https://copy.ai/blog",
        "https://writesonic.com": "https://writesonic.com/blog",
        "https://company.com": null
    }}
    """   

    try:

        response = client.responses.create(
            model="gpt-4o",
            instructions=system_prompt,
            tools=[
                {
                    "type": "web_search"
                }
            ],
            input=user_prompt
        )

        raw = response.output_text.strip()

        match = re.search(r"\{[\s\S]*\}", raw)

        if match:
            raw = match.group(0)

        raw = raw.replace("```json", "").replace("```", "").strip()

        blog_mapping = json.loads(raw)

        state["blog_urls"] = [
            blog
            for blog in blog_mapping.values()
            if blog is not None
        ]

        db = SessionLocal()

        try:

            for competitor, blog in blog_mapping.items():

                db.query(Url).filter(
                    Url.user_requests_id == state["user_request_id"],
                    Url.competitor_urls == competitor
                ).update(
                    {
                        "blogs_urls": [blog]
                    }
                )

            db.commit()

            rows = db.query(Url).filter(
                Url.user_requests_id == state["user_request_id"]
            ).all()

            print("\n" + "=" * 60)
            print("               BLOG URL RESULTS")
            print("=" * 60)

            found_count = 0
            not_found_count = 0

            for index, (competitor, blog) in enumerate(blog_mapping.items(), start=1):
                if blog:
                    found_count += 1
                else:
                    not_found_count += 1

                print(f"\n{index}. Competitor : {competitor}")
                print(f"   Blog URL   : {blog if blog else 'Not Found'}")

            print("\n" + "=" * 60)
            print(f"Total Competitors   : {len(blog_mapping)}")
            print(f"Blog URLs Found     : {found_count}")
            print(f"Blog URLs Not Found : {not_found_count}")
            print("Status               : Saved successfully")
            print("=" * 60)

        except Exception as e:

            db.rollback()
            print("DB Error:", e)

        finally:

            db.close()      

    except Exception as e:

        print("Blog URL Search Error")
        print(e)

        state["blog_urls"] = []

    if not state["blog_urls"]:
        state["workflow_success"] = False
        state["message"] = "No blog URLs found."
        return state

    state["workflow_success"] = True
    return state    