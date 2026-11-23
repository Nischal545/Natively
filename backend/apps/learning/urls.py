from django.urls import path
from .views import (
    VocabularyCollectionListCreateView,
    VocabularyCollectionDetailView,
    CollectionItemCreateView,
    CollectionItemDeleteView,
    FavoritesToggleView,
    LearningOverviewStatsView,
    LearningReviewDueView,
    LearningReviewSubmitView,
)

urlpatterns = [
    # Collections
    path("learning/collections/", VocabularyCollectionListCreateView.as_view(), name="collections_list_create"),
    path("learning/collections/<uuid:collection_id>/", VocabularyCollectionDetailView.as_view(), name="collection_detail"),
    path("learning/collections/<uuid:collection_id>/items/", CollectionItemCreateView.as_view(), name="collection_item_create"),
    path("learning/collections/<uuid:collection_id>/items/<uuid:item_id>/", CollectionItemDeleteView.as_view(), name="collection_item_delete"),
    # Favorites (Saved Words)
    path("learning/favorites/", FavoritesToggleView.as_view(), name="favorites_toggle"),
    # Learning Stats & Spaced Repetition Review
    path("learning/stats/", LearningOverviewStatsView.as_view(), name="learning_stats"),
    path("learning/review/due/", LearningReviewDueView.as_view(), name="learning_review_due"),
    path("learning/review/<uuid:progress_id>/", LearningReviewSubmitView.as_view(), name="learning_review_submit"),
]
