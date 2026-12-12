from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.timezone import now
from .forms import CommentForm, PostForm, ProfileForm
from .models import Category, Comment, Post


def posts_queryset():
    return Post.objects.select_related(
        'author', 'category', 'location').annotate(
            comment_count=Count('comments')).order_by('-pub_date')


def published(posts):
    return posts.filter(is_published=True,
                        category__is_published=True,
                        pub_date__lte=now())


def page(request, posts):
    return Paginator(posts, 10).get_page(request.GET.get('page'))


def index(request):
    return render(request, 'blog/index.html',
                  {'page_obj': page(request, published(posts_queryset()))})


def post_detail(request, post_id):
    posts = posts_queryset()
    post = get_object_or_404(posts, pk=post_id)
    if request.user != post.author:
        post = get_object_or_404(published(posts), pk=post_id)
    return render(
        request, 'blog/detail.html', {
            'post': post,
            'form': CommentForm(),
            'comments': post.comments.select_related('author')
        })


def category_posts(request, category_slug):
    category = get_object_or_404(Category,
                                 slug=category_slug,
                                 is_published=True)
    return render(
        request, 'blog/category.html', {
            'category':
            category,
            'page_obj':
            page(request,
                 published(posts_queryset()).filter(category=category))
        })


def profile(request, username):
    user = get_object_or_404(get_user_model(), username=username)
    posts = posts_queryset().filter(author=user)
    if request.user != user:
        posts = published(posts)
    return render(request, 'blog/profile.html', {
        'profile': user,
        'page_obj': page(request, posts)
    })


@login_required
def edit_profile(request):
    form = ProfileForm(request.POST or None, instance=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/user.html', {'form': form})


@login_required
def create_post(request):
    form = PostForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def edit_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    if post.author != request.user:
        return redirect('blog:post_detail', post_id=post_id)
    form = PostForm(request.POST or None, request.FILES or None, instance=post)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def delete_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    if post.author != request.user:
        return redirect('blog:post_detail', post_id=post_id)
    if request.method == 'POST':
        post.delete()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/create.html',
                  {'form': PostForm(instance=post)})


@login_required
def add_comment(request, post_id):
    post = get_object_or_404(published(posts_queryset()), pk=post_id)
    form = CommentForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()
    return redirect('blog:post_detail', post_id=post_id)


@login_required
def edit_comment(request, post_id, comment_id):
    comment = get_object_or_404(Comment,
                                pk=comment_id,
                                post_id=post_id,
                                author=request.user)
    form = CommentForm(request.POST or None, instance=comment)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/comment.html', {
        'comment': comment,
        'form': form
    })


@login_required
def delete_comment(request, post_id, comment_id):
    comment = get_object_or_404(Comment,
                                pk=comment_id,
                                post_id=post_id,
                                author=request.user)
    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/comment.html', {'comment': comment})
