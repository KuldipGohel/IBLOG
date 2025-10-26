from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.core.mail import send_mail
from django.conf import settings
from .models import Category, Post, CustomUser, Contact


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display = ('username', 'email', 'is_active', 'is_staff', 'is_superuser')
    search_fields = ('username', 'email')


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('image_tag', 'title', 'description', 'url', 'add_date')
    search_fields = ('title',)
    list_per_page = 15


@admin.action(description='✅ Approve selected posts')
def approve_posts(modeladmin, request, queryset):
    for post in queryset:
        post.status = 'approved'
        post.save() 


@admin.action(description='❌ Reject selected posts')
def reject_posts(modeladmin, request, queryset):
    for post in queryset:
        post.status = 'rejected'
        post.save()  


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'cat', 'status', 'created_at')
    list_filter = ('status', 'cat')
    search_fields = ('title', 'author__username')
    actions = [approve_posts, reject_posts]
    ordering = ('-created_at',)
    readonly_fields = ('url',)
    list_per_page = 15



@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subject', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('name', 'email', 'subject', 'message')
    list_per_page = 15

