from django.contrib import admin

from .models import Property, PropertyAmenity, PropertyDocument, PropertyImage


class PropertyImageInline(admin.TabularInline):
    model = PropertyImage
    extra = 1


class PropertyDocumentInline(admin.TabularInline):
    model = PropertyDocument
    extra = 1


@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'owner',
        'approval_status',
        'availability',
        'is_featured',
        'created_at',
    )
    list_filter = ('approval_status', 'availability', 'listing_type', 'property_type', 'is_featured')
    search_fields = ('title', 'location', 'district', 'municipality', 'owner__username')
    readonly_fields = ('public_id', 'reviewed_by', 'reviewed_at', 'created_at', 'updated_at')
    inlines = (PropertyImageInline, PropertyDocumentInline)


@admin.register(PropertyAmenity)
class PropertyAmenityAdmin(admin.ModelAdmin):
    search_fields = ('name',)

# Register your models here.
