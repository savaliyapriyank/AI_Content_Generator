from fastapi import FastAPI        
from pydantic import BaseModel     
from dotenv import load_dotenv          
from fastapi import BackgroundTasks     
from database import Base , engine , SessionLocal
from models import User, UserRequest  
from orchestrator import workflow, planner_agent , validate_request      

Base.metadata.create_all(bind=engine)           

load_dotenv()                     

app = FastAPI()         

@app.get("/")           
def home():
    return {
        "message": "AI Content Generator API Running"
    }

class ContentRequest(BaseModel):

    user_request: str
    email: str
    password: str
    role: str
    credit: int
    niche: str
    brand_name: str
    target_audience: str
    brand_voice: str
    key_topics: str
    country_name: str     

def run_ai_workflow(state):     

    workflow.invoke(state)     

@app.post("/generate")                    
async def generate(request: ContentRequest, background_tasks: BackgroundTasks):          
    
    state = {

        # User
        "email": request.email,
        "password": request.password,
        "role": request.role,
        "credit": request.credit,

        # User Request
        "user_request": request.user_request,
        "niche": request.niche,
        "brand_name": request.brand_name,
        "target_audience": request.target_audience,
        "brand_voice": request.brand_voice,
        "key_topics": request.key_topics,
        "country_name": request.country_name,

        # Workflow
        "competitor_urls": [],
        "blog_urls": [],
        "competitor_articles": [],
        "titles": [],
        "blogs": [],

        # IDs
        "user_id": 0,
        "user_request_id": 0,
    }

    validation = validate_request(state)            
    if validation["status"] == "invalid":       
        return {
            "success": False,
            "message": validation["message"]        
        }           

    result = planner_agent(state)           

    if result.get("status") == "need_clarification":        

        return {        
            "success": False,    
            "message": result["message"] 
        }     

    db = SessionLocal()   

    try:

        user = db.query(User).filter(  
            User.email == request.email
        ).first()

        if not user:
            user = User(
                email=request.email,
                password=request.password,
                role=request.role,
                credit=request.credit,
            )
            db.add(user)    
            db.commit()     
            db.refresh(user)   

        request_data = UserRequest(                
            users_id=user.id,           
            user_request=request.user_request,       
            niche=request.niche,
            brand_name=request.brand_name,
            target_audience=request.target_audience,
            brand_voice=request.brand_voice,
            key_topics=request.key_topics,
            country_name=request.country_name,
            number_of_titles=result["number_of_titles"]     
        )       

        db.add(request_data)    
        db.commit()     
        db.refresh(request_data)    
            
        result["user_id"] = user.id     
        result["user_request_id"] = request_data.id

        state.update(result)

    finally:
        db.close()

    background_tasks.add_task(run_ai_workflow, state)   

    return {
        "success": True,
        "message": "AI generation started successfully."
    }               