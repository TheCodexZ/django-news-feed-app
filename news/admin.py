from django.contrib import admin
from .models import Category, Article, Like, Comment, UserProfile


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display       = ['name', 'slug', 'icon']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display        = ['title', 'category', 'source', 'published_at', 'is_published']
    list_filter         = ['category', 'is_published', 'published_at']
    search_fields       = ['title', 'description', 'source']
    prepopulated_fields = {'slug': ('title',)}
    list_editable       = ['is_published']
    date_hierarchy      = 'published_at'

    fieldsets = (
        ('Content', {'fields': ('title', 'slug', 'description', 'content', 'category')}),
        ('Media',   {'fields': ('image', 'image_url')}),
        ('Meta',    {'fields': ('author', 'source', 'source_url', 'published_at', 'is_published', 'api_id')}),
    )


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display  = ['user', 'article', 'created_at']
    search_fields = ['user__username', 'text']


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ['user', 'article', 'created_at']


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display      = ['user']
    filter_horizontal = ['preferred_categories']
