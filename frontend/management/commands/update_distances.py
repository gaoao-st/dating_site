from django.core.management.base import BaseCommand
from frontend.models import HomeProfile
import re

class Command(BaseCommand):
    help = 'Update HomeProfile distance fields to numeric values'

    def handle(self, *args, **options):
        profiles = HomeProfile.objects.all()
        updated_count = 0

        for profile in profiles:
            # 提取数字部分
            match = re.search(r'\d+\.\d+', str(profile.distance))
            if match:
                numeric_distance = float(match.group())
                profile.distance = numeric_distance
                profile.save()
                updated_count += 1
                self.stdout.write(self.style.SUCCESS(f'Updated {profile.name} distance to {numeric_distance}'))
            else:
                self.stdout.write(self.style.WARNING(f'Could not extract numeric distance for {profile.name}: {profile.distance}'))

        self.stdout.write(self.style.SUCCESS(f'Successfully updated {updated_count} profiles'))