from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from database import get_db
import crud
import schemas

router = APIRouter()

# Blog posts endpoints
@router.get("/posts", response_model=List[schemas.BlogPost])
def read_posts(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    posts = crud.get_blog_posts(db, skip=skip, limit=limit, published_only=True)
    return posts

@router.get("/posts/{slug}", response_model=schemas.BlogPost)
def read_post(slug: str, db: Session = Depends(get_db)):
    db_post = crud.get_blog_post_by_slug(db, slug=slug)
    if db_post is None or not db_post.is_published:
        raise HTTPException(status_code=404, detail="Post not found")
    return db_post

@router.get("/tags", response_model=List[schemas.Tag])
def read_tags(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    tags = crud.get_tags(db, skip=skip, limit=limit)
    return tags

@router.get("/tags/{slug}", response_model=List[schemas.BlogPost])
def read_posts_by_tag(slug: str, skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    tag = crud.get_tag_by_slug(db, slug=slug)
    if tag is None:
        raise HTTPException(status_code=404, detail="Tag not found")
    
    # Get published posts with this tag
    posts = [post for post in tag.posts if post.is_published]
    return posts[skip:skip+limit]

# Projects endpoints
@router.get("/projects", response_model=List[schemas.Project])
def read_projects(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    projects = crud.get_projects(db, skip=skip, limit=limit, published_only=True)
    return projects

@router.get("/projects/{project_id}", response_model=schemas.Project)
def read_project(project_id: int, db: Session = Depends(get_db)):
    db_project = crud.get_project(db, project_id=project_id)
    if db_project is None or not db_project.is_published or db_project.is_private:
        raise HTTPException(status_code=404, detail="Project not found")
    return db_project

# Experience endpoints
@router.get("/experiences", response_model=List[schemas.Experience])
def read_experiences(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    experiences = crud.get_experiences(db, skip=skip, limit=limit)
    return experiences

# Contact form endpoint
@router.post("/contact", response_model=schemas.ContactMessage)
def create_contact_message(message: schemas.ContactMessageCreate, db: Session = Depends(get_db)):
    return crud.create_contact_message(db=db, message=message)

# Comments endpoints
@router.get("/posts/{post_id}/comments", response_model=List[schemas.Comment])
def read_comments(post_id: int, skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    # First check if post exists and is published
    post = crud.get_blog_post(db, post_id=post_id)
    if post is None or not post.is_published:
        raise HTTPException(status_code=404, detail="Post not found")
    
    # Get approved comments for this post
    comments = [comment for comment in post.comments if comment.is_approved]
    return comments[skip:skip+limit]

@router.post("/posts/{post_id}/comments", response_model=schemas.Comment)
def create_comment(post_id: int, comment: schemas.CommentCreate, db: Session = Depends(get_db)):
    # Check if post exists and is published
    post = crud.get_blog_post(db, post_id=post_id)
    if post is None or not post.is_published:
        raise HTTPException(status_code=404, detail="Post not found")
    
    # Create comment
    comment_data = comment.dict()
    comment_data["post_id"] = post_id
    return crud.create_comment(db=db, comment=schemas.CommentCreate(**comment_data))

# --- Public SEO endpoints ---

@router.get("/seo/settings", response_model=schemas.SeoSetting)
def read_seo_settings_public(db: Session = Depends(get_db)):
    return crud.get_or_create_seo_settings(db)

@router.get("/seo/meta/{content_type}/{content_id}", response_model=schemas.SeoMeta)
def read_seo_meta_public(content_type: str, content_id: int, db: Session = Depends(get_db)):
    row = crud.get_seo_meta(db, content_type, content_id)
    if not row:
        raise HTTPException(status_code=404, detail="SEO meta not found")
    return row




# --- Public: Testimonials ---
@router.get("/testimonials", response_model=List[schemas.Testimonial])
def public_list_testimonials(
    limit: int = 6,
    db: Session = Depends(get_db),
):
    # Only published
    return crud.list_testimonials(db, skip=0, limit=limit, published_only=True)

@router.get("/testimonials/{t_id}", response_model=schemas.Testimonial)
def public_get_testimonial(
    t_id: int,
    db: Session = Depends(get_db),
):
    t = crud.get_testimonial(db, t_id)
    if not t or not t.is_published:
        raise HTTPException(status_code=404, detail="Not found")
    return t



# --- Public: Skills -------------------------------------------------------
@router.get("/skills", response_model=List[schemas.Skill])
def read_skills(
    skip: int = 0,
    limit: int = 100,
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    # Only active skills exposed publicly
    return crud.get_skills(db, skip=skip, limit=limit, active_only=True, category=category)





# --- Public: Short Notes -----------------------------------------------------


@router.get("/shortnotes", response_model=List[schemas.ShortNoteOut])
def public_list_shortnotes(
    q: Optional[str] = None,                 # supports comma-separated keywords
    tags: Optional[str] = None,              # comma separated tag names
    category_slug: Optional[str] = None,
    limit: int = 50,
    db: Session = Depends(get_db),
):
    """
    Returns ranked short notes ONLY if a user actually applies a search/filter.
    - If no q/tags/category_slug -> returns [] (empty).
    - 'q' supports comma-separated keywords; order affects weight (1,2,3,...).
    """
    # hard guard: don't return anything unless there's a real query/filter
    if not (q and q.strip()) and not (tags and tags.strip()) and not (category_slug and category_slug.strip()):
        return []

    tag_list = [t.strip() for t in (tags or "").split(",") if t.strip()] or None
    return crud.search_shortnotes(
        db,
        q=q,
        tags=tag_list,
        category_slug=category_slug,
        only_public=True,
        limit=min(max(1, limit), 200),
    )


@router.get("/shortnotes/{slug}", response_model=schemas.ShortNoteOut)
def public_get_shortnote(slug: str, db: Session = Depends(get_db)):
    n = crud.get_shortnote_by_slug(db, slug)
    if not n or not n.is_public:
        raise HTTPException(status_code=404, detail="Not found")
    return n
