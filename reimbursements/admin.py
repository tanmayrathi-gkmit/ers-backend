from django.contrib import admin

from .models import Expense, Request

admin.site.register(Request)
admin.site.register(Expense)
