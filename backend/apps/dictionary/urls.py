from django.urls import path
from .views import (
    DictionarySearchView,
    SearchSuggestionsView,
    UserSearchHistoryView,
    SentenceTranslationView,
    LanguageListView,
    PartOfSpeechListView,
    ContentReportCreateView,
    AdminPipelineLogListView,
    AdminMissingWordsListView,
    AdminTriggerWordIngestionView,
    AdminLexicalEntryListView,
    AdminVerifyEntryView,
    AdminReportListView,
    AdminReportResolveView,
)

urlpatterns = [
    # Consumer Dictionary & Translation APIs
    path("dictionary/search/", DictionarySearchView.as_view(), name="dictionary_search"),
    path("dictionary/suggestions/", SearchSuggestionsView.as_view(), name="dictionary_suggestions"),
    path("dictionary/history/", UserSearchHistoryView.as_view(), name="dictionary_history"),
    path("dictionary/translate/", SentenceTranslationView.as_view(), name="sentence_translate"),
    path("dictionary/languages/", LanguageListView.as_view(), name="languages_list"),
    path("dictionary/parts-of-speech/", PartOfSpeechListView.as_view(), name="pos_list"),
    path("dictionary/report/", ContentReportCreateView.as_view(), name="content_report_create"),
    # Administrative Monitoring & Automated Pipeline Oversight
    path(
        "admin/dictionary/automation-logs/",
        AdminPipelineLogListView.as_view(),
        name="admin_automation_logs",
    ),
    path(
        "admin/dictionary/missing-words/",
        AdminMissingWordsListView.as_view(),
        name="admin_missing_words",
    ),
    path(
        "admin/dictionary/missing-words/<uuid:missing_id>/trigger/",
        AdminTriggerWordIngestionView.as_view(),
        name="admin_trigger_missing_word_ingestion",
    ),
    path(
        "admin/dictionary/entries/",
        AdminLexicalEntryListView.as_view(),
        name="admin_lexical_entries",
    ),
    path(
        "admin/dictionary/entries/<uuid:entry_id>/verify/",
        AdminVerifyEntryView.as_view(),
        name="admin_verify_entry",
    ),
    path(
        "admin/dictionary/reports/",
        AdminReportListView.as_view(),
        name="admin_dictionary_reports",
    ),
    path(
        "admin/dictionary/reports/<uuid:report_id>/",
        AdminReportResolveView.as_view(),
        name="admin_resolve_report",
    ),
]
