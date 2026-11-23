import logging
from rest_framework import status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django.utils import timezone
from django.shortcuts import get_object_or_404

from apps.dictionary.models import (
    Language,
    PartOfSpeech,
    LexicalEntry,
    MissingWordLog,
    PipelineExecutionLog,
    SentenceTranslationRecord,
)
from apps.users.models import UserReport
from apps.users.permissions import IsAdminUser, IsModeratorOrAdmin
from .serializers import (
    DictionarySearchQuerySerializer,
    SentenceTranslationRequestSerializer,
    LanguageSerializer,
    PartOfSpeechSerializer,
    ContentReportRequestSerializer,
    MissingWordLogSerializer,
    PipelineExecutionLogSerializer,
    LexicalEntryAdminSerializer,
    UserReportDetailSerializer,
)
from .pipeline import PipelineOrchestrator, classify_query_type

logger = logging.getLogger("apps.dictionary")


class StandardResultsSetPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100


# =============================================================================
# Consumer Dictionary & Translation APIs
# =============================================================================


class DictionarySearchView(APIView):
    """
    Multilingual word and phrase search endpoint.
    Retrieves rich lexicographical entries or synthesizes missing content
    via the automated content pipeline.
    """

    permission_classes = [permissions.AllowAny]

    def get(self, request):
        serializer = DictionarySearchQuerySerializer(data=request.query_params)
        if not serializer.is_valid():
            return Response(
                {"error": "Invalid query parameters.", "details": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )

        query = serializer.validated_data["q"]
        source_lang = serializer.validated_data.get("source") or None
        target_lang = serializer.validated_data.get("target") or None

        # Check if query is a full sentence
        q_type = classify_query_type(query)
        if q_type == "sentence":
            # Automatically route to sentence translation engine
            translation_result = PipelineOrchestrator.execute_translation_pipeline(
                text=query,
                source_lang_code=source_lang,
                target_lang_code=target_lang,
                user=request.user,
            )
            return Response(
                {
                    "query_type": "sentence",
                    "translation": translation_result,
                },
                status=status.HTTP_200_OK,
            )

        # Lexical entry / phrase pipeline
        result = PipelineOrchestrator.execute_dictionary_pipeline(
            query=query,
            source_lang_code=source_lang,
            target_lang_code=target_lang,
            user=request.user,
        )

        return Response(result, status=status.HTTP_200_OK)


class SentenceTranslationView(APIView):
    """
    Dedicated endpoint for translating phrases, sentences, or paragraphs.
    Language-pair independent.
    """

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = SentenceTranslationRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"error": "Invalid translation request.", "details": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )

        text = serializer.validated_data["text"]
        source_lang = serializer.validated_data.get("source_lang") or None
        target_lang = serializer.validated_data.get("target_lang") or None

        result = PipelineOrchestrator.execute_translation_pipeline(
            text=text,
            source_lang_code=source_lang,
            target_lang_code=target_lang,
            user=request.user,
        )

        return Response(result, status=status.HTTP_200_OK)


