from fastapi import APIRouter, Depends, HTTPException, status, Response, Depends
from .. import schemas, database, models, oauth2
from sqlalchemy.orm import Session
from ..database import get_db

router = APIRouter(
    tags=["Votes"],
    prefix="/votes"
)

@router.post("/", status_code=status.HTTP_201_CREATED)
def vote(vote: schemas.Vote, db: Session = Depends(get_db), current_user: int = Depends(oauth2.get_current_user)):
    
    vote_query = post = db.query(models.Post).filter(models.Post.id == vote.post_id, models.Vote.user_id == current_user.id)
    found_vote = vote_query.first()
    
    if(vote.dir == 1):
        if found_vote:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User already voted on this post")
        new_vote = models.Vote(post_id=vote.post_id, user_id=current_user.id)
        db.add(new_vote)
        db.commit()
        return {"message": "Successfully voted on post"}
    else:
        if not found_vote:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Vote does not exist")
        vote_query.delete(synchronize_session=False)
        db.commit()
        return {"message": "Successfully deleted vote"}

        
        
    