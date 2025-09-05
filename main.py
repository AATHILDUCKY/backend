from fastapi import FastAPI, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import os

from fastapi.responses import Response, PlainTextResponse
from datetime import datetime, timezone

from database import engine, Base, get_db
from routers import public, admin
from auth import create_admin_user, get_admin_user
import models
import crud

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Portfolio CMS API",
    description="Backend API for portfolio website with CMS functionality",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://67.217.60.85", "https://aathilducky.com", "http://aathilducky.com"],  # Update with your frontend URL and deployment URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for uploaded images
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Include routers
app.include_router(public.router, prefix="/api/v1", tags=["public"])
app.include_router(admin.router, prefix="/api/v1", tags=["admin"])

@app.on_event("startup")
async def startup_event():
    # Create default admin user if it doesn't exist
    db = next(get_db())
    try:
        admin_user = get_admin_user(db, "aathilducky")
        if not admin_user:
            create_admin_user(db, "aathilducky", "cyber.ducky123/A")
            print("Default admin user created")
        else:
            print("Admin user already exists")
    finally:
        db.close()

@app.get("/")
async def root():
    return {"message": "Portfolio CMS API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}



@app.get("/sitemap.xml")
def sitemap(db: Session = Depends(get_db)):
    settings = crud.get_or_create_seo_settings(db)
    base = (settings.canonical_base_url or "http://localhost:3000").rstrip("/")

    # Collect URLs
    urls = [
        {"loc": f"{base}/", "changefreq": "weekly", "priority": "1.0"},
        {"loc": f"{base}/projects", "changefreq": "weekly", "priority": "0.8"},
        {"loc": f"{base}/blog", "changefreq": "weekly", "priority": "0.8"},
    ]

    # Blog posts (published only)
    posts = crud.get_blog_posts(db, skip=0, limit=1000, published_only=True)
    for p in posts:
        lastmod = (p.updated_at or p.created_at).strftime("%Y-%m-%dT%H:%M:%SZ")
        urls.append({"loc": f"{base}/blog/{p.slug}", "lastmod": lastmod, "changefreq": "monthly", "priority": "0.7"})

    # Projects (published & not private)
    projects = crud.get_projects(db, skip=0, limit=1000, published_only=True)
    for pr in projects:
        # If an SEO canonical_path is set, use it; else fall back to /projects/{id}
        meta = crud.get_seo_meta(db, "project", pr.id)
        path = meta.canonical_path if meta and meta.canonical_path else f"/projects/{pr.id}"
        lastmod_dt = pr.updated_at or pr.created_at
        lastmod = lastmod_dt.strftime("%Y-%m-%dT%H:%M:%SZ") if lastmod_dt else None
        entry = {"loc": f"{base}{path}", "changefreq": "monthly", "priority": "0.6"}
        if lastmod: entry["lastmod"] = lastmod
        urls.append(entry)

    # Build XML
    items = []
    for u in urls:
        parts = [f"<loc>{u['loc']}</loc>"]
        if "lastmod" in u: parts.append(f"<lastmod>{u['lastmod']}</lastmod>")
        if "changefreq" in u: parts.append(f"<changefreq>{u['changefreq']}</changefreq>")
        if "priority" in u: parts.append(f"<priority>{u['priority']}</priority>")
        items.append("<url>" + "".join(parts) + "</url>")
    xml = '<?xml version="1.0" encoding="UTF-8"?>' \
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' \
          + "".join(items) + '</urlset>'

    return Response(content=xml, media_type="application/xml")

@app.get("/robots.txt")
def robots(db: Session = Depends(get_db)):
    settings = crud.get_or_create_seo_settings(db)
    txt = settings.robots_txt or "User-agent: *\nAllow: /\n"
    # Ensure sitemap line exists
    base = (settings.canonical_base_url or "http://localhost:3000").rstrip("/")
    if "Sitemap:" not in txt:
        txt += f"\nSitemap: {base}/sitemap.xml\n"
    return PlainTextResponse(txt)