class LanguageListView(APIView):
    """List all supported natural languages."""

    permission_classes = [permissions.AllowAny]

    def get(self, request):
        languages = Language.objects.filter(is_active=True).order_by("name")
        serializer = LanguageSerializer(languages, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class PartOfSpeechListView(APIView):
    """List grammatical parts of speech."""

    permission_classes = [permissions.AllowAny]

    def get(self, request):
        pos = PartOfSpeech.objects.all().order_by("code")
        serializer = PartOfSpeechSerializer(pos, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class SearchSuggestionsView(APIView):
    """Real-time autocomplete search suggestions."""

    permission_classes = [permissions.AllowAny]

    def get(self, request):
        prefix = request.query_params.get("q", "").strip()
        if not prefix or len(prefix) < 1:
            return Response([], status=status.HTTP_200_OK)

        # Match headword or romanization
        entries = LexicalEntry.objects.filter(
            headword__istartswith=prefix
        )[:8]
        if not entries.exists():
            entries = LexicalEntry.objects.filter(
                romanization__istartswith=prefix
            )[:8]

        results = [
            {
                "id": str(e.id),
                "headword": e.headword,
                "romanization": e.romanization,
                "language": e.language.iso_639_1,
                "entry_type": e.entry_type,
            }
            for e in entries
        ]
        return Response(results, status=status.HTTP_200_OK)


class UserSearchHistoryView(APIView):
    """List or clear authenticated learner's search telemetry."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        history = SearchHistory.objects.filter(user=request.user).order_by("-searched_at")[:50]
        data = [
            {
                "id": str(h.id),
                "query_text": h.query_text,
                "language": h.language.iso_639_1 if h.language else None,
                "result_count": h.result_count,
                "searched_at": h.searched_at,
            }
            for h in history
        ]
        return Response(data, status=status.HTTP_200_OK)

    def delete(self, request):
        SearchHistory.objects.filter(user=request.user).delete()
        return Response(
            {"message": "Search history cleared successfully."},
            status=status.HTTP_200_OK,
        )


class ContentReportCreateView(APIView):
    """Submit community report for inaccurate definitions, translations, or offensive content."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = ContentReportRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"error": "Invalid report submission.", "details": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )

        report = UserReport.objects.create(
            reporter=request.user,
            report_type=serializer.validated_data["report_type"],
            target_entity_type=serializer.validated_data["target_entity_type"],
            target_entity_id=serializer.validated_data["target_entity_id"],
            description=serializer.validated_data["description"],
            status="pending",
        )

        return Response(
            {
                "message": "Content report submitted successfully. Thank you for helping keep Natively accurate.",
                "report_id": str(report.id),
            },
            status=status.HTTP_201_CREATED,
        )


# =============================================================================
# Administrative Oversight & Monitoring APIs
# =============================================================================


class AdminPipelineLogListView(APIView):
    """
    Monitor the automated dictionary and translation pipeline telemetry.
    Shows execution stages, providers, latencies, tokens used, and cost estimates.
    """

    permission_classes = [IsModeratorOrAdmin]

    def get(self, request):
        logs = PipelineExecutionLog.objects.all().select_related(
            "source_language", "target_language"
        )

        # Filters
        stage = request.query_params.get("stage")
        if stage:
            logs = logs.filter(pipeline_stage=stage)

        status_param = request.query_params.get("status")
        if status_param:
            logs = logs.filter(status=status_param)

        provider = request.query_params.get("provider")
        if provider:
            logs = logs.filter(provider__icontains=provider)

        search = request.query_params.get("search")
        if search:
            logs = logs.filter(query_text__icontains=search)

        paginator = StandardResultsSetPagination()
        paginated_logs = paginator.paginate_queryset(logs, request)
        serializer = PipelineExecutionLogSerializer(paginated_logs, many=True)
        return paginator.get_paginated_response(serializer.data)


class AdminMissingWordsListView(APIView):
    """
    Inspect words searched by users that had zero initial dictionary results.
    Ordered by search demand.
    """

    permission_classes = [IsModeratorOrAdmin]

    def get(self, request):
        missing = MissingWordLog.objects.all().select_related("language")

        is_resolved = request.query_params.get("is_resolved")
        if is_resolved is not None:
            resolved_bool = is_resolved.lower() in ("true", "1", "yes")
            missing = missing.filter(is_resolved=resolved_bool)

        paginator = StandardResultsSetPagination()
        paginated_missing = paginator.paginate_queryset(missing, request)
        serializer = MissingWordLogSerializer(paginated_missing, many=True)
        return paginator.get_paginated_response(serializer.data)


class AdminTriggerWordIngestionView(APIView):
    """
    1-click admin trigger to execute the automated pipeline on a missing word
    without requiring manual dictionary entry creation.
    """

    permission_classes = [IsAdminUser]

    def post(self, request, missing_id):
        missing_entry = get_object_or_404(MissingWordLog, id=missing_id)
        source_code = missing_entry.language.iso_639_1 if missing_entry.language else None

        # Execute automated pipeline
        result = PipelineOrchestrator.execute_dictionary_pipeline(
            query=missing_entry.queried_term,
            source_lang_code=source_code,
            target_lang_code="en" if source_code == "ne" else "ne",
            user=request.user,
        )

        missing_entry.is_resolved = True
        missing_entry.save(update_fields=["is_resolved", "last_queried_at"])

        return Response(
            {
                "message": f"Automated ingestion pipeline executed for '{missing_entry.queried_term}'.",
                "result": result,
            },
            status=status.HTTP_200_OK,
        )


class AdminLexicalEntryListView(APIView):
    """
    Administrative list of dictionary entries with verification status filtering.
    """

    permission_classes = [IsModeratorOrAdmin]

    def get(self, request):
        entries = LexicalEntry.objects.all().select_related("language").prefetch_related("meanings")

        verification_status = request.query_params.get("verification_status")
        if verification_status:
            entries = entries.filter(verification_status=verification_status)

        source_type = request.query_params.get("source_type")
        if source_type:
            entries = entries.filter(source_type=source_type)

        search = request.query_params.get("search")
        if search:
            entries = entries.filter(headword__icontains=search)

        paginator = StandardResultsSetPagination()
        paginated_entries = paginator.paginate_queryset(entries, request)
        serializer = LexicalEntryAdminSerializer(paginated_entries, many=True)
        return paginator.get_paginated_response(serializer.data)


class AdminVerifyEntryView(APIView):
    """
    1-click verification of AI-generated or pipeline-synthesized entries.
    Marks status as 'expert_verified' and is_verified=True.
    """

    permission_classes = [IsAdminUser]

    def patch(self, request, entry_id):
        entry = get_object_or_404(LexicalEntry, id=entry_id)
        action = request.data.get("action", "verify")  # "verify" or "reject"

        if action == "verify":
            entry.is_verified = True
            entry.verification_status = "expert_verified"
            entry.confidence_score = 1.0
            entry.save(update_fields=["is_verified", "verification_status", "confidence_score", "updated_at"])

            # Also verify translations
            for m in entry.meanings.all():
                m.confidence_score = 1.0
                m.save(update_fields=["confidence_score"])
                m.translations.all().update(is_verified=True, confidence_score=1.0)

            return Response(
                {"message": f"Lexical entry '{entry.headword}' marked as expert-verified."},
                status=status.HTTP_200_OK,
            )
        elif action == "reject":
            entry.verification_status = "unverified"
            entry.is_verified = False
            entry.confidence_score = 0.5
            entry.save(update_fields=["is_verified", "verification_status", "confidence_score", "updated_at"])
            return Response(
                {"message": f"Lexical entry '{entry.headword}' unverified / flagged."},
                status=status.HTTP_200_OK,
            )
        else:
            return Response(
                {"error": "Invalid action. Choose 'verify' or 'reject'."},
                status=status.HTTP_400_BAD_REQUEST,
            )


class AdminReportListView(APIView):
    """List community reports on dictionary content."""

    permission_classes = [IsModeratorOrAdmin]

    def get(self, request):
        reports = UserReport.objects.all().select_related("reporter")

        status_filter = request.query_params.get("status")
        if status_filter:
            reports = reports.filter(status=status_filter)

        report_type = request.query_params.get("report_type")
        if report_type:
            reports = reports.filter(report_type=report_type)

        paginator = StandardResultsSetPagination()
        paginated_reports = paginator.paginate_queryset(reports, request)
        serializer = UserReportDetailSerializer(paginated_reports, many=True)
        return paginator.get_paginated_response(serializer.data)


class AdminReportResolveView(APIView):
    """Resolve or dismiss a community content report."""

    permission_classes = [IsModeratorOrAdmin]

    def patch(self, request, report_id):
        report = get_object_or_404(UserReport, id=report_id)
        new_status = request.data.get("status")
        if new_status not in ["investigating", "resolved", "dismissed"]:
            return Response(
                {"error": "Status must be 'investigating', 'resolved', or 'dismissed'."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        report.status = new_status
        report.reviewed_by = request.user
        if new_status in ["resolved", "dismissed"]:
            report.resolved_at = timezone.now()
        report.save()

        return Response(
            {"message": f"Report {report.id} updated to {new_status}."},
            status=status.HTTP_200_OK,
        )
