from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from models import User, Post, Category, Tag, Comment, Link
from extensions import db
from . import admin_bp
from datetime import datetime
import re


def make_slug(title):
    slug = re.sub(r'[^\w\s-]', '', title.lower())
    slug = re.sub(r'[-\s]+', '-', slug)
    return slug.strip('-')


@admin_bp.route('/')
@login_required
def index():
    if not current_user.is_admin:
        abort(403)

    stats = {
        'posts': Post.query.count(),
        'categories': Category.query.count(),
        'comments': Comment.query.count(),
        'users': User.query.count()
    }

    recent_posts = Post.query.order_by(Post.created_at.desc()).limit(5).all()
    recent_comments = Comment.query.order_by(Comment.created_at.desc()).limit(5).all()

    return render_template('admin/index.html', stats=stats, recent_posts=recent_posts, recent_comments=recent_comments)


@admin_bp.route('/posts')
@login_required
def posts():
    if not current_user.is_admin:
        abort(403)

    page = request.args.get('page', 1, type=int)
    per_page = 20

    posts = Post.query.order_by(Post.created_at.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)

    return render_template('admin/posts.html', posts=posts)


@admin_bp.route('/post/create', methods=['GET', 'POST'])
@login_required
def create_post():
    if not current_user.is_admin:
        abort(403)

    if request.method == 'POST':
        title = request.form.get('title')
        slug = request.form.get('slug') or make_slug(title)
        summary = request.form.get('summary')
        content = request.form.get('content')
        category_id = request.form.get('category_id', type=int)
        tags = request.form.getlist('tags')
        is_published = request.form.get('is_published') == 'on'
        is_featured = request.form.get('is_featured') == 'on'

        if Post.query.filter_by(slug=slug).first():
            flash('slug已存在', 'danger')
            return render_template('admin/post_form.html', post=None)

        post = Post(
            title=title,
            slug=slug,
            summary=summary,
            content=content,
            author_id=current_user.id,
            category_id=category_id,
            is_published=is_published,
            is_featured=is_featured,
            published_at=datetime.utcnow() if is_published else None
        )

        for tag_name in tags:
            tag_name = tag_name.strip()
            if tag_name:
                tag = Tag.query.filter_by(name=tag_name).first()
                if not tag:
                    tag = Tag(name=tag_name, slug=make_slug(tag_name))
                    db.session.add(tag)
                post.tags.append(tag)

        db.session.add(post)
        db.session.commit()

        flash('文章已创建', 'success')
        return redirect(url_for('admin.posts'))

    categories = Category.query.all()
    tags = Tag.query.all()

    return render_template('admin/post_form.html', post=None, categories=categories, tags=tags)


@admin_bp.route('/post/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_post(id):
    if not current_user.is_admin:
        abort(403)

    post = Post.query.get_or_404(id)

    if request.method == 'POST':
        post.title = request.form.get('title')
        slug = request.form.get('slug') or make_slug(post.title)
        post.summary = request.form.get('summary')
        post.content = request.form.get('content')
        post.category_id = request.form.get('category_id', type=int)
        post.is_published = request.form.get('is_published') == 'on'
        post.is_featured = request.form.get('is_featured') == 'on'

        if not post.published_at and post.is_published:
            post.published_at = datetime.utcnow()

        existing_tag = Post.query.filter_by(id=id).first().tags
        post.tags.clear()

        tags = request.form.getlist('tags')
        for tag_name in tags:
            tag_name = tag_name.strip()
            if tag_name:
                tag = Tag.query.filter_by(name=tag_name).first()
                if not tag:
                    tag = Tag(name=tag_name, slug=make_slug(tag_name))
                    db.session.add(tag)
                post.tags.append(tag)

        db.session.commit()
        flash('文章已更新', 'success')
        return redirect(url_for('admin.posts'))

    categories = Category.query.all()
    all_tags = Tag.query.all()

    return render_template('admin/post_form.html', post=post, categories=categories, tags=all_tags)


@admin_bp.route('/post/delete/<int:id>', methods=['POST'])
@login_required
def delete_post(id):
    if not current_user.is_admin:
        abort(403)

    post = Post.query.get_or_404(id)
    db.session.delete(post)
    db.session.commit()

    flash('文章已删除', 'success')
    return redirect(url_for('admin.posts'))


@admin_bp.route('/categories')
@login_required
def categories():
    if not current_user.is_admin:
        abort(403)

    categories = Category.query.order_by(Category.created_at.desc()).all()
    return render_template('admin/categories.html', categories=categories)


@admin_bp.route('/category/create', methods=['POST'])
@login_required
def create_category():
    if not current_user.is_admin:
        abort(403)

    name = request.form.get('name')
    slug = request.form.get('slug') or make_slug(name)
    description = request.form.get('description')

    if Category.query.filter_by(slug=slug).first():
        flash('分类slug已存在', 'danger')
    else:
        category = Category(name=name, slug=slug, description=description)
        db.session.add(category)
        db.session.commit()
        flash('分类已创建', 'success')

    return redirect(url_for('admin.categories'))


@admin_bp.route('/category/delete/<int:id>', methods=['POST'])
@login_required
def delete_category(id):
    if not current_user.is_admin:
        abort(403)

    category = Category.query.get_or_404(id)
    db.session.delete(category)
    db.session.commit()

    flash('分类已删除', 'success')
    return redirect(url_for('admin.categories'))


@admin_bp.route('/comments')
@login_required
def comments():
    if not current_user.is_admin:
        abort(403)

    page = request.args.get('page', 1, type=int)
    per_page = 20

    comments = Comment.query.order_by(Comment.created_at.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)

    return render_template('admin/comments.html', comments=comments)


@admin_bp.route('/comment/<int:id>/approve', methods=['POST'])
@login_required
def approve_comment(id):
    if not current_user.is_admin:
        abort(403)

    comment = Comment.query.get_or_404(id)
    comment.is_approved = True
    db.session.commit()

    flash('评论已审核', 'success')
    return redirect(url_for('admin.comments'))


@admin_bp.route('/comment/<int:id>/delete', methods=['POST'])
@login_required
def delete_comment(id):
    if not current_user.is_admin:
        abort(403)

    comment = Comment.query.get_or_404(id)
    db.session.delete(comment)
    db.session.commit()

    flash('评论已删除', 'success')
    return redirect(url_for('admin.comments'))


@admin_bp.route('/links')
@login_required
def links():
    if not current_user.is_admin:
        abort(403)

    links = Link.query.order_by(Link.sort_order.asc()).all()
    return render_template('admin/links.html', links=links)


@admin_bp.route('/link/create', methods=['POST'])
@login_required
def create_link():
    if not current_user.is_admin:
        abort(403)

    link = Link(
        name=request.form.get('name'),
        url=request.form.get('url'),
        description=request.form.get('description'),
        is_active=request.form.get('is_active') == 'on',
        sort_order=request.form.get('sort_order', 0, type=int)
    )
    db.session.add(link)
    db.session.commit()

    flash('链接已创建', 'success')
    return redirect(url_for('admin.links'))


@admin_bp.route('/link/delete/<int:id>', methods=['POST'])
@login_required
def delete_link(id):
    if not current_user.is_admin:
        abort(403)

    link = Link.query.get_or_404(id)
    db.session.delete(link)
    db.session.commit()

    flash('链接已删除', 'success')
    return redirect(url_for('admin.links'))
