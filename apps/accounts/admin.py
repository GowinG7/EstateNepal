from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User, UserProfile


@admin.register(User)
class EstateUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'role', 'is_active', 'is_staff')
    list_filter = ('role', 'is_active', 'is_staff')
    fieldsets = UserAdmin.fieldsets + (('Estate Nepal role', {'fields': ('role',)}),)
    add_fieldsets = UserAdmin.add_fieldsets + (('Estate Nepal role', {'fields': ('role',)}),)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'district', 'municipality')
    search_fields = ('user__username', 'phone', 'district', 'municipality')

# Register your models here.
