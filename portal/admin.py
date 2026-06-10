from django.contrib import admin
from .models import *

class ClaimAdmin(admin.ModelAdmin):
    list_display = ['item', 'user', 'status', 'created_at']
    list_filter = ['status']
    search_fields = ['item__title', 'user__username']

admin.site.register(Category)
admin.site.register(LostItem)
admin.site.register(FoundItem)
admin.site.register(ClaimRequest, ClaimAdmin)