import hashlib, os, secrets
from datetime import datetime, timedelta, timezone
import jwt
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import FileResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.staticfiles import StaticFiles
from sqlmodel import SQLModel, Field, Session, create_engine, select

# new key each restart, so users log in again after a restart
SECRET = secrets.token_hex(32)
engine = create_engine("sqlite:///database.db")

class User(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    username: str = Field(unique=True)
    password: str

class Post(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    content: str
    user_id: int = Field(foreign_key="user.id")

class Account(SQLModel):
    username: str = Field(min_length=3, max_length=20)
    password: str = Field(min_length=6, max_length=100)

class PostText(SQLModel):
    content: str = Field(min_length=1, max_length=280)

SQLModel.metadata.create_all(engine)
app = FastAPI(title="GeneSpace API")
bearer = HTTPBearer()

def hash_password(password, salt=None):
    salt = salt or os.urandom(16).hex()
    h = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100000)
    return salt + "$" + h.hex()

def current_user(cred: HTTPAuthorizationCredentials = Depends(bearer)):
    try:
        data = jwt.decode(cred.credentials, SECRET, algorithms=["HS256"])
    except jwt.PyJWTError:
        raise HTTPException(401, "Please log in again")
    with Session(engine) as s:
        user = s.get(User, int(data["sub"]))
    if not user:
        raise HTTPException(401, "Account not found")
    return user

@app.post("/api/signup", status_code=201)
def signup(data: Account):
    with Session(engine) as s:
        if s.exec(select(User).where(User.username == data.username)).first():
            raise HTTPException(400, "Username already taken")
        s.add(User(username=data.username, password=hash_password(data.password)))
        s.commit()
    return {"message": "Account created"}

@app.post("/api/login")
def login(data: Account):
    with Session(engine) as s:
        user = s.exec(select(User).where(User.username == data.username)).first()
    if not user or not secrets.compare_digest(
            user.password, hash_password(data.password, user.password.split("$")[0])):
        raise HTTPException(401, "Wrong username or password")
    expires = datetime.now(timezone.utc) + timedelta(hours=2)
    return {"token": jwt.encode({"sub": str(user.id), "exp": expires}, SECRET, algorithm="HS256")}

@app.get("/api/me")
def me(user: User = Depends(current_user)):
    return {"id": user.id, "username": user.username}

@app.get("/api/posts")
def get_posts(user: User = Depends(current_user)):
    with Session(engine) as s:
        rows = s.exec(select(Post, User).join(User).order_by(Post.id.desc())).all()
    return [{"id": p.id, "content": p.content, "username": u.username,
             "mine": p.user_id == user.id} for p, u in rows]

@app.post("/api/posts", status_code=201)
def create_post(data: PostText, user: User = Depends(current_user)):
    with Session(engine) as s:
        s.add(Post(content=data.content, user_id=user.id))
        s.commit()
    return {"message": "Posted"}

def own_post(s, post_id, user):
    post = s.get(Post, post_id)
    if not post:
        raise HTTPException(404, "Post not found")
    if post.user_id != user.id:
        raise HTTPException(403, "You can only change your own post")
    return post

@app.put("/api/posts/{post_id}")
def update_post(post_id: int, data: PostText, user: User = Depends(current_user)):
    with Session(engine) as s:
        post = own_post(s, post_id, user)
        post.content = data.content
        s.add(post)
        s.commit()
    return {"message": "Updated"}

@app.delete("/api/posts/{post_id}")
def delete_post(post_id: int, user: User = Depends(current_user)):
    with Session(engine) as s:
        s.delete(own_post(s, post_id, user))
        s.commit()
    return {"message": "Deleted"}

app.mount("/pages", StaticFiles(directory="pages"))
app.mount("/src", StaticFiles(directory="src"))

@app.get("/")
def home():
    return FileResponse("index.html")
