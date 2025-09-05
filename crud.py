from sqlalchemy.orm import Session
from sqlalchemy import or_
import models
import schemas
from auth import get_password_hash
from typing import List, Optional, Tuple
import re
from unidecode import unidecode
from datetime import datetime
from fastapi import HTTPException


# Helper function to create slug
def create_slug(text: str) -> str:
    text = unidecode(text)  # Convert non-ASCII characters to ASCII
    text = re.sub(r'[^\w\s-]', '', text.lower())  # Remove special characters
    return re.sub(r'[-\s]+', '-', text).strip('-_')

# Blog Post CRUD operations
def get_blog_post(db: Session, post_id: int):
    return db.query(models.BlogPost).filter(models.BlogPost.id == post_id).first()

def get_blog_post_by_slug(db: Session, slug: str):
    return db.query(models.BlogPost).filter(models.BlogPost.slug == slug).first()

def get_blog_posts(db: Session, skip: int = 0, limit: int = 10, published_only: bool = True):
    query = db.query(models.BlogPost)
    if published_only:
        query = query.filter(models.BlogPost.is_published == True)
    return query.order_by(models.BlogPost.created_at.desc()).offset(skip).limit(limit).all()

def create_blog_post(db: Session, post: schemas.BlogPostCreate):
    slug = create_slug(post.title)
    # Ensure slug is unique
    counter = 1
    original_slug = slug
    while db.query(models.BlogPost).filter(models.BlogPost.slug == slug).first():
        slug = f"{original_slug}-{counter}"
        counter += 1
    
    db_post = models.BlogPost(
        title=post.title,
        slug=slug,
        content=post.content,
        excerpt=post.excerpt,
        featured_image=post.featured_image,
        meta_title=post.meta_title,
        meta_description=post.meta_description,
        is_published=post.is_published,
        is_draft=post.is_draft
    )
    
    # Process tags
    for tag_name in post.tags:
        tag_slug = create_slug(tag_name)
        tag = db.query(models.Tag).filter(models.Tag.slug == tag_slug).first()
        if not tag:
            tag = models.Tag(name=tag_name, slug=tag_slug)
            db.add(tag)
        db_post.tags.append(tag)
    
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    return db_post

def update_blog_post(db: Session, post_id: int, post: schemas.BlogPostUpdate):
    db_post = get_blog_post(db, post_id)
    if not db_post:
        return None
    
    # Update fields
    for key, value in post.dict(exclude_unset=True, exclude={"tags"}).items():
        setattr(db_post, key, value)
    
    # Update tags if provided
    if hasattr(post, 'tags'):
        db_post.tags.clear()
        for tag_name in post.tags:
            tag_slug = create_slug(tag_name)
            tag = db.query(models.Tag).filter(models.Tag.slug == tag_slug).first()
            if not tag:
                tag = models.Tag(name=tag_name, slug=tag_slug)
                db.add(tag)
            db_post.tags.append(tag)
    
    db.commit()
    db.refresh(db_post)
    return db_post

def delete_blog_post(db: Session, post_id: int):
    db_post = get_blog_post(db, post_id)
    if db_post:
        db.delete(db_post)
        db.commit()
        return True
    return False

# Tag CRUD operations
def get_tags(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Tag).offset(skip).limit(limit).all()

def get_tag(db: Session, tag_id: int):
    return db.query(models.Tag).filter(models.Tag.id == tag_id).first()

def get_tag_by_slug(db: Session, slug: str):
    return db.query(models.Tag).filter(models.Tag.slug == slug).first()

# Project CRUD operations
def get_projects(db: Session, skip: int = 0, limit: int = 10, published_only: bool = True):
    query = db.query(models.Project)
    if published_only:
        query = query.filter(models.Project.is_published == True, models.Project.is_private == False)
    return query.order_by(models.Project.created_at.desc()).offset(skip).limit(limit).all()

def get_project(db: Session, project_id: int):
    return db.query(models.Project).filter(models.Project.id == project_id).first()

def create_project(db: Session, project: schemas.ProjectCreate):
    db_project = models.Project(**project.dict())
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project

