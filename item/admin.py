from django.contrib import admin
# modify /admin

# Register your models here.
from .models import Category, Item
# .models because same folder

admin.site.register(Category)
admin.site.register(Item)
