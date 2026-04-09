from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.utils.text import slugify


class Category(models.Model):
    """News category (Technology, Sports, etc.)"""
    name  = models.CharField(max_length=100)
    slug  = models.SlugField(unique=True, blank=True)
    icon  = models.CharField(max_length=10, default='📰')

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']

    #auto slug creation
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Article(models.Model):
    """A news article — either added manually or fetched from NewsAPI."""
    title        = models.CharField(max_length=400)
    slug         = models.SlugField(unique=True, blank=True, max_length=420)
    description  = models.TextField()
    content      = models.TextField(blank=True)

    # local upload OR external URL — get_image() picks whichever is set
    image        = models.ImageField(upload_to='news/', blank=True, null=True)
    image_url    = models.URLField(blank=True, null=True, max_length=600)
    category     = models.ForeignKey(Category, on_delete=models.SET_NULL,
                                     null=True, blank=True, related_name='articles')
    author       = models.ForeignKey(User, on_delete=models.SET_NULL,
                                     null=True, blank=True)
    source       = models.CharField(max_length=200, blank=True)
    source_url   = models.URLField(blank=True, max_length=600)
    published_at = models.DateTimeField(default=timezone.now)
    created_at   = models.DateTimeField(auto_now_add=True)
    is_published = models.BooleanField(default=True)

    # Prevent duplicate NewsAPI articles
    api_id  = models.CharField(max_length=400, blank=True, unique=True, null=True)

    class Meta:
        ordering = ['-published_at']

    # ---- auto-slug -----
    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:400]
            slug, n = base, 1
            while Article.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f'{base}-{n}'; n += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title[:80]

    def get_image(self):
        if self.image:
            return self.image.url
        if self.image_url:
            return self.image_url
        return None

    @property
    def like_count(self):
        return self.likes.count()

    @property
    def comment_count(self):
        return self.comments.count()

#class like
class Like(models.Model):
    article  = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='likes')
    user  = models.ForeignKey(User,    on_delete=models.CASCADE, related_name='likes')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('article', 'user')

    def __str__(self):
        return f'{self.user.username} ❤ {self.article.title[:40]}'

#class comment
class Comment(models.Model):
    article    = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='comments')
    user       = models.ForeignKey(User,    on_delete=models.CASCADE, related_name='comments')
    text       = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} → {self.article.title[:40]}'

#userprofile
class UserProfile(models.Model):
    user                  = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar                = models.ImageField(upload_to='avatars/', blank=True, null=True)
    bio                   = models.TextField(blank=True)
    preferred_categories  = models.ManyToManyField(Category, blank=True)

    def __str__(self):
        return f"{self.user.username}'s profile"

    def get_avatar(self):
        return self.avatar.url if self.avatar else None