def update_project(db: Session, project_id: int, project: schemas.ProjectUpdate):
    db_project = get_project(db, project_id)
    if not db_project:
        return None
    
    for key, value in project.dict(exclude_unset=True).items():
        setattr(db_project, key, value)
    
    db.commit()
    db.refresh(db_project)
    return db_project

def delete_project(db: Session, project_id: int):
    db_project = get_project(db, project_id)
    if db_project:
        db.delete(db_project)
        db.commit()
        return True
    return False

# Experience CRUD operations
def get_experiences(db: Session, skip: int = 0, limit: int = 10):
    return db.query(models.Experience).order_by(
        models.Experience.is_current.desc(),
        models.Experience.end_date.desc()
    ).offset(skip).limit(limit).all()

def get_experience(db: Session, experience_id: int):
    return db.query(models.Experience).filter(models.Experience.id == experience_id).first()

def create_experience(db: Session, experience: schemas.ExperienceCreate):
    db_experience = models.Experience(**experience.dict())
    db.add(db_experience)
    db.commit()
    db.refresh(db_experience)
    return db_experience

def update_experience(db: Session, experience_id: int, experience: schemas.ExperienceUpdate):
    db_experience = get_experience(db, experience_id)
    if not db_experience:
        return None
    
    for key, value in experience.dict(exclude_unset=True).items():
        setattr(db_experience, key, value)
    
    db.commit()
    db.refresh(db_experience)
    return db_experience

def delete_experience(db: Session, experience_id: int):
    db_experience = get_experience(db, experience_id)
    if db_experience:
        db.delete(db_experience)
        db.commit()
        return True
    return False

# Contact Message CRUD operations
def get_contact_messages(db: Session, skip: int = 0, limit: int = 10, unread_only: bool = False):
    query = db.query(models.ContactMessage)
    if unread_only:
        query = query.filter(models.ContactMessage.is_read == False)
    return query.order_by(models.ContactMessage.created_at.desc()).offset(skip).limit(limit).all()

def get_contact_message(db: Session, message_id: int):
    return db.query(models.ContactMessage).filter(models.ContactMessage.id == message_id).first()

def create_contact_message(db: Session, message: schemas.ContactMessageCreate):
    db_message = models.ContactMessage(**message.dict())
    db.add(db_message)
    db.commit()
    db.refresh(db_message)
    return db_message

def mark_message_as_read(db: Session, message_id: int):
    db_message = get_contact_message(db, message_id)
    if db_message:
        db_message.is_read = True
        db.commit()
        db.refresh(db_message)
        return db_message
    return None

def delete_contact_message(db: Session, message_id: int):
    db_message = get_contact_message(db, message_id)
    if db_message:
        db.delete(db_message)
        db.commit()
        return True
    return False

# Comment CRUD operations
def get_comments(db: Session, skip: int = 0, limit: int = 10, approved_only: bool = True):
    query = db.query(models.Comment)
    if approved_only:
        query = query.filter(models.Comment.is_approved == True)
    return query.order_by(models.Comment.created_at.desc()).offset(skip).limit(limit).all()

def get_comment(db: Session, comment_id: int):
    return db.query(models.Comment).filter(models.Comment.id == comment_id).first()

def create_comment(db: Session, comment: schemas.CommentCreate):
    db_comment = models.Comment(**comment.dict())
    db.add(db_comment)
    db.commit()
    db.refresh(db_comment)
    return db_comment

def approve_comment(db: Session, comment_id: int):
    db_comment = get_comment(db, comment_id)
    if db_comment:
        db_comment.is_approved = True
        db.commit()
        db.refresh(db_comment)
        return db_comment
    return None

def delete_comment(db: Session, comment_id: int):
    db_comment = get_comment(db, comment_id)
    if db_comment:
        db.delete(db_comment)
        db.commit()
        return True
    return False

