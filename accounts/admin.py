from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("username", "email", "balance", "is_staff")
    list_filter = ("is_staff", "is_superuser")
    fieldsets = BaseUserAdmin.fieldsets + (("Баланс", {"fields": ("balance",)}),)
    add_fieldsets = BaseUserAdmin.add_fieldsets + (("Баланс", {"fields": ("balance",)}),)
