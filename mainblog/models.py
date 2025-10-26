from django.db import models
from django.utils.html import format_html
from django.contrib.auth.models import AbstractUser, BaseUserManager
from tinymce.models import HTMLField
from django.utils.text import slugify
from django.conf import settings
import uuid


# Custom User Manager
class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("The Email field must be set")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, password, **extra_fields)


# Custom User Model
class CustomUser(AbstractUser):
    email = models.EmailField(unique=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def __str__(self):
        return self.email


# Category Model
class Category(models.Model):
    cat_id = models.AutoField(primary_key=True)
    title = models.CharField(max_length=100)
    description = models.TextField()
    url = models.SlugField(max_length=100, unique=True)
    image = models.ImageField(upload_to='category/')
    add_date = models.DateTimeField(auto_now_add=True)

    def image_tag(self):
        if self.image:
            return format_html('<img src="/media/{}" style="width:40px; height:40px; border-radius:50%" />', self.image)
        return "No Image"

    def __str__(self):
        return self.title

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['title']


# Post Model
class Post(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    post_id = models.AutoField(primary_key=True)
    title = models.CharField(max_length=200)
    content = HTMLField()
    url = models.SlugField(max_length=100, unique=True, blank=True)
    cat = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='posts')
    suggested_category = models.CharField(max_length=100, blank=True, null=True)
    image = models.ImageField(upload_to='post/')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='user_posts')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.url:
            base_slug = slugify(self.title)
            random_part = uuid.uuid4().hex[:6]
            self.url = f"{base_slug}-{random_part}"
        super().save(*args, **kwargs)

    def image_tag(self):
        if self.image:
            return format_html('<img src="/media/{}" style="width:60px; height:60px; border-radius:8px;" />', self.image)
        return "No Image"

    def __str__(self):
        return self.title

    class Meta:
        ordering = ['-created_at']


# Contact Model
class Contact(models.Model):
    # Used settings.AUTH_USER_MODEL for compatibility
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    status = models.CharField(
        max_length=20,
        choices=[('pending', 'Pending'), ('solved', 'Solved')],
        default='pending'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.subject} ({self.name})"
