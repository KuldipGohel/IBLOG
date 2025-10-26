from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from django.db import transaction
from collections import defaultdict
from .models import Post, Contact

# Temporary buffer to collect post status changes per transaction
_status_changes = defaultdict(lambda: {"approved": [], "rejected": []})


@receiver(pre_save, sender=Post)
def collect_post_status_changes(sender, instance, **kwargs):
    """
    Collect posts whose status changed to 'approved' or 'rejected'
    to send grouped email notifications later.
    """
    if not instance.pk:
        return  # New post creation — skip

    try:
        previous = Post.objects.get(pk=instance.pk)
    except Post.DoesNotExist:
        return

    # Detect if the status changed
    if previous.status != instance.status:
        if instance.status == 'approved':
            _status_changes[instance.author]["approved"].append(instance)
        elif instance.status == 'rejected':
            _status_changes[instance.author]["rejected"].append(instance)


@receiver(post_save, sender=Post)
def send_combined_status_notifications(sender, instance, **kwargs):
    """
    After all posts are saved in a transaction (e.g., multiple admin actions),
    send a single email per author summarizing all approved/rejected posts.
    """
    def _send_notifications():
        for author, changes in _status_changes.items():
            approved_posts = changes["approved"]
            rejected_posts = changes["rejected"]

            # Skip if user has no email
            if not author.email:
                continue

            # Build message
            lines = [f"Hi {author.username},", ""]
            if approved_posts:
                lines.append("🎉 The following posts have been APPROVED and are now live on iBlogs:")
                for post in approved_posts:
                    lines.append(f" - {post.title}")
                lines.append("")

            if rejected_posts:
                lines.append("❌ The following posts have been REJECTED:")
                for post in rejected_posts:
                    lines.append(f" - {post.title}")
                lines.append("")

            lines.append("Thank you for contributing to iBlogs!")
            lines.append("")
            lines.append("- The iBlogs Team")

            # Send one email per author summarizing all changes
            send_mail(
                subject="📢 Post Status Update from iBlogs",
                message="\n".join(lines),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[author.email],
                fail_silently=False,
            )

        # Clear after sending
        _status_changes.clear()

    # Register callback after transaction commit - safe for bulk admin saves
    transaction.on_commit(_send_notifications)


# Contact query email notification
@receiver(pre_save, sender=Contact)
def notify_user_on_contact_solved(sender, instance, **kwargs):
    """Send an email when an admin marks a contact query as 'solved'."""
    if not instance.pk:
        return  # New contact form submission, skip

    try:
        previous = Contact.objects.get(pk=instance.pk)
    except Contact.DoesNotExist:
        return

    # Only send when status changes to solved
    if previous.status != 'solved' and instance.status == 'solved':
        subject = f"✅ Your query '{instance.subject}' has been resolved"
        message = (
            f"Hi {instance.name},\n\n"
            f"We're happy to inform you that your query has been solved.\n\n"
            f"Subject: {instance.subject}\n"
            f"Message: {instance.message}\n\n"
            f"If you have further questions, feel free to contact us again.\n\n"
            f"Best regards,\nThe IBLOGS Team"
        )

        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[instance.email],
            fail_silently=False,
        )
