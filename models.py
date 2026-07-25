from sqlalchemy import Integer , String , ForeignKey , Column , Text , Boolean   
from database import Base
from sqlalchemy.dialects.postgresql import JSONB       

class User(Base):          
    __tablename__ = "users"     
    id = Column(Integer, primary_key=True)         
    email = Column(String(300), unique=True, nullable=False)
    password = Column(String(100))  
    role = Column(String(300), nullable=False)  
    credit = Column(Integer, default=50)   
    is_active = Column(Boolean, default=True, nullable=False)    

class UserRequest(Base):    
    __tablename__ = "user_requests"     
    id = Column(Integer, primary_key=True)          
    users_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))      
    user_request = Column(String, nullable=False)       
    niche = Column(String(300), nullable=False)     
    brand_name = Column(String(300), nullable=False)
    target_audience = Column(String, nullable=False)    
    brand_voice = Column(String(300))       
    key_topics = Column(String)     
    country_name = Column(String(100))           
    number_of_titles = Column(Integer)      
    
class CompetitorArticle(Base):      
    __tablename__ = "competitor_articles"           
    id = Column(Integer,primary_key=True)       
    user_requests_id = Column(Integer, ForeignKey("user_requests.id", ondelete="CASCADE"))               
    article_content = Column(JSONB,nullable=False)       

class Title(Base):      
    __tablename__ = "titles"    
    id = Column(Integer,primary_key=True)  
    user_requests_id = Column(Integer, ForeignKey("user_requests.id", ondelete="CASCADE"))  
    number_of_titles = Column(Integer)      
    title = Column(JSONB, nullable=False)     

class Blog(Base):       
    __tablename__ = "blogs"     
    id = Column(Integer, primary_key=True)      
    user_requests_id = Column(Integer, ForeignKey("user_requests.id", ondelete="CASCADE")) 
    number_of_titles = Column(Integer)        
    blog = Column(JSONB, nullable=False)    

class Url(Base):        
    __tablename__ = "urls"  
    id = Column(Integer, primary_key=True)
    user_requests_id = Column(Integer, ForeignKey("user_requests.id", ondelete="CASCADE"))
    competitor_urls = Column(String(300), nullable=True)
    blogs_urls = Column(JSONB, nullable=True)          
