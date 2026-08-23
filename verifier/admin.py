from django.contrib import admin
from .models import Claim, Evidence, Verdict

@admin.action(description='Manually Verify Selected Claims')
def make_verified(modeladmin, request, queryset):
    queryset.update(status='verified')
@admin.action(description='Approve and Verify Claim')
def approve_claim(modeladmin, request, queryset):
    queryset.update(status='verified')

class EvidenceInline(admin.TabularInline):
    model = Evidence
    extra = 0
    readonly_fields = ('text', 'source_url', 'score')

class VerdictInline(admin.StackedInline):
    model = Verdict
    readonly_fields = ('stance', 'explanation', 'confidence')
    can_delete = False

@admin.register(Claim)
class ClaimAdmin(admin.ModelAdmin):
    list_display = ('id', 'content_truncated', 'claim_type', 'status', 'created_at')
    list_filter = ('status', 'claim_type')
    inlines = [EvidenceInline, VerdictInline]
    actions = [make_verified, approve_claim]

    def content_truncated(self, obj):
        text = obj.claim_text or ""
        return text[:50] + "..." if len(text) > 50 else text
    content_truncated.short_description = 'Claim Text'

admin.site.register(Evidence)
admin.site.register(Verdict)