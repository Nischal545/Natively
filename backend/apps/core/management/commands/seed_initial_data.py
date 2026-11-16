from django.core.management.base import BaseCommand
from apps.core.models import SystemSetting
from apps.dictionary.models import Language, PartOfSpeech
from apps.advertisements.models import AdPlacement


class Command(BaseCommand):
    help = "Seeds initial database records: system settings, languages, parts of speech, and ad placements."

    def handle(self, *args, **options):
        self.stdout.write("Seeding initial Natively platform data...")

        # 1. System Setting: Advertising Contact Email
        setting, created = SystemSetting.objects.get_or_create(
            key="ADVERTISING_CONTACT_EMAIL",
            defaults={
                "value": "example@gmail.com",
                "data_type": "string",
                "is_public": True,
                "description": "Public contact email address for advertising inquiries.",
            },
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f"Created SystemSetting: {setting.key} = {setting.value}"))
        else:
            self.stdout.write(f"SystemSetting already exists: {setting.key} = {setting.value}")

        # 2. Languages: Nepali and English
        languages_data = [
            {
                "iso_639_1": "ne",
                "iso_639_3": "nep",
                "name": "Nepali",
                "native_name": "नेपाली",
                "script_code": "Deva",
                "script_direction": "ltr",
            },
            {
                "iso_639_1": "en",
                "iso_639_3": "eng",
                "name": "English",
                "native_name": "English",
                "script_code": "Latn",
                "script_direction": "ltr",
            },
        ]
        for lang_info in languages_data:
            lang, created = Language.objects.get_or_create(
                iso_639_1=lang_info["iso_639_1"],
                defaults=lang_info,
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"Created Language: {lang.name} [{lang.iso_639_1}]"))

        # 3. Parts of Speech
        pos_data = [
            ("noun", "Noun", "Person, place, thing, or concept"),
            ("verb", "Verb", "Action, occurrence, or state of being"),
            ("adj", "Adjective", "Modifies or describes a noun"),
            ("adv", "Adverb", "Modifies a verb, adjective, or other adverb"),
            ("pron", "Pronoun", "Substitutes for a noun"),
            ("prep", "Preposition", "Expresses spatial or temporal relations"),
            ("conj", "Conjunction", "Connects clauses or sentences"),
            ("interj", "Interjection", "Exclamation or greeting"),
        ]
        for code, name, desc in pos_data:
            pos, created = PartOfSpeech.objects.get_or_create(
                code=code, defaults={"name": name, "description": desc}
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"Created PartOfSpeech: {pos.code}"))

        # 4. Ad Placements
        placements_data = [
            ("web_search_top", "Web Search Top Banner", "web", "image", 15),
            ("web_dict_footer", "Web Dictionary Footer Banner", "web", "image", 15),
            ("web_sidebar_editorial", "Web Sidebar Editorial Banner", "web", "image", 20),
            ("mobile_banner", "Mobile App Search Banner", "mobile", "image", 10),
            ("mobile_interstitial", "Mobile Interstitial Display", "mobile", "video", 30),
        ]
        for pid, pname, platform, fmt, duration in placements_data:
            placement, created = AdPlacement.objects.get_or_create(
                id=pid,
                defaults={
                    "name": pname,
                    "platform": platform,
                    "supported_format": fmt,
                    "max_playback_duration_seconds": duration,
                },
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"Created AdPlacement: {placement.id}"))

        self.stdout.write(self.style.SUCCESS("Database seeding completed successfully!"))
