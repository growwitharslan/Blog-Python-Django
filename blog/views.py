from django.shortcuts import render, redirect, get_object_or_404
from .models import Post, Category, Comment
from .forms import PostForm, RegisterForm, CommentForm, ContactForm  # ✅ import this
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.conf import settings
from django.core.mail import send_mail


def index(request):
    posts = Post.objects.all().order_by("-created_at")
    return render(request, "blog/index.html", {"posts": posts})


def register(request):  # Register user
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("login")
    else:
        form = RegisterForm()
    return render(request, "registration/register.html", {"form": form})


@login_required  # ✅ ensure user is logged in
def profile(request):  # User profile
    user_posts = Post.objects.filter(author=request.user).order_by("-created_at")
    user_comments = Comment.objects.filter(author=request.user).order_by("-created_at")
    liked_posts = request.user.liked_posts.all().order_by("-created_at")
    return render(
        request,
        "blog/profile.html",
        {
            "user_posts": user_posts,
            "user_comments": user_comments,
            "liked_posts": liked_posts,
        },
    )


def contact(request):
    return render(request, "blog/contact.html")  # Add a contact page if needed


def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            name = form.cleaned_data["name"]
            email = form.cleaned_data["email"]
            subject = form.cleaned_data["subject"]
            message = form.cleaned_data["message"]
            send_mail(
                subject,
                f"Message from {name} ({email}):\n\n{message}",
                settings.EMAIL_HOST_USER,
                [settings.EMAIL_HOST_USER],
            )
            messages.success(request, "Your message has been sent successfully!")
            return redirect("contact")
    else:
        form = ContactForm()
    return render(request, "blog/contact.html", {"form": form})


def post_form(request):  # Create post
    if request.method == "POST":
        form = PostForm(request.POST, request.FILES)  # ✅ use PostForm
        if form.is_valid():
            post = form.save(commit=False)  # ✅ save without committing
            post.author = request.user  # 👈 assign the logged-in user
            post.save()
            messages.success(
                request, "Post created successfully!"
            )  # ✅ add success message
            return redirect("index")
    else:
        form = PostForm()  # ✅ use PostForm
    return render(request, "blog/post_form.html", {"form": form})


def edit_post(request, post_id):  # Edit post
    post = Post.objects.get(id=post_id)
    if request.user != post.author:
        return redirect("home")

    if request.method == "POST":
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, "Post updated successfully!")
            return redirect("blog_detail", post_id=post.id)
    else:
        form = PostForm(instance=post)

    return render(request, "blog/post_form.html", {"form": form})


def delete_post(request, post_id):
    post = Post.objects.get(id=post_id)
    if request.user == post.author:
        post.delete()
        # i want to delete image file too
        if post.image:
            post.image.delete(save=False)
        messages.success(request, "Post deleted successfully!")
    return redirect("index")  # ✅ redirect to index after deletion


# def toggle_like(request, post_id):
#     post = Post.objects.get.all(id=post_id)
#     if request.user in post.likes.all():
#         post.likes.remove(request.user)
#         messages.success(request, "You unliked this post.")
#     else:
#         post.likes.add(request.user)
#         messages.success(request, "You liked this post.")
#     return redirect(
#         "blog_detail", post_id=post.id
#     )  # ✅ redirect to the post detail page


# def toggle_like(request, post_id):
#     post = get_object_or_404(Post, id=post_id)
#     user = request.user

#     if user in post.likes.all():  # <-- fix is here                       ## without ajax
#         post.likes.remove(user)
#     else:
#         post.likes.add(user)

#     return redirect("blog_detail", post_id=post.id)


def toggle_like(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    user = request.user

    if user in post.likes.all():  # <-- fix is here                       ## with ajax
        post.likes.remove(user)
        liked = False
    else:
        post.likes.add(user)
        liked = True

    return JsonResponse(
        {
            "liked": liked,
            "like_count": post.likes.count(),
        }
    )


...


def post_detail(request, post_id):
    post = Post.objects.get(id=post_id)
    comments = post.comments.all().order_by(
        "-created_at"
    )  # ✅ fetch comments related to the post
    if request.method == "POST":
        if request.user.is_authenticated:
            form = CommentForm(request.POST)
            if form.is_valid():
                comment = form.save(commit=False)
                comment.post = post  # 👈 associate comment with the post
                comment.author = request.user  # 👈 assign the logged-in user
                comment.save()
                messages.success(request, "Comment added successfully!")
                return redirect("blog_detail", post_id=post.id)
        else:
            messages.error(request, "You must be logged in to comment.")
            return redirect("login")
    else:
        form = CommentForm()
    return render(
        request,
        "blog/blog_detail.html",
        {
            "post": post,
            "comments": comments,
            "form": form,
        },
    )


# def posts_by_category(request, category_id):
#     category = Category.objects.get(id=category_id)
#     posts = category.posts.all()
#     return render(request, "blog/category_posts.html", {"category": category, "posts": posts})
