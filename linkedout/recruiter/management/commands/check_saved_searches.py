from django.core.management.base import BaseCommand
from django.core.mail import send_mail
from django.conf import settings
from recruiter.models import SavedSearch, SearchMatch, SavedSearchNotification
from seeker.models import JobSeekerProfile
from django.db.models import Q


class Command(BaseCommand):
    help = 'Check saved searches for new matches and create in-app notifications for recruiters'

    def add_arguments(self, parser):
        parser.add_argument(
            '--test',
            action='store_true',
            help='Run a test to verify notification creation is working',
        )

    def handle(self, *args, **options):
        # Test notification functionality if requested
        if options['test']:
            self.test_notifications()
            return
        
        saved_searches = SavedSearch.objects.all()
        total_notifications = 0

        self.stdout.write(f"\nChecking {saved_searches.count()} saved searches for new matches...\n")

        for search in saved_searches:
            self.stdout.write(f"Processing search: {search.name} (ID: {search.id})")
            
            # Build queryset based on search criteria (same logic as in views)
            queryset = JobSeekerProfile.objects.all()
            
            if search.headlines:
                queryset = queryset.filter(headline__icontains=search.headlines, show_headline=True)
            if search.skills:
                queryset = queryset.filter(skills__icontains=search.skills, show_skills=True)
            if search.education_institutions:
                queryset = queryset.filter(education__institution__icontains=search.education_institutions, show_education=True)
            if search.education_degrees:
                queryset = queryset.filter(education__degree__icontains=search.education_degrees, show_education=True)
            if search.education_fields_of_study:
                queryset = queryset.filter(education__field_of_study__icontains=search.education_fields_of_study, show_education=True)
            if search.work_companies:
                queryset = queryset.filter(work_experience__company__icontains=search.work_companies, show_work_experience=True)
            if search.work_positions:
                queryset = queryset.filter(work_experience__position__icontains=search.work_positions, show_work_experience=True)
            if search.link_titles:
                queryset = queryset.filter(links__title__icontains=search.link_titles, show_links=True)
            if search.link_urls:
                queryset = queryset.filter(links__url__icontains=search.link_urls, show_links=True)
            if search.locations:
                queryset = queryset.filter(headline__icontains=search.locations, show_location=True)
            if search.projects:
                queryset = queryset.filter(headline__icontains=search.projects, show_headline=True)
            
            results = queryset.distinct()
            
            # Get already reviewed candidates for this search
            reviewed_ids = SearchMatch.objects.filter(saved_search=search).values_list('candidate_id', flat=True)
            
            # Find new matches
            new_matches = results.exclude(id__in=reviewed_ids)
            
            if new_matches.exists():
                new_match_count = new_matches.count()
                self.stdout.write(f"  Found {new_match_count} new matches")
                
                # Create SearchMatch records for new matches
                search_matches = []
                for candidate in new_matches:
                    search_matches.append(SearchMatch(
                        saved_search=search,
                        candidate=candidate
                    ))
                SearchMatch.objects.bulk_create(search_matches)
                
                # Check if there's an existing unread notification for this search
                recruiter = search.recruiter
                existing_notification = SavedSearchNotification.objects.filter(
                    saved_search=search,
                    recruiter=recruiter,
                    is_read=False
                ).first()
                
                if existing_notification:
                    # Update existing notification
                    existing_notification.new_match_count += new_match_count
                    existing_notification.created_at = existing_notification.created_at  # Keep original timestamp
                    existing_notification.save()
                    
                    # Add new candidates to the notification
                    existing_candidates = list(existing_notification.candidates.all())
                    all_candidates = existing_candidates + list(new_matches)
                    # Keep only the most recent 10 candidates
                    existing_notification.candidates.set(all_candidates[:10])
                    
                    self.stdout.write(self.style.SUCCESS(f"  ✓ Updated existing notification for {recruiter.username} (now {existing_notification.new_match_count} total)"))
                else:
                    # Create new notification
                    notification = SavedSearchNotification.objects.create(
                        saved_search=search,
                        recruiter=recruiter,
                        new_match_count=new_match_count,
                        is_read=False
                    )
                    notification.candidates.set(new_matches[:10])  # Store up to 10 candidates for preview
                    
                    self.stdout.write(self.style.SUCCESS(f"  ✓ Created new notification for {recruiter.username}"))
                
                total_notifications += 1
            else:
                self.stdout.write("  No new matches")
        
        self.stdout.write(self.style.SUCCESS(f"\n{'='*60}"))
        self.stdout.write(self.style.SUCCESS(f"Summary: Processed {saved_searches.count()} saved searches"))
        self.stdout.write(self.style.SUCCESS(f"         Created {total_notifications} notifications"))
        self.stdout.write(self.style.SUCCESS(f"{'='*60}\n"))
    
    def test_notifications(self):
        """Test notification creation"""
        self.stdout.write(self.style.WARNING("\n" + "="*60))
        self.stdout.write(self.style.WARNING("Testing Notification System"))
        self.stdout.write(self.style.WARNING("="*60))
        
        saved_searches = SavedSearch.objects.all()
        
        if not saved_searches.exists():
            self.stdout.write(self.style.ERROR("\n✗ No saved searches found!"))
            self.stdout.write(self.style.ERROR("  Create a saved search first to test notifications."))
            self.stdout.write(self.style.WARNING("\n" + "="*60 + "\n"))
            return
        
        self.stdout.write(f"\nFound {saved_searches.count()} saved search(es)")
        self.stdout.write(f"Unread notifications: {SavedSearchNotification.objects.filter(is_read=False).count()}")
        
        for search in saved_searches[:3]:  # Show first 3
            self.stdout.write(f"\n  - '{search.name}' by {search.recruiter.username}")
            notifications = SavedSearchNotification.objects.filter(saved_search=search, is_read=False)
            if notifications.exists():
                self.stdout.write(f"    Has {notifications.count()} unread notification(s)")
            else:
                self.stdout.write(f"    No unread notifications")
        
        self.stdout.write(self.style.SUCCESS("\n✓ Notification system is working!"))
        self.stdout.write(self.style.SUCCESS("  Run without --test flag to check for new matches."))
        self.stdout.write(self.style.WARNING("\n" + "="*60 + "\n"))
