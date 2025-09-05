from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, Table, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

# Association table for blog post tags  
post_tags = Table(
    'post_tags',
    Base.metadata,
    Column('post_id', Integer, ForeignKey('blog_posts.id')),
    Column('tag_id', Integer, ForeignKey('tags.id'))
)

class BlogPost(Base):
    __tablename__ = "blog_posts"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    slug = Column(String(200), unique=True, index=True)
    content = Column(Text, nullable=False)
    excerpt = Column(Text)
    featured_image = Column(String(200))
    meta_title = Column(String(200))
    meta_description = Column(String(300))
    is_published = Column(Boolean, default=False)
    is_draft = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    tags = relationship("Tag", secondary=post_tags, back_populates="posts")
    comments = relationship("Comment", back_populates="post")

class Tag(Base):
    __tablename__ = "tags"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, index=True)
    slug = Column(String(50), unique=True, index=True)
    
    # Relationships
    posts = relationship("BlogPost", secondary=post_tags, back_populates="tags")

class Comment(Base):
    __tablename__ = "comments"
    
    id = Column(Integer, primary_key=True, index=True)
    author_name = Column(String(100), nullable=False)
    author_email = Column(String(100), nullable=False)
    content = Column(Text, nullable=False)
    is_approved = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    post_id = Column(Integer, ForeignKey("blog_posts.id"))
    
    # Relationships
    post = relationship("BlogPost", back_populates="comments")

class Project(Base):
    __tablename__ = "projects"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    content = Column(Text)
    image_url = Column(String(200))
    github_url = Column(String(200))
    live_url = Column(String(200))
    is_published = Column(Boolean, default=False)
    is_draft = Column(Boolean, default=False)
    is_private = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class Experience(Base):
    __tablename__ = "experiences"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    company = Column(String(200), nullable=False)
    location = Column(String(100))
    description = Column(Text)
    start_date = Column(String(50))
    end_date = Column(String(50))
    is_current = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class ContactMessage(Base):
    __tablename__ = "contact_messages"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), nullable=False)
    subject = Column(String(200))
    message = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class AdminUser(Base):
    __tablename__ = "admin_users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True)
    password_hash = Column(String(100), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class SeoSetting(Base):
    __tablename__ = "seo_settings"

    id = Column(Integer, primary_key=True, index=True)  # keep single row (id=1)
    site_title = Column(String(200))
    site_description = Column(String(300))
    meta_keywords = Column(String(300))
    canonical_base_url = Column(String(200))  # e.g. https://yourdomain.com
    og_image_url = Column(String(200))
    twitter_handle = Column(String(50))       # e.g. @yourhandle
    robots_txt = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class SeoMeta(Base):
    __tablename__ = "seo_meta"

    id = Column(Integer, primary_key=True, index=True)
    content_type = Column(String(50), index=True)  # 'project', 'post', etc.
    content_id = Column(Integer, index=True)
    meta_title = Column(String(200))
    meta_description = Column(String(300))
    meta_keywords = Column(String(300))
    og_image_url = Column(String(200))
    canonical_path = Column(String(200))  # e.g. /projects/my-project
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    __table_args__ = (
        UniqueConstraint('content_type', 'content_id', name='uq_seo_meta_content'),
    )

# --- Testimonials ---
class Testimonial(Base):
    __tablename__ = "testimonials"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)                # person or company
    service_type = Column(String(120), nullable=True)         # e.g. "Pen Test", "Web Dev"
    rating = Column(Integer, nullable=False, default=5)       # 1..5
    feedback = Column(Text, nullable=False)
    image_url = Column(String(255), nullable=True)            # avatar/logo
    is_published = Column(Boolean, nullable=False, default=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())



# --- Skills ---------------------------------------------------------------
class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    # Optional grouping (e.g., "toolbelt", "cyber", "dev", "cloud")
    category = Column(String(50), nullable=True)
    image_url = Column(String(300), nullable=True)     # can be relative (/uploads/...) or absolute
    link_url = Column(String(300), nullable=True)      # optional: link to docs or site
    description = Column(String(300), nullable=True)   # hover/title text
    is_active = Column(Boolean, default=True)
    sort_order = Column(Integer, default=0)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())



# --- Short notes ---------------------------------------------------------------

# --- Short notes ---------------------------------------------------------------

shortnote_tags_assoc = Table(
    "shortnote_tags_assoc",
    Base.metadata,
    Column("shortnote_id", Integer, ForeignKey("short_notes.id")),
    Column("tag_id", Integer, ForeignKey("shortnote_tags.id")),
)

class ShortNoteCategory(Base):
    __tablename__ = "shortnote_categories"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    slug = Column(String(100), unique=True, nullable=False, index=True)

class ShortNoteTag(Base):
    __tablename__ = "shortnote_tags"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    slug = Column(String(100), unique=True, nullable=False, index=True)
    notes = relationship("ShortNote", secondary=shortnote_tags_assoc, back_populates="tags")

class ShortNote(Base):
    __tablename__ = "short_notes"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    slug = Column(String(200), unique=True, index=True)
    content = Column(Text, nullable=False)  # markdown
    is_public = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    category_id = Column(Integer, ForeignKey("shortnote_categories.id"), nullable=True)

    # relationships
    category = relationship("ShortNoteCategory", lazy="joined")
    tags = relationship("ShortNoteTag", secondary=shortnote_tags_assoc, back_populates="notes")