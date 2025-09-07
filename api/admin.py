from django.contrib import admin
from django.db.models import Max
from .models import Users, Gift, SovgaOlganlar
from unfold.admin import ModelAdmin

# Inline for showing all gifts a user has received
class SovgaOlganlarInline(admin.TabularInline):
    model = SovgaOlganlar
    extra = 0
    readonly_fields = ['gift', 'created']
    can_delete = False
    ordering = ['-created']  # Sort by date, newest first

# Register Users model with inline
@admin.register(Users)
class UsersAdmin(ModelAdmin):
    list_display = ['user_id', 'balance', 'created']
    inlines = [SovgaOlganlarInline]

# Register Gift model
@admin.register(Gift)
class GiftAdmin(ModelAdmin):
    list_display = ['name', 'created']

# Custom queryset to show only one gift per user
class SovgaOlganlarAdmin(ModelAdmin):
    list_display = ['user', 'latest_gift', 'latest_date']
    
    def get_queryset(self, request):
        # Get the latest gift for each user
        queryset = SovgaOlganlar.objects.filter(
            id__in=SovgaOlganlar.objects.values('user').annotate(
                latest_id=Max('id')
            ).values('latest_id')
        )
        return queryset
    
    def latest_gift(self, obj):
        return obj.gift.name
    latest_gift.short_description = "Sovg'a"
    
    def latest_date(self, obj):
        return obj.created
    latest_date.short_description = "Sana"

admin.site.register(SovgaOlganlar, SovgaOlganlarAdmin)
from django.contrib.auth.models import User, Group
admin.site.unregister([User, Group])