# Admin user operations
def create_admin_user(db: Session, username: str, password: str):
    hashed_password = get_password_hash(password)
    db_user = models.AdminUser(username=username, password_hash=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_admin_user(db: Session, username: str):
    return db.query(models.AdminUser).filter(models.AdminUser.username == username).first()


# --- SEO CRUD ---

def get_or_create_seo_settings(db: Session):
    settings = db.query(models.SeoSetting).first()
    if not settings:
        settings = models.SeoSetting(
            site_title="My Portfolio",
            site_description="Personal portfolio",
            canonical_base_url="http://localhost:3000",
            robots_txt="User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml".format(base="http://localhost:3000"),
        )
        db.add(settings)
        db.commit()
        db.refresh(settings)
    return settings

def update_seo_settings(db: Session, data: schemas.SeoSettingUpdate):
    settings = get_or_create_seo_settings(db)
    for k, v in data.dict(exclude_unset=True).items():
        setattr(settings, k, v)
    db.commit()
    db.refresh(settings)
    return settings

def get_seo_meta(db: Session, content_type: str, content_id: int):
    return db.query(models.SeoMeta).filter(
        models.SeoMeta.content_type == content_type,
        models.SeoMeta.content_id == content_id
    ).first()

def upsert_seo_meta(db: Session, upsert: schemas.SeoMetaUpsert):
    row = get_seo_meta(db, upsert.content_type, upsert.content_id)
    if not row:
        row = models.SeoMeta(
            content_type=upsert.content_type,
            content_id=upsert.content_id,
        )
        db.add(row)

    for k, v in upsert.dict(exclude_unset=True, exclude={"content_type","content_id"}).items():
        setattr(row, k, v)

    db.commit()
    db.refresh(row)
    return row

def list_seo_meta_by_type(db: Session, content_type: str, skip: int = 0, limit: int = 50):
    return db.query(models.SeoMeta).filter(
        models.SeoMeta.content_type == content_type
    ).order_by(models.SeoMeta.updated_at.desc().nullslast()).offset(skip).limit(limit).all()



# --- Testimonials CRUD ---
def create_testimonial(db: Session, payload: schemas.TestimonialCreate):
    t = models.Testimonial(**payload.dict())
    db.add(t)
    db.commit()
    db.refresh(t)
    return t

def update_testimonial(db: Session, t_id: int, payload: schemas.TestimonialUpdate):
    t = db.query(models.Testimonial).filter(models.Testimonial.id == t_id).first()
    if not t:
        raise HTTPException(status_code=404, detail="Testimonial not found")
    for k, v in payload.dict(exclude_unset=True).items():
        setattr(t, k, v)
    db.commit()
    db.refresh(t)
    return t

def delete_testimonial(db: Session, t_id: int):
    t = db.query(models.Testimonial).filter(models.Testimonial.id == t_id).first()
    if not t:
        raise HTTPException(status_code=404, detail="Testimonial not found")
    db.delete(t)
    db.commit()
    return {"ok": True}

def get_testimonial(db: Session, t_id: int):
    return db.query(models.Testimonial).filter(models.Testimonial.id == t_id).first()

def list_testimonials(db: Session, skip: int = 0, limit: int = 50, published_only: bool = False):
    q = db.query(models.Testimonial).order_by(models.Testimonial.created_at.desc())
    if published_only:
        q = q.filter(models.Testimonial.is_published == True)
    return q.offset(skip).limit(limit).all()


# --- Skills ---------------------------------------------------------------
def get_skills(db: Session, skip: int = 0, limit: int = 100, active_only: bool = True, category: Optional[str] = None):
    q = db.query(models.Skill)
    if active_only:
        q = q.filter(models.Skill.is_active == True)
    if category:
        q = q.filter(models.Skill.category == category)
    # Order: first by sort_order ASC, then newest first
    return q.order_by(models.Skill.sort_order.asc(), models.Skill.created_at.desc()).offset(skip).limit(limit).all()

def get_skill(db: Session, skill_id: int):
    return db.query(models.Skill).filter(models.Skill.id == skill_id).first()

def create_skill(db: Session, skill: schemas.SkillCreate):
    row = models.Skill(**skill.dict())
    db.add(row)
    db.commit()
    db.refresh(row)
    return row

def update_skill(db: Session, skill_id: int, payload: schemas.SkillUpdate):
    row = get_skill(db, skill_id)
    if not row:
        return None
    for k, v in payload.dict(exclude_unset=True).items():
        setattr(row, k, v)
    db.commit()
    db.refresh(row)
    return row

def delete_skill(db: Session, skill_id: int) -> bool:
    row = get_skill(db, skill_id)
    if not row:
        return False
    db.delete(row)
    db.commit()
    return True

# --- Short Notes ----------------------------------------------------------

# -- Helpers for category/tag creation/lookup
def _get_or_create_sn_category(db: Session, slug: Optional[str]):
    if not slug:
        return None
    return db.query(models.ShortNoteCategory).filter(models.ShortNoteCategory.slug == slug).first()

def _get_or_create_sn_tag(db: Session, name: str):
    tag_slug = create_slug(name)
    tag = db.query(models.ShortNoteTag).filter(models.ShortNoteTag.slug == tag_slug).first()
    if not tag:
        tag = models.ShortNoteTag(name=name, slug=tag_slug)
        db.add(tag)
    return tag

# -- Create
def create_shortnote(db: Session, payload: schemas.ShortNoteCreate):
    slug = create_slug(payload.title)
    original = slug
    i = 1
    while db.query(models.ShortNote).filter(models.ShortNote.slug == slug).first():
        slug = f"{original}-{i}"
        i += 1

    row = models.ShortNote(
        title=payload.title,
        slug=slug,
        content=payload.content,
        is_public=payload.is_public,
    )

    # category (optional)
    if payload.category_slug:
        cat = _get_or_create_sn_category(db, payload.category_slug)
        if cat:
            row.category = cat

    # tags
    for name in payload.tags or []:
        row.tags.append(_get_or_create_sn_tag(db, name))

    db.add(row)
    db.commit()
    db.refresh(row)
    return row

# -- Update
def update_shortnote(db: Session, sn_id: int, payload: schemas.ShortNoteUpdate):
    row = db.query(models.ShortNote).filter(models.ShortNote.id == sn_id).first()
    if not row:
        return None

    for k, v in payload.model_dump(exclude_unset=True, exclude={"tags", "category_slug"}).items():
        setattr(row, k, v)

    if payload.category_slug is not None:
        cat = _get_or_create_sn_category(db, payload.category_slug)
        row.category = cat

    if payload.tags is not None:
        row.tags.clear()
        for name in payload.tags:
            row.tags.append(_get_or_create_sn_tag(db, name))

    db.commit()
    db.refresh(row)
    return row

def delete_shortnote(db: Session, sn_id: int) -> bool:
    row = db.query(models.ShortNote).filter(models.ShortNote.id == sn_id).first()
    if not row:
        return False
    db.delete(row)
    db.commit()
    return True

def get_shortnote_by_slug(db: Session, slug: str):
    return db.query(models.ShortNote).filter(models.ShortNote.slug == slug).first()

def list_shortnote_tags(db: Session, limit: int = 200):
    return db.query(models.ShortNoteTag).order_by(models.ShortNoteTag.name.asc()).limit(limit).all()

def list_shortnote_categories(db: Session, limit: int = 200):
    return db.query(models.ShortNoteCategory).order_by(models.ShortNoteCategory.name.asc()).limit(limit).all()

# -------------------- Advanced ranked search --------------------

def _parse_query_terms(q: Optional[str]) -> List[str]:
    """
    Split 'q' into ordered keywords.
    - If commas exist, split by comma.
    - Else, split by whitespace.
    - Trim, dedupe while preserving order.
    """
    if not q:
        return []
    raw = q.strip()
    parts = [p.strip() for p in (raw.split(",") if "," in raw else raw.split())]
    parts = [p for p in parts if p]
    # de-duplicate preserving order
    seen, ordered = set(), []
    for p in parts:
        pl = p.lower()
        if pl not in seen:
            seen.add(pl)
            ordered.append(p)
    return ordered

def _count_occurrences(haystack: str, needle: str) -> int:
    if not haystack or not needle:
        return 0
    return haystack.lower().count(needle.lower())

def search_shortnotes(
    db: Session,
    q: Optional[str] = None,
    tags: Optional[List[str]] = None,
    category_slug: Optional[str] = None,
    only_public: bool = False,
    limit: int = 50,
):
    """
    Ranked search with positional keyword weighting and sensible prefiltering.

    Keyword scoring:
      - Let terms = ordered keywords from 'q' (comma-separated preferred).
      - i-th term has positional weight (i+1).
      - Score components per term:
          title matches:   4 * (i+1) * occurrences
          tag name match:  3 * (i+1) * [1 if tag contains term else 0]
          content matches: 1 * (i+1) * occurrences
      - Final tie-breaker: newer updated/created first (tiny recency boost).

    Tag filter ('tags' param): note must have ALL the provided tag names.
    Category filter: by category_slug.
    only_public: restricts to public notes only.
    """
    limit = min(max(1, limit), 200)

    # Build base query
    base = db.query(models.ShortNote)

    if only_public:
        base = base.filter(models.ShortNote.is_public == True)  # noqa: E712

    if category_slug:
        base = base.join(models.ShortNoteCategory, isouter=True).filter(
            models.ShortNoteCategory.slug == category_slug
        )

    # Require ALL provided tag names (via their slugs)
    if tags:
        tag_slugs = [create_slug(t) for t in tags]
        for ts in tag_slugs:
            # join per required tag; distinct later
            base = base.join(models.ShortNote.tags).filter(models.ShortNoteTag.slug == ts)

    # Pre-filter using q terms to avoid scanning everything
    terms = _parse_query_terms(q)
    if terms:
        # ensure we can look into tag names during prefilter
        base = base.join(models.ShortNote.tags, isouter=True)
        ilike_clauses = []
        for t in terms:
            like = f"%{t}%"
            ilike_clauses.extend([
                models.ShortNote.title.ilike(like),
                models.ShortNote.content.ilike(like),
                models.ShortNoteTag.name.ilike(like),
            ])
        base = base.filter(or_(*ilike_clauses))

    # Pull a manageable superset; score in Python for flexible ranking
    # If no terms/tags/category were given, *caller* should have blocked it (public route),
    # but admin route may still call this with no q; keep that working:
    prefetch_cap = limit * 20 if terms else limit * 5
    candidates = base.distinct().limit(prefetch_cap).all()

    # If nothing to rank by (no q), keep admin behavior: recency sort
    if not terms and not tags:
        return sorted(
            candidates,
            key=lambda n: (n.updated_at or n.created_at),
            reverse=True
        )[:limit]

    # Rank
    scored: List[Tuple[float, models.ShortNote]] = []
    for n in candidates:
        title = n.title or ""
        content = n.content or ""
        note_tag_names = [t.name or "" for t in (n.tags or [])]

        total = 0.0
        for idx, term in enumerate(terms):
            pos_w = float(idx + 1)  # 1,2,3,...
            # title occurrences (heavier)
            total += 4.0 * pos_w * _count_occurrences(title, term)
            # content occurrences
            total += 1.0 * pos_w * _count_occurrences(content, term)
            # tag contains term (substring, case-insensitive)
            tag_hit = any(term.lower() in (tn or "").lower() for tn in note_tag_names)
            if tag_hit:
                total += 3.0 * pos_w

        # small additive for explicit 'tags' filter overlap (bonus if q terms match tag names too)
        if tags:
            # encourage items that also mention provided filter tags in title/content
            for tg in tags:
                tg_l = tg.lower()
                if tg_l in title.lower():
                    total += 1.0
                if tg_l in content.lower():
                    total += 0.25

        # tiny recency tiebreaker
        when = (n.updated_at or n.created_at) or datetime(1970, 1, 1)
        recency_boost = when.timestamp() / 1e13  # tiny, keeps order stable across ties
        scored.append((total + recency_boost, n))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [n for _, n in scored[:limit]]