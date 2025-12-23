from fastapi import FastAPI, Response, status, HTTPException, Depends
from fastapi.params import Body
from pydantic import BaseModel
from typing import Optional, List
from random import randrange 
import psycopg2
from psycopg2.extras import RealDictCursor
import time
from sqlalchemy.orm import Session
from .database import engine, SessionLocal, get_db
from . import models, schemas, utils
from .routers import post, user, auth
from fastapi.middleware.cors import CORSMiddleware
from pydantic_settings import BaseSettings


models.Base.metadata.create_all(bind=engine)

app = FastAPI()

origins = [
    "*"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# payload: Body와 같은 방식은 어떤 데이터가 넘어올 지 알 수 없다.
# 클래스를 만들어서 클래스 형식에 맞은 데이터를 받을 수 있도록하는 게 효율적
# class Post(BaseModel):
#     title: str
#     content: str
#     published: bool = True

@app.on_event("startup")
async def startup():
    global conn, cursor
    try:
        conn = psycopg2.connect(
            database="fastapi",
            user="chiyomomo",
            password="chiyomomo",
            host="db",
            port="5432",
            cursor_factory=RealDictCursor
        )
        cursor = conn.cursor()
        print("Database connection successful")
    except Exception as e:
        print("Error connecting to the database:", e)

my_posts=[{"title":"title of post 1", "content":"content of post 1", "id":1}, {"title":"title of post 2", "content":"content of post 2", "id":2}]

app.include_router(post.router)
app.include_router(user.router)
app.include_router(auth.router)

@app.get("/")
def read_root():
    return {"message": "Hello World"}



#response_model은 반환값을 정의하는 것, post처럼 모든 정보를 다시 리턴하면 password가 노출된다.
@app.post("/users",status_code=status.HTTP_201_CREATED, response_model=schemas.UserOut)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    
    # hash the password -user.password
    hashed_password = utils.hash(user.password)
    user.password = hashed_password

    new_user = models.User(**user.dict())
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@app.get('/users/{id}')
def get_user(id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == id).first()

    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    return user
