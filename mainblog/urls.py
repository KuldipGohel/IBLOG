from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from .views import CustomPasswordResetView

urlpatterns = [
    # Main Pages
    path('', views.home, name='home'),
    path('home/', views.home, name='home'),
    path('blog/<slug:url>/', views.post, name='post'),
    path('category/<slug:url>/', views.category, name='category'),
    path('about/', views.about, name='about'),
    path('create-post/', views.create_post, name='create_post'),
    path('profile/', views.profile, name='profile'),
    path("delete-post/<int:post_id>/", views.delete_post, name="delete_post"),
    path("edit-post/<int:post_id>/", views.edit_post, name="edit_post"),
    path('categories/', views.all_categories, name='all_categories'),
    path('contact/', views.contact, name='contact'),

    # Authentication
    path('signup/', views.signup, name='signup'),
    path('login/', views.login_view, name='login'),
    path('accounts/login/', views.login_view, name='account_login'),  # Django expects this for login_required
    path('logout/', views.logout_view, name='logout'),

    # Password Reset Flow (Custom)
     # Request reset form (user enters email)
    path(
        'password-reset/',
        CustomPasswordResetView.as_view(),
        name='password_reset'
    ),

    # Email sent confirmation page
    path(
        'password-reset/done/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='password_reset/password_reset_done.html'
        ),
        name='password_reset_done'
    ),

    # Link clicked in email → user resets password
    path(
        'reset/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='password_reset/password_reset_confirm.html'
        ),
        name='password_reset_confirm'
    ),

    # Password successfully reset confirmation
    path(
        'reset/done/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='password_reset/password_reset_complete.html'
        ),
        name='password_reset_complete'
    ),
]
