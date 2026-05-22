from flask import render_template, redirect, url_for, request, abort, flash
from flask_login import login_required, current_user
from models import Post, Category, Tag, Comment
from extensions import db
from sqlalchemy import desc, nullslast
from . import blog_bp
import re


def make_slug(title):
    slug = re.sub(r'[^\w\s-]', '', title.lower())
    slug = re.sub(r'[-\s]+', '-', slug)
    return slug.strip('-')


@blog_bp.route('/')
def index():
    page = request.args.get('page', 1, type=int)
    per_page = 10

    posts = Post.query.filter_by(is_published=True)\
        .order_by(nullslast(desc(Post.published_at)))\
        .order_by(desc(Post.created_at))\
        .paginate(page=page, per_page=per_page, error_out=False)

    categories = Category.query.all()
    tags = Tag.query.all()

    return render_template('blog/index.html', posts=posts, categories=categories, tags=tags)


@blog_bp.route('/post/<slug>')
def post(slug):
    post = Post.query.filter_by(slug=slug, is_published=True).first_or_404()
    post.view_count += 1
    db.session.commit()

    comments = Comment.query.filter_by(post_id=post.id, parent_id=None, is_approved=True)\
        .order_by(Comment.created_at.desc()).all()

    return render_template('blog/post.html', post=post, comments=comments)


@blog_bp.route('/category/<slug>')
def category(slug):
    category = Category.query.filter_by(slug=slug).first_or_404()
    page = request.args.get('page', 1, type=int)
    per_page = 10

    posts = Post.query.filter_by(category_id=category.id, is_published=True)\
        .order_by(Post.published_at.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)

    categories = Category.query.all()

    return render_template('blog/category.html', category=category, posts=posts, categories=categories)


@blog_bp.route('/tag/<slug>')
def tag(slug):
    tag = Tag.query.filter_by(slug=slug).first_or_404()
    page = request.args.get('page', 1, type=int)
    per_page = 10

    posts = Post.query.filter(Post.tags.any(id=tag.id), Post.is_published==True)\
        .order_by(Post.published_at.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)

    categories = Category.query.all()

    return render_template('blog/tag.html', tag=tag, posts=posts, categories=categories)


@blog_bp.route('/comment/<int:post_id>', methods=['POST'])
@login_required
def add_comment(post_id):
    post = Post.query.get_or_404(post_id)
    content = request.form.get('content', '').strip()

    if not content:
        flash('评论内容不能为空', 'warning')
        return redirect(url_for('blog.post', slug=post.slug))

    parent_id = request.form.get('parent_id', type=int)

    comment = Comment(content=content, author_id=current_user.id, post_id=post.id, parent_id=parent_id)
    db.session.add(comment)
    db.session.commit()

    flash('评论已提交', 'success')
    return redirect(url_for('blog.post', slug=post.slug))


@blog_bp.route('/search')
def search():
    query = request.args.get('q', '').strip()
    page = request.args.get('page', 1, type=int)
    per_page = 10

    if query:
        posts = Post.query.filter(
            Post.is_published==True,
            db.or_(Post.title.contains(query), Post.content.contains(query))
        ).paginate(page=page, per_page=per_page, error_out=False)
    else:
        posts = []

    categories = Category.query.all()

    return render_template('blog/search.html', posts=posts, query=query, categories=categories)
