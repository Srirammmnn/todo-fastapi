from fastapi import FastAPI, Depends, HTTPException
from models import Todo
from schemas import TodoCreate, Todo as Todoschema
from database import SessionLocal,Base,engine
from sqlalchemy.orm import Session
Base.metadata.create_all(bind=engine)

app = FastAPI()

def get_db():
    db=SessionLocal()
    try: 
        yield db
    finally:
        db.close()

#post
@app.post("/todos", response_model=Todoschema)
def create(todo: TodoCreate,db: Session = Depends(get_db)):
    db_todo = Todo(**todo.dict())
    db.add(db_todo)
    db.commit()
    db.refresh(db_todo)
    return db_todo

@app.get("/todos",response_model=list[Todoschema])
def read(db: Session = Depends(get_db)):
    return db.query(Todo).all()

@app.get("/todos/{todo_id}",response_model=Todoschema)
def read_one(todo_id:int,db:Session = Depends(get_db)):
    todo=db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todo

@app.put("/todos/{todo_id}",response_model=Todoschema)
def update_todo(todo_id:int, updated:TodoCreate,db:Session=Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404,detail="todo not found")
    for key,value in updated.dict().items():
        setattr(todo,key,value)
    db.commit()
    db.refresh(todo)
    return todo

@app.delete("/todos/(todo_id)")
def delete_todo(todo_id:int, db:Session = Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404,detail="todo not found")
    db.delete(todo)
    db.commit()
    return {"message":"todo deleted successfully"} 