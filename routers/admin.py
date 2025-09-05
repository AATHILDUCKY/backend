from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import List, Optional
import shutil
import os
from datetime import timedelta

from database import get_db
from auth import authenticate_user, create_access_token, get_current_user, get_password_hash, ACCESS_TOKEN_EXPIRE_MINUTES
import crud
import schemas
from models import AdminUser

router = APIRouter()

# Authentication endpoints
@router.post("/login", response_model=schemas.Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/me", response_model=schemas.AdminUser)
async def read_users_me(current_user: AdminUser = Depends(get_current_user)):
    return current_user

# Blog posts admin endpoints
@router.get("/admin/posts", response_model=List[schemas.BlogPost])
def read_posts_admin(
    skip: int = 0, 
    limit: int = 10, 
    published: Optional[bool] = None,
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    # If published filter is specified
    if published is not None:
        posts = db.query(crud.models.BlogPost).filter(
            crud.models.BlogPost.is_published == published
        ).order_by(crud.models.BlogPost.created_at.desc()).offset(skip).limit(limit).all()
    else:
        posts = crud.get_blog_posts(db, skip=skip, limit=limit, published_only=False)
    return posts

@router.post("/admin/posts", response_model=schemas.BlogPost)
def create_post_admin(
    post: schemas.BlogPostCreate, 
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    return crud.create_blog_post(db=db, post=post)

@router.put("/admin/posts/{post_id}", response_model=schemas.BlogPost)
def update_post_admin(
    post_id: int, 
    post: schemas.BlogPostUpdate, 
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    db_post = crud.update_blog_post(db=db, post_id=post_id, post=post)
    if db_post is None:
        raise HTTPException(status_code=404, detail="Post not found")
    return db_post

@router.delete("/admin/posts/{post_id}")
def delete_post_admin(
    post_id: int, 
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    if not crud.delete_blog_post(db=db, post_id=post_id):
        raise HTTPException(status_code=404, detail="Post not found")
    return {"message": "Post deleted successfully"}

# Projects admin endpoints
@router.get("/admin/projects", response_model=List[schemas.Project])
def read_projects_admin(
    skip: int = 0, 
    limit: int = 10, 
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    projects = crud.get_projects(db, skip=skip, limit=limit, published_only=False)
    return projects

@router.post("/admin/projects", response_model=schemas.Project)
def create_project_admin(
    project: schemas.ProjectCreate, 
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    return crud.create_project(db=db, project=project)

@router.put("/admin/projects/{project_id}", response_model=schemas.Project)
def update_project_admin(
    project_id: int, 
    project: schemas.ProjectUpdate, 
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    db_project = crud.update_project(db=db, project_id=project_id, project=project)
    if db_project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return db_project

@router.delete("/admin/projects/{project_id}")
def delete_project_admin(
    project_id: int, 
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    if not crud.delete_project(db=db, project_id=project_id):
        raise HTTPException(status_code=404, detail="Project not found")
    return {"message": "Project deleted successfully"}

# Experience admin endpoints
@router.get("/admin/experiences", response_model=List[schemas.Experience])
def read_experiences_admin(
    skip: int = 0, 
    limit: int = 10, 
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    experiences = crud.get_experiences(db, skip=skip, limit=limit)
    return experiences

@router.post("/admin/experiences", response_model=schemas.Experience)
def create_experience_admin(
    experience: schemas.ExperienceCreate, 
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    return crud.create_experience(db=db, experience=experience)

@router.put("/admin/experiences/{experience_id}", response_model=schemas.Experience)
def update_experience_admin(
    experience_id: int, 
    experience: schemas.ExperienceUpdate, 
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    db_experience = crud.update_experience(db=db, experience_id=experience_id, experience=experience)
    if db_experience is None:
        raise HTTPException(status_code=404, detail="Experience not found")
    return db_experience

@router.delete("/admin/experiences/{experience_id}")
def delete_experience_admin(
    experience_id: int, 
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    if not crud.delete_experience(db=db, experience_id=experience_id):
        raise HTTPException(status_code=404, detail="Experience not found")
    return {"message": "Experience deleted successfully"}

# Contact messages admin endpoints
@router.get("/admin/contact-messages", response_model=List[schemas.ContactMessage])
def read_contact_messages_admin(
    skip: int = 0, 
    limit: int = 10, 
    unread_only: bool = False,
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    messages = crud.get_contact_messages(db, skip=skip, limit=limit, unread_only=unread_only)
    return messages

@router.get("/admin/contact-messages/{message_id}", response_model=schemas.ContactMessage)
def read_contact_message_admin(
    message_id: int, 
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    message = crud.get_contact_message(db, message_id=message_id)
    if message is None:
        raise HTTPException(status_code=404, detail="Message not found")
    return message

@router.put("/admin/contact-messages/{message_id}/read")
def mark_message_as_read_admin(
    message_id: int, 
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    message = crud.mark_message_as_read(db, message_id=message_id)
    if message is None:
        raise HTTPException(status_code=404, detail="Message not found")
    return {"message": "Message marked as read"}

@router.delete("/admin/contact-messages/{message_id}")
def delete_contact_message_admin(
    message_id: int, 
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    if not crud.delete_contact_message(db, message_id=message_id):
        raise HTTPException(status_code=404, detail="Message not found")
    return {"message": "Message deleted successfully"}

# Comments admin endpoints
@router.get("/admin/comments", response_model=List[schemas.Comment])
def read_comments_admin(
    skip: int = 0, 
    limit: int = 10, 
    approved_only: bool = False,
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    comments = crud.get_comments(db, skip=skip, limit=limit, approved_only=approved_only)
    return comments

@router.put("/admin/comments/{comment_id}/approve")
def approve_comment_admin(
    comment_id: int, 
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    comment = crud.approve_comment(db, comment_id=comment_id)
    if comment is None:
        raise HTTPException(status_code=404, detail="Comment not found")
    return {"message": "Comment approved"}

@router.delete("/admin/comments/{comment_id}")
def delete_comment_admin(
    comment_id: int, 
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    if not crud.delete_comment(db, comment_id=comment_id):
        raise HTTPException(status_code=404, detail="Comment not found")
    return {"message": "Comment deleted successfully"}

# File upload endpoint
@router.post("/admin/upload")
async def upload_file(
    file: UploadFile = File(...),
    current_user: AdminUser = Depends(get_current_user)
):
    # Create uploads directory if it doesn't exist
    os.makedirs("uploads/images", exist_ok=True)
    
    # Generate a unique filename
    file_ext = file.filename.split(".")[-1]
    filename = f"{os.urandom(8).hex()}.{file_ext}"
    file_path = f"uploads/images/{filename}"
    
    # Save the file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    return {"filename": filename, "url": f"/uploads/images/{filename}"}


# --- SEO Admin endpoints ---

@router.get("/admin/seo/settings", response_model=schemas.SeoSetting)
def read_seo_settings_admin(
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    return crud.get_or_create_seo_settings(db)

@router.put("/admin/seo/settings", response_model=schemas.SeoSetting)
def update_seo_settings_admin(
    payload: schemas.SeoSettingUpdate,
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    return crud.update_seo_settings(db, payload)

@router.get("/admin/seo/metas", response_model=List[schemas.SeoMeta])
def list_seo_metas_admin(
    content_type: str,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    return crud.list_seo_meta_by_type(db, content_type, skip, limit)

@router.get("/admin/seo/metas/{content_type}/{content_id}", response_model=schemas.SeoMeta)
def read_seo_meta_admin(
    content_type: str,
    content_id: int,
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    row = crud.get_seo_meta(db, content_type, content_id)
    if not row:
        raise HTTPException(status_code=404, detail="SEO meta not found")
    return row

@router.put("/admin/seo/metas/{content_type}/{content_id}", response_model=schemas.SeoMeta)
def upsert_seo_meta_admin(
    content_type: str,
    content_id: int,
    payload: schemas.SeoMetaBase,
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    upsert = schemas.SeoMetaUpsert(content_type=content_type, content_id=content_id, **payload.dict(exclude_unset=True))
    return crud.upsert_seo_meta(db, upsert)





# --- Admin: Testimonials ---
@router.get("/admin/testimonials", response_model=List[schemas.Testimonial])
def admin_list_testimonials(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user),
):
    return crud.list_testimonials(db, skip=skip, limit=limit, published_only=False)

@router.post("/admin/testimonials", response_model=schemas.Testimonial)
def admin_create_testimonial(
    payload: schemas.TestimonialCreate,
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user),
):
    return crud.create_testimonial(db, payload)

@router.put("/admin/testimonials/{t_id}", response_model=schemas.Testimonial)
def admin_update_testimonial(
    t_id: int,
    payload: schemas.TestimonialUpdate,
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user),
):
    return crud.update_testimonial(db, t_id, payload)

@router.delete("/admin/testimonials/{t_id}")
def admin_delete_testimonial(
    t_id: int,
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user),
):
    return crud.delete_testimonial(db, t_id)


# --- Admin: Skills --------------------------------------------------------
@router.get("/admin/skills", response_model=List[schemas.Skill])
def list_skills_admin(
    skip: int = 0,
    limit: int = 100,
    category: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    return crud.get_skills(db, skip=skip, limit=limit, active_only=False, category=category)

@router.post("/admin/skills", response_model=schemas.Skill)
def create_skill_admin(
    payload: schemas.SkillCreate,
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    return crud.create_skill(db, payload)

@router.put("/admin/skills/{skill_id}", response_model=schemas.Skill)
def update_skill_admin(
    skill_id: int,
    payload: schemas.SkillUpdate,
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    row = crud.update_skill(db, skill_id, payload)
    if not row:
        raise HTTPException(status_code=404, detail="Skill not found")
    return row

@router.delete("/admin/skills/{skill_id}")
def delete_skill_admin(
    skill_id: int,
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    ok = crud.delete_skill(db, skill_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Skill not found")
    return {"ok": True}



# --- Admin: Short Notes ------------------------------------------------------

@router.get("/admin/shortnotes", response_model=List[schemas.ShortNoteOut])
def admin_list_shortnotes(
    skip: int = 0,
    limit: int = 50,
    q: Optional[str] = None,                 # supports comma-separated keywords
    tags: Optional[str] = None,              # comma separated names
    category_slug: Optional[str] = None,
    only_public: Optional[bool] = None,      # true/false or omit
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user),
):
    tag_list = [t.strip() for t in (tags or "").split(",") if t.strip()] or None
    rows = crud.search_shortnotes(
        db,
        q=q,
        tags=tag_list,
        category_slug=category_slug,
        only_public=(only_public is True),
        limit=min(max(1, limit + skip), 500),
    )
    return rows[skip:skip + limit]

@router.post("/admin/shortnotes", response_model=schemas.ShortNoteOut)
def admin_create_shortnote(
    payload: schemas.ShortNoteCreate,
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    return crud.create_shortnote(db, payload)

@router.put("/admin/shortnotes/{sn_id}", response_model=schemas.ShortNoteOut)
def admin_update_shortnote(
    sn_id: int,
    payload: schemas.ShortNoteUpdate,
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    row = crud.update_shortnote(db, sn_id, payload)
    if not row:
        raise HTTPException(status_code=404, detail="Short note not found")
    return row

@router.delete("/admin/shortnotes/{sn_id}")
def admin_delete_shortnote(
    sn_id: int,
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    ok = crud.delete_shortnote(db, sn_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Short note not found")
    return {"ok": True}

@router.get("/admin/shortnote-tags", response_model=List[schemas.ShortNoteTag])
def admin_list_shortnote_tags(
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    return crud.list_shortnote_tags(db)

@router.get("/admin/shortnote-categories", response_model=List[schemas.ShortNoteCategory])
def admin_list_shortnote_categories(
    db: Session = Depends(get_db),
    current_user: AdminUser = Depends(get_current_user)
):
    return crud.list_shortnote_categories(db)