from typing import TypedDict        
from langgraph.graph import StateGraph, START , END              
from openai import OpenAI                
import json           
from competitor_workflow import run_competitor_pipeline
from competitor_blog import run_blog_pipeline         
import re       
from dotenv import load_dotenv   
   
load_dotenv()       

client = OpenAI() 

def parse_json_response(text):          
    text = text.strip()     

    # Remove markdown fences
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)

    match = re.search(r"\{[\s\S]*\}", text)

    if match:
        text = match.group(0)

    return json.loads(text)                            

class OrchestratorState(TypedDict, total=False):

    # User
    user_id: int
    email: str
    password: str
    role: str
    credit: int

    # Request
    user_request_id: int
    user_request: str

    # Business
    niche: str
    brand_name: str
    target_audience: str
    brand_voice: str
    key_topics: str
    country_name: str

    # Workflow
    number_of_titles: int
    use_existing_context: bool
    generate_titles: bool
    generate_blog: bool

    # Pipeline Data
    competitor_urls: list
    blog_urls: list
    competitor_articles: list
    titles: list
    blogs: list


def validate_request(state):                    

    prompt = f"""
    Validate whether the user requests AI content generation.

    Valid intents:      
    - competitor research
    - find competitors
    - generate SEO titles
    - generate blog
    - write article
    - use competitor_context.md     

    Return:
    {{"status":"valid"}}        

    or

    {{"status":"invalid","message":"Please enter a valid AI content generation request."}}

    User Request:
    {state["user_request"]}

    Return ONLY JSON.
    """             

    response = client.responses.create(
        model="gpt-4o",
        input=prompt
    )           

    return parse_json_response(response.output_text)   
       

def planner_agent(state):                

    prompt = f"""       
    You are an AI Workflow Planner.     

    Your job is to EXTRACT information from the user's request.

    Workflow Available  

    1. Competitor Research  
    - Find competitors
    - Find blog URLs
    - Scrape competitor articles
    - Generate SEO titles

    2. Blog Generation
    - Generate blogs using the titles and competitor context

   Extract the requested number of SEO titles from the user's request.

    Rules:

    1. Find the SEO title count first.
    2. If the user specifies a title count, return that exact number.
    3. Accept:
    - Digits (1, 2, 5, 10, 20...)
    - Number words (one, two, five, ten...)
    - Minor spelling mistakes (fiye→5, twnty→20)
    - "a dozen" = 12
    4. Use the default value of 10 ONLY if no title count is mentioned and 0.
    5. Never replace an explicit number with the default.
    6. If multiple different title counts are mentioned (e.g. 5 and 6, five and ten), return:
    
    {{
    "status": "need_clarification",
    "message": "Please specify only one SEO title count."
    }}      

    7. Never invent or guess numbers.
    8. Return ONLY valid JSON.          
        
    If the user says:
    - Use competitor_context.md
    - Use existing competitor context       

    Return:         

    "use_existing_context": true        

    Otherwise return:

    "use_existing_context": false           

    Return ONLY valid JSON.         

    Format:     

    Success         

    {{
    "status":"success",
    "number_of_titles":15,
    "generate_titles":true,
    "generate_blog":true,
    "use_existing_context":false
    }}    

    Clarification

    {{
    "status":"need_clarification",
    "message":"Please specify only one SEO title count."
    }}            

    User Request:
    {state["user_request"]}             
    """       

    response = client.responses.create(             
        model="gpt-4o",         
        input=prompt            
    )         

    result = parse_json_response(response.output_text)
    if result["status"] == "need_clarification":
        return result   

    state["number_of_titles"] = result["number_of_titles"]

    state["generate_titles"] = result["generate_titles"]    

    state["generate_blog"] = result["generate_blog"]

    state["use_existing_context"] = result["use_existing_context"]  

    return state

def router(state):

    if state.get("use_existing_context"):

        if state.get("generate_titles") or state.get("generate_blog"):
            return "competitor"

        return END

    return "competitor"               
         
def competitor_node(state):     

    # print("\nRunning Competitor Pipeline...\n")

    result = run_competitor_pipeline(state)

    state.update(result)

    return state       

def after_competitor(state):        

    if state.get("generate_blog"):
        return "blog"

    return END

def blog_node(state):

    # print("\nRunning Blog Pipeline...\n")       

    result = run_blog_pipeline(state)           

    state.update(result)        

    return state        

graph = StateGraph(OrchestratorState)

graph.add_node("planner", planner_agent)
graph.add_node("competitor", competitor_node)
graph.add_node("blog", blog_node)

graph.add_edge(START, "planner")

graph.add_conditional_edges(
    "planner",
    router,
    {
        "competitor": "competitor",
        "blog": "blog",
        END: END,
    },
)

graph.add_conditional_edges(
    "competitor",
    after_competitor,
    {
        "blog": "blog",
        END: END,
    },
)

graph.add_edge("blog", END)               

workflow = graph.compile()      

initial_state = {                    

    "user_request": """             
    Use competitor_context.md and                           
    Generate 2 SEO titles.          
    Then generate blogs.            
    """,

    "niche": "thermography",
    "brand_name": "MindlyticAI",
    "target_audience": "Elite concierge medical clinics",
    "brand_voice": "Professional",
    "key_topics": "Precision medicine",
    "country_name": "India",
    "competitor_urls": [],
    "blog_urls": [],
    "competitor_articles": [],
    "titles": [],
    "blogs": []
}           

# result = workflow.invoke(initial_state)                                         