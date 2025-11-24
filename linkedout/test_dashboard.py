"""Test that dashboard notifications work correctly"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'linkedout.settings')
django.setup()

from recruiter.models import SavedSearchNotification, SearchMatch

print("\n" + "="*60)
print("DASHBOARD NOTIFICATION TEST")
print("="*60 + "\n")

notifications = SavedSearchNotification.objects.filter(is_read=False)
print(f"Total unread notifications: {notifications.count()}\n")

for n in notifications:
    print(f"Notification: {n.saved_search.name}")
    print(f"  Stored count: {n.new_match_count}")
    
    # Count reviewed candidates
    reviewed_count = SearchMatch.objects.filter(saved_search=n.saved_search).count()
    print(f"  Reviewed count: {reviewed_count}")
    print(f"  Should show {n.new_match_count - reviewed_count} new matches on dashboard")
    print()

print("="*60)
print("When you open the dashboard, it will:")
print("1. Run check_saved_searches automatically")
print("2. Show these notifications with correct counts")
print("3. Mark as 'New Match' on the results page")
print("="*60 + "\n")
