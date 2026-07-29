from fastapi import FastAPI , BackgroundTasks     
from pydantic import BaseModel , EmailStr , field_validator  
from dotenv import load_dotenv              
from database import Base , engine , SessionLocal
from models import User, UserRequest , Title
from orchestrator import workflow, planner_agent   
from security import hash_password, verify_password  
from admin_api import router 

DEFAULT_CREDIT = 50

CREDIT_PER_REQUEST = 10

Base.metadata.create_all(bind=engine)           

load_dotenv()                     

app = FastAPI()      
app.include_router(router)   

@app.get("/")           
def home():
    return {
        "message": "AI Content Generator API Running"
    }

class ContentRequest(BaseModel):

    user_request: str
    email: EmailStr
    password: str       
    niche: str
    brand_name: str
    target_audience: str
    brand_voice: str
    key_topics: str
    country_name: str     

    @field_validator("password")
    @classmethod
    def validate_password(cls, value):
        if len(value) < 8:
            raise ValueError("Password must be at least 8 characters.")
        return value

def run_ai_workflow(state):

    db = SessionLocal()

    try:

        result = workflow.invoke(state)

        if not result:
            db.rollback()
            return

        if not result.get("workflow_success"):
            db.rollback()
            return

        user = (
            db.query(User)
            .filter(User.id == result["user_id"])
            .first()
        )

        if not user:
            db.rollback()
            return

        if user.credit < CREDIT_PER_REQUEST:
            db.rollback()
            return

        user.credit -= CREDIT_PER_REQUEST

        db.commit()
        db.refresh(user)

    except Exception:

        db.rollback()
        raise

    finally:
        db.close()

@app.post("/generate")                    
async def generate(request: ContentRequest, background_tasks: BackgroundTasks):          
    
    state = {

        # User
        "email": request.email,
        "password": request.password,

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

    result = planner_agent(state)           

    if result.get("status") == "need_clarification":
        return {        
            "success": False,    
            "message": result["message"] 
        }     

    db = SessionLocal()   

    try:

        latest_request = None

        user = db.query(User).filter(  
            User.email == request.email
        ).first()

        if user:
            if not verify_password(request.password, user.password):
                return {
                    "success": False,
                    "message": "Invalid email or password."
                }

            if user.credit < CREDIT_PER_REQUEST:
                return {
                    "success": False,
                    "message": "Insufficient credits."
                }

            if not user.is_active:
                return {
                    "success": False,
                    "message": "Your account has been blocked. Please contact the administrator."
                }

        if result["use_previous_titles"] and not user:
            return {
                "success": False,
                "message": "No previous titles were found for this email. Please generate SEO titles first."
            }

        if user and result["use_previous_titles"]:

            latest_request = (
                db.query(UserRequest)
                .filter(UserRequest.users_id == user.id)
                .order_by(UserRequest.id.desc())
                .first()
            )

            if not latest_request:
                return {
                    "success": False,
                    "message": "No previous titles were found for this account. Please generate SEO titles first."
                }
            
            previous_titles = (
                db.query(Title)
                .filter(Title.user_requests_id == latest_request.id)
                .order_by(Title.id.desc())
                .first()
            )

            if not previous_titles or not previous_titles.title:
                return {
                    "success": False,
                    "message": "No previously generated SEO titles were found. Please generate SEO titles first."
                }


        if latest_request and previous_titles and previous_titles.title:    

            state["user_request_id"] = latest_request.id
            state["user_id"] = user.id
            state["number_of_titles"] = latest_request.number_of_titles 

            state["generate_titles"] = False
            state["generate_blog"] = True
            state["use_previous_titles"] = True     

            background_tasks.add_task(run_ai_workflow, state)

            return {
                "success": True,
                "message": "Generating blogs using previous titles."
            }

        if not user:
            user = User(
                email=request.email,
                password=hash_password(request.password),
                role="user",
                credit=DEFAULT_CREDIT,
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
        db.refresh(user) 
            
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