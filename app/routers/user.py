from .. import models, schemas, utils
from ..database import get_db
from fastapi import HTTPException, status, Depends, APIRouter
from sqlalchemy.orm import Session

router = APIRouter()

#response_model은 반환값을 정의하는 것, post처럼 모든 정보를 다시 리턴하면 password가 노출된다.
@router.post("/users",status_code=status.HTTP_201_CREATED, response_model=schemas.UserOut)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    
    # hash the password -user.password
    hashed_password = utils.hash(user.password)
    user.password = hashed_password

    new_user = models.User(**user.dict())
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.get('/users/{id}')
def get_user(id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == id).first()

    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"user {id} not found")

    return user