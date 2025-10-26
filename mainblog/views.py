from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Post, Category, CustomUser, Contact
from .forms import PostForm, CustomUserCreationForm
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.urls import reverse_lazy
from django.db import IntegrityError
from django.contrib.auth.views import PasswordResetView
from django.contrib.auth import get_user_model
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
import random
from django.core.paginator import Paginator
from django.contrib.sites.shortcuts import get_current_site
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.contrib.auth.tokens import default_token_generator


User = get_user_model()

# Home Page
def home(request):
     # Fetch all approved posts 
     posts_list = Post.objects.filter(status='approved').order_by('-created_at') 
     
     # Apply pagination
     paginator = Paginator(posts_list, 5) 
     page_number = request.GET.get('page') 
     posts = paginator.get_page(page_number) 
     
     # Get 5 random categories 
     all_cats = list(Category.objects.all()) 
     cats = random.sample(all_cats, min(len(all_cats), 5)) 
     return render(request, 'pages/home.html', {'posts': posts, 'cats': cats})


# Post View
def post(request, url):
    post = get_object_or_404(Post, url=url)
    # Fetch 5 random categories
    cats = Category.objects.order_by('?')[:5]
    return render(request, 'posts/posts.html', {'post': post, 'cats': cats})


# Category Page
def category(request, url):
    cat = get_object_or_404(Category, url=url)
    posts = Post.objects.filter(cat=cat, status='approved').order_by('-created_at')
    cats = None 

    paginator = Paginator(posts, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)


    return render(request, 'posts/category.html', {
        'cats': cats,
        'cat': cat,
        'page_obj': page_obj,
        'posts': page_obj.object_list
    })


# About Page
def about(request):
    return render(request, 'pages/about.html')


# Create Post
@login_required
def create_post(request):
    if request.method == "POST":
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user

            # URL is now auto-generated in models.py
            try:
                post.save()
                messages.success(request, "✅ Your post was submitted for approval.")
                return redirect('create_post')
            except IntegrityError:
                messages.error(request, "❌ Something went wrong. Please try again.")
        else:
            messages.error(request, "⚠️ Please correct the errors below.")
    else:
        form = PostForm()

    return render(request, 'posts/create_post.html', {'form': form})


# Profile Page
@login_required
def profile(request):
    posts_list = Post.objects.filter(author=request.user).order_by('-created_at')
    paginator = Paginator(posts_list, 5)

    page_number = request.GET.get('page')
    posts = paginator.get_page(page_number)

    return render(request, 'posts/profile.html', {'posts': posts})


@login_required
def edit_post(request, post_id):
    post = get_object_or_404(Post, post_id=post_id, author=request.user)
    
    if request.method == "POST":
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ Your post has been updated successfully.")
            return redirect('profile')
        else:
            messages.error(request, "⚠️ Please correct the errors below.")
    else:
        form = PostForm(instance=post)
    
    return render(request, 'posts/edit_post.html', {'form': form, 'post': post})


@login_required
def delete_post(request, post_id):
    post = get_object_or_404(Post, post_id=post_id, author=request.user)
    post.delete()
    messages.success(request, "🗑️ Your post has been deleted successfully.")
    return redirect('profile')


# Signup
def signup(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Account created successfully! You can now log in.")
            return redirect('login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'authentication/signup.html', {'form': form})


# Login (Email-based)
def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        user = authenticate(request, email=email, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, "Invalid email or password.")
    return render(request, 'authentication/login.html')


# Logout
def logout_view(request):
    logout(request)
    return redirect('home')


# Password Reset
class CustomPasswordResetView(PasswordResetView):
    template_name = 'password_reset/password_reset.html'
    success_url = reverse_lazy('password_reset_done')
    html_email_template_name = 'password_reset/password_reset_email.html'
    subject = "Password Reset Request — IBLOGS"

    def form_valid(self, form):
        email = form.cleaned_data.get('email')

        # Check if user exists
        if not CustomUser.objects.filter(email=email).exists():
            messages.error(self.request, "This email is not registered.")
            return self.form_invalid(form)

        user = CustomUser.objects.get(email=email)
        domain = get_current_site(self.request).domain
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        protocol = 'https' if self.request.is_secure() else 'http'

        context = {
            'user': user,
            'domain': domain,
            'uid': uid,
            'token': token,
            'protocol': protocol,
        }

        # Render and send the email
        html_content = render_to_string(self.html_email_template_name, context)
        text_content = strip_tags(html_content)

        msg = EmailMultiAlternatives(
            subject=self.subject,
            body=text_content,
            from_email="IBLOGS <noreply@iblogs.com>",
            to=[email],
        )
        msg.attach_alternative(html_content, "text/html")
        msg.send()

        return redirect(self.success_url)


def all_categories(request):
    query = request.GET.get('q', '').strip()  # Get search query

    if query:
        # Filter categories when searching
        cats = Category.objects.filter(title__icontains=query)
    else:
        # Otherwise, show all categories
        cats = Category.objects.all()

    return render(request, 'pages/all_categories.html', {
        'cats': cats,
        'query': query,
    })


def contact(request):
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        subject = request.POST.get("subject")
        message = request.POST.get("message")

        # If user is logged in, associate the user
        user = request.user if request.user.is_authenticated else None

        Contact.objects.create(
            user=user,
            name=name,
            email=email,
            subject=subject,
            message=message
        )
        messages.success(request, "Your message has been sent successfully!")

        # Store email in session for guest users
        if not request.user.is_authenticated:
            request.session["guest_email"] = email

        return redirect("contact")

    # Fetch only specific user's 5 latest queries
    if request.user.is_authenticated:
        latest_queries = Contact.objects.filter(user=request.user).order_by("-created_at")[:5]
        initial_data = {"name": request.user.username, "email": request.user.email}
    else:
        guest_email = request.session.get("guest_email")
        latest_queries = Contact.objects.filter(email=guest_email).order_by("-created_at")[:5] if guest_email else []
        initial_data = {"name": "", "email": guest_email or ""}

    context = {
        "latest_queries": latest_queries,
        "initial": initial_data,
    }

    return render(request, "pages/contact.html", context)
