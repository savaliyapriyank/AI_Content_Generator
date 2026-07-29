import json     
import re   
from dotenv import load_dotenv     
from openai import OpenAI 
from database import SessionLocal 
from models import Title                  

load_dotenv()   
client = OpenAI() 

def parse_json_response(text: str):

    text = text.strip()

    match = re.search(r"\[[\s\S]*\]", text)

    if match:
        text = match.group(0)

    text = text.replace("```json", "").replace("```", "").strip()

    return json.loads(text) 

def generate_titles(state): 

    articles = state["competitor_articles"] 
    
    if not articles:
        print("No competitor articles found. Cannot generate titles.")
        state["titles"] = []
        state["workflow_success"] = False
        state["message"] = "No competitor articles found."
        return state
    
    number_of_titles = state["number_of_titles"]        
                         
    competitor_context = ""

    for article in articles:

        content = article["content"]

        if len(content) > 1200:
            content = content[:600] + "\n\n...\n\n" + content[-600:]

        competitor_context += f"""

    Source URL:
    {article["url"]}

    Content:

    {content}

    ----------------------------------------

    """

    prompt = f"""       
    You are an SEO Content Strategist.          

    Analyze all competitor blog articles below.

    Understand the common topics, content gaps, search intent, and trends.

    Generate EXACTLY {number_of_titles} NEW blog titles that:

    - Are not copied from the articles.
    - Fill content gaps.
    - Have high SEO potential.
    - Match user search intent.
    - Are likely to rank on Google.
    - Return ONLY a valid JSON array.

    Example:

    [
    "Title 1",
    "Title 2"
    ]

    Competitor Context:         

    {competitor_context}                
    """

    response = client.responses.create(         
        model="gpt-4o",         
        input=prompt        
    )                   

    generated_titles = parse_json_response(response.output_text)    
    state["titles"] = generated_titles

    db = SessionLocal()

    try:

        row = Title(
            user_requests_id=state["user_request_id"],
            number_of_titles=state["number_of_titles"],
            title=generated_titles
        )

        db.add(row)
        db.commit()

    except Exception as e:

        db.rollback()
        print(f"DB Error: {e}")

    finally:

        db.close()

    print("\n" + "=" * 60)
    print("            TITLE RESULTS")
    print("=" * 60)
    print(f"Titles Generated : {len(generated_titles)}")
    print("Status           : Saved successfully")
    print("=" * 60)  

    if not state["titles"]:
        state["workflow_success"] = False
        state["message"] = "GPT generated no titles."
        return state

    state["workflow_success"] = True
    return state    

