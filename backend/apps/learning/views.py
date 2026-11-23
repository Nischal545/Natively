from rest_framework import status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.utils import timezone
from apps.learning.models import VocabularyCollection, CollectionItem, LearningProgress
from apps.dictionary.models import LexicalEntry, Language
from .serializers import (
    VocabularyCollectionSerializer,
    VocabularyCollectionDetailSerializer,
    CollectionItemSerializer,
    LearningProgressSerializer,
    ReviewSubmissionSerializer,
)


def _get_or_create_default_favorites_collection(user) -> VocabularyCollection:
    """Helper to ensure every user has a default 'Favorites' collection."""
    source_lang = Language.objects.filter(iso_639_1="ne").first() or Language.objects.first()
    target_lang = Language.objects.filter(iso_639_1="en").first() or Language.objects.last()

    collection, _ = VocabularyCollection.objects.get_or_create(
        user=user,
        title="Saved Words",
        defaults={
            "description": "Your default favorites and saved vocabulary.",
            "source_language": source_lang,
            "target_language": target_lang,
            "is_public": False,
        },
    )
    return collection


class VocabularyCollectionListCreateView(APIView):
    """List user's vocabulary decks or create a new collection."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        collections = VocabularyCollection.objects.filter(user=request.user).order_by("-created_at")
        serializer = VocabularyCollectionSerializer(collections, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        title = request.data.get("title", "").strip()
        description = request.data.get("description", "").strip()
        source_code = request.data.get("source_language", "ne")
        target_code = request.data.get("target_language", "en")

        if not title:
            return Response({"error": "Collection title is required."}, status=status.HTTP_400_BAD_REQUEST)

        source_lang = Language.objects.filter(iso_639_1=source_code).first() or Language.objects.first()
        target_lang = Language.objects.filter(iso_639_1=target_code).first() or Language.objects.last()

        collection = VocabularyCollection.objects.create(
            user=request.user,
            title=title,
            description=description,
            source_language=source_lang,
            target_language=target_lang,
            is_public=bool(request.data.get("is_public", False)),
        )
        serializer = VocabularyCollectionSerializer(collection)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class VocabularyCollectionDetailView(APIView):
    """Retrieve, update, or delete a vocabulary collection."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, collection_id):
        collection = get_object_or_404(VocabularyCollection, id=collection_id, user=request.user)
        serializer = VocabularyCollectionDetailSerializer(collection)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request, collection_id):
        collection = get_object_or_404(VocabularyCollection, id=collection_id, user=request.user)
        if "title" in request.data:
            collection.title = request.data["title"].strip()
        if "description" in request.data:
            collection.description = request.data["description"].strip()
        if "is_public" in request.data:
            collection.is_public = bool(request.data["is_public"])
        collection.save()
        serializer = VocabularyCollectionSerializer(collection)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def delete(self, request, collection_id):
        collection = get_object_or_404(VocabularyCollection, id=collection_id, user=request.user)
        collection.delete()
        return Response({"message": "Collection deleted successfully."}, status=status.HTTP_200_OK)


class CollectionItemCreateView(APIView):
    """Add a word to a vocabulary collection and initialize learning progress."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, collection_id):
        collection = get_object_or_404(VocabularyCollection, id=collection_id, user=request.user)
        entry_id = request.data.get("lexical_entry_id")
        note = request.data.get("user_custom_note", "")

        entry = get_object_or_404(LexicalEntry, id=entry_id)

        item, created = CollectionItem.objects.get_or_create(
            collection=collection,
            lexical_entry=entry,
            defaults={"user_custom_note": note},
        )
        if not created and note:
            item.user_custom_note = note
            item.save(update_fields=["user_custom_note"])

        # Also initialize SM-2 LearningProgress record if not present
        LearningProgress.objects.get_or_create(
            user=request.user,
            lexical_entry=entry,
        )

        serializer = CollectionItemSerializer(item)
        return Response(serializer.data, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


class CollectionItemDeleteView(APIView):
    """Remove a word from a vocabulary collection."""

    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, collection_id, item_id):
        item = get_object_or_404(CollectionItem, id=item_id, collection__id=collection_id, collection__user=request.user)
        item.delete()
        return Response({"message": "Word removed from collection."}, status=status.HTTP_200_OK)


class FavoritesToggleView(APIView):
    """
    List user favorites or toggle saving/unsaving a word in the default 'Saved Words' collection.
    """

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        fav_col = _get_or_create_default_favorites_collection(request.user)
        items = fav_col.items.all().select_related("lexical_entry", "lexical_entry__language").prefetch_related("lexical_entry__meanings__translations")
        serializer = CollectionItemSerializer(items, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        entry_id = request.data.get("lexical_entry_id")
        if not entry_id:
            return Response({"error": "lexical_entry_id is required."}, status=status.HTTP_400_BAD_REQUEST)

        entry = get_object_or_404(LexicalEntry, id=entry_id)
        fav_col = _get_or_create_default_favorites_collection(request.user)

        existing = CollectionItem.objects.filter(collection=fav_col, lexical_entry=entry).first()
        if existing:
            existing.delete()
            is_saved = False
            msg = f"'{entry.headword}' removed from saved words."
        else:
            CollectionItem.objects.create(collection=fav_col, lexical_entry=entry)
            LearningProgress.objects.get_or_create(user=request.user, lexical_entry=entry)
            is_saved = True
            msg = f"'{entry.headword}' saved to your favorites."

        return Response({"is_saved": is_saved, "message": msg}, status=status.HTTP_200_OK)


class LearningOverviewStatsView(APIView):
    """Returns overview statistics of learner's saved words and review progress."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        total_collections = VocabularyCollection.objects.filter(user=request.user).count()
        total_saved_words = CollectionItem.objects.filter(collection__user=request.user).values("lexical_entry_id").distinct().count()
        cards_due_today = LearningProgress.objects.filter(user=request.user, next_review_date__lte=timezone.now().date()).count()
        total_reviews_done = sum(LearningProgress.objects.filter(user=request.user).values_list("total_reviews", flat=True) or [0])

        return Response(
            {
                "total_collections": total_collections,
                "total_saved_words": total_saved_words,
                "cards_due_today": cards_due_today,
                "total_reviews_done": total_reviews_done,
            },
            status=status.HTTP_200_OK,
        )


class LearningReviewDueView(APIView):
    """Retrieve cards due for SM-2 spaced repetition review."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        today = timezone.now().date()
        due_cards = LearningProgress.objects.filter(user=request.user, next_review_date__lte=today).select_related(
            "lexical_entry", "lexical_entry__language"
        ).prefetch_related("lexical_entry__meanings__translations")[:30]

        serializer = LearningProgressSerializer(due_cards, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class LearningReviewSubmitView(APIView):
    """Submit recall grade (0-5) for an SM-2 spaced repetition review."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, progress_id):
        progress = get_object_or_404(LearningProgress, id=progress_id, user=request.user)
        serializer = ReviewSubmissionSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        grade = serializer.validated_data["grade"]
        progress.process_review(grade)

        return Response(
            {
                "message": f"Review recorded (grade {grade}). Next review scheduled in {progress.sm2_interval_days} day(s).",
                "next_review_date": progress.next_review_date,
                "repetition": progress.sm2_repetition,
                "interval_days": progress.sm2_interval_days,
            },
            status=status.HTTP_200_OK,
        )
