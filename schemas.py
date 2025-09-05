from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime
from pydantic import Field

# Blog Post Schemas
class TagBase(BaseModel):
    name: str
    slug: str

class TagCreate(TagBase):
    pass

class Tag(TagBase):
    id: int
    
    class Config:
        from_attributes = True

class BlogPostBase(BaseModel):
    title: str
    content: str
    excerpt: Optional[str] = None
    featured_image: Optional[str] = None
    meta_title: Optional[str] = None
    meta_description: Optional[str] = None
    is_published: bool = False
    is_draft: bool = True

class BlogPostCreate(BlogPostBase):
    tags: List[str] = []

class BlogPostUpdate(BlogPostBase):
    tags: List[str] = []

class BlogPost(BlogPostBase):
    id: int
    slug: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    tags: List[Tag] = []
    
    class Config:
        from_attributes = True

# Comment Schemas
class CommentBase(BaseModel):
    author_name: str
    author_email: EmailStr
    content: str

class CommentCreate(CommentBase):
    post_id: int

class Comment(CommentBase):
    id: int
    is_approved: bool
    created_at: datetime
    post_id: int
    
    class Config:
        from_attributes = True

# Project Schemas
class ProjectBase(BaseModel):
    title: str
    description: Optional[str] = None
    content: Optional[str] = None
    image_url: Optional[str] = None
    github_url: Optional[str] = None
    live_url: Optional[str] = None
    is_published: bool = False
    is_draft: bool = False
    is_private: bool = False

class ProjectCreate(ProjectBase):
    pass

class ProjectUpdate(ProjectBase):
    pass

class Project(ProjectBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Experience Schemas
class ExperienceBase(BaseModel):
    title: str
    company: str
    location: Optional[str] = None
    description: Optional[str] = None
    start_date: str
    end_date: Optional[str] = None
    is_current: bool = False

class ExperienceCreate(ExperienceBase):
    pass

class ExperienceUpdate(ExperienceBase):
    pass

class Experience(ExperienceBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Contact Message Schemas
class ContactMessageBase(BaseModel):
    name: str
    email: EmailStr
    subject: Optional[str] = None
    message: str

class ContactMessageCreate(ContactMessageBase):
    pass

class ContactMessage(ContactMessageBase):
    id: int
    is_read: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Authentication Schemas
class AdminUserBase(BaseModel):
    username: str

class AdminUserCreate(AdminUserBase):
    password: str

class AdminUser(AdminUserBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None


# SEO Schemas
class SeoSettingBase(BaseModel):
    site_title: Optional[str] = None
    site_description: Optional[str] = None
    meta_keywords: Optional[str] = None
    canonical_base_url: Optional[str] = None
    og_image_url: Optional[str] = None
    twitter_handle: Optional[str] = None
    robots_txt: Optional[str] = None

class SeoSettingUpdate(SeoSettingBase):
    pass

class SeoSetting(SeoSettingBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    class Config:
        from_attributes = True

class SeoMetaBase(BaseModel):
    meta_title: Optional[str] = None
    meta_description: Optional[str] = None
    meta_keywords: Optional[str] = None
    og_image_url: Optional[str] = None
    canonical_path: Optional[str] = None

class SeoMetaUpsert(SeoMetaBase):
    content_type: str
    content_id: int

class SeoMeta(SeoMetaBase):
    id: int
    content_type: str
    content_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    class Config:
        from_attributes = True




# --- Testimonials ---
class TestimonialBase(BaseModel):
    name: str
    service_type: Optional[str] = None
    rating: int = Field(ge=1, le=5)
    feedback: str
    image_url: Optional[str] = None
    is_published: bool = True

class TestimonialCreate(TestimonialBase):
    pass

class TestimonialUpdate(BaseModel):
    name: Optional[str] = None
    service_type: Optional[str] = None
    rating: Optional[int] = Field(default=None, ge=1, le=5)
    feedback: Optional[str] = None
    image_url: Optional[str] = None
    is_published: Optional[bool] = None

class Testimonial(TestimonialBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True



# --- Skills ---------------------------------------------------------------
class SkillBase(BaseModel):
    name: str
    category: Optional[str] = None
    image_url: Optional[str] = None
    link_url: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = True
    sort_order: Optional[int] = 0

class SkillCreate(SkillBase):
    pass

class SkillUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    image_url: Optional[str] = None
    link_url: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None
    sort_order: Optional[int] = None

class Skill(SkillBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# --- Short Notes Schemas -----------------------------------------------------

class ShortNoteTagBase(BaseModel):
    name: str
    slug: str

class ShortNoteTag(ShortNoteTagBase):
    id: int
    class Config:
        from_attributes = True

class ShortNoteCategoryBase(BaseModel):
    name: str
    slug: str

class ShortNoteCategory(ShortNoteCategoryBase):
    id: int
    class Config:
        from_attributes = True

class ShortNoteBase(BaseModel):
    title: str
    content: str  # markdown
    is_public: bool = False
    # For convenience the client sends "tags" as names, and "category_slug" for selection
    tags: List[str] = []
    category_slug: Optional[str] = None

class ShortNoteCreate(ShortNoteBase):
    pass

class ShortNoteUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    is_public: Optional[bool] = None
    tags: Optional[List[str]] = None
    category_slug: Optional[str] = None

class ShortNoteOut(BaseModel):
    id: int
    slug: str
    title: str
    content: str
    is_public: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    tags: List[ShortNoteTag] = []
    category: Optional[ShortNoteCategory] = None

    class Config:
        from_attributes = True