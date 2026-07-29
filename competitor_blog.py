from dotenv import load_dotenv 
from openai import OpenAI  
from database import SessionLocal
from models import Blog , Title          

load_dotenv()   

client = OpenAI()           

def run_blog_pipeline(state):      

    db = SessionLocal()     

    competitor_context = ""

    for article in state["competitor_articles"]:

        competitor_context += f"""

    Source URL:
    {article["url"]}

    Content:

    {article["content"]}

    --------------------------------------------------

    """        
        
    if state.get("use_previous_titles"):

        previous_titles = (
            db.query(Title)
            .filter(
                Title.user_requests_id == state["user_request_id"]
            )
            .order_by(Title.id.desc())
            .first()
        )

        if previous_titles:
            state["titles"] = previous_titles.title
            state["number_of_titles"] = previous_titles.number_of_titles    
        else:
            print("No previous titles found.")
            state["titles"] = []    
     
    titles = state["titles"]

    state["blogs"] = []   

    all_blogs = []                      

    for title in titles: 


        try:          
          

            blog_prompt = f"""You are an expert medical SEO writer.

            Use the competitor research below. The context contains Source URLs for every article. Understand which source supports which information.

            {competitor_context}

            Write a completely original, high-quality blog on:

            Title: {title}

            Requirements:
            - Around 2000 words
            - Markdown format
            - Human readable
            - Don't copy competitors
            - Don't generate Meta Title
            - Don't generate Meta Description
            - Don't generate FAQ

            Return ONLY markdown."""        

            response = client.responses.create(         
            model="gpt-4o",         
            input=blog_prompt           
            )               

            blog = response.output_text  
                

            if not blog.strip():                               
                continue    

            seo_prompt = f"""You are an SEO and AEO expert.         

            Optimize the following blog without changing its meaning.           

            Generate:
            - Meta Title
            - Meta Description
            - URL Slug
            - Focus Keyword
            - Secondary Keywords
            - FAQ
            - FAQ Schema (Schema.org)

            Improve headings and SEO readability.

            Return ONLY markdown.

            Blog:

            {blog}"""           

            response = client.responses.create(
            model="gpt-4o",
            input=seo_prompt
            )

            seo_blog = response.output_text       

            if not seo_blog.strip():                    
                continue            

            citation_prompt = f"""You are an expert editor.         

            Read the blog below.

            Use ONLY the Source URLs from the competitor context whenever possible.
            For unsupported claims, use web search to find authoritative references.
            Do NOT invent URLs.
            Use markdown hyperlinks for every citation.

            Return ONLY markdown.

            Blog:

            {seo_blog}"""               

            response = client.responses.create(

                model="gpt-4o",

                tools=[
                    {"type":"web_search"}
                ],

                input=citation_prompt       

            )

            final_blog = response.output_text   

            blog_data = {
                "title": title,
                "blog": final_blog
            }

            state["blogs"].append(blog_data)
            all_blogs.append(blog_data)                              

        except Exception as e:          
            print("Error while generating blog '%s'.", title)                  
            continue 

    print("\n" + "=" * 60)
    print("              BLOG RESULTS")
    print("=" * 60)
    print(f"Blogs Generated : {len(all_blogs)}")
    print("Status          : Saved successfully")
    print("=" * 60)
                         
    if not all_blogs:
        state["workflow_success"] = False
        state["message"] = "Blog generation failed."
        return state

    row = Blog(
            user_requests_id=state["user_request_id"],
            number_of_titles=state["number_of_titles"],
            blog=all_blogs
        )
    
    db.add(row)
    db.commit()
    db.close() 

    state["blogs"] = all_blogs
    state["workflow_success"] = True
    
    return state  

                      