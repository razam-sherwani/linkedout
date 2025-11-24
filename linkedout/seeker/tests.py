from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from .models import JobSeekerProfile, Education, WorkExperience, ProfileLink
import json
from decimal import Decimal

User = get_user_model()


class PrivacySettingsTestCase(TestCase):
    def setUp(self):
        """Set up test data"""
        # Create a job seeker user
        self.seeker_user = User.objects.create_user(
            username='testseeker',
            email='seeker@test.com',
            password='testpass123',
            user_type='JOB_SEEKER'
        )
        
        # Create a recruiter user
        self.recruiter_user = User.objects.create_user(
            username='testrecruiter',
            email='recruiter@test.com',
            password='testpass123',
            user_type='RECRUITER'
        )
        
        # Create job seeker profile
        self.profile = JobSeekerProfile.objects.create(
            user=self.seeker_user,
            headline='Test Software Engineer',
            skills='Python, Django, JavaScript',
            location_address='San Francisco, CA'
        )
        
        # Add education
        Education.objects.create(
            profile=self.profile,
            institution='Test University',
            degree='Bachelor of Science',
            field_of_study='Computer Science',
            start_date='2015-09-01',
            end_date='2019-06-01'
        )
        
        # Add work experience
        WorkExperience.objects.create(
            profile=self.profile,
            company='Test Company',
            position='Software Developer',
            start_date='2019-07-01',
            is_current=True
        )
        
        # Add profile link
        ProfileLink.objects.create(
            profile=self.profile,
            link_type='github',
            url='https://github.com/testuser'
        )
        
        self.client = Client()
    
    def test_default_privacy_settings(self):
        """Test that all privacy settings default to True"""
        self.assertTrue(self.profile.show_headline)
        self.assertTrue(self.profile.show_skills)
        self.assertTrue(self.profile.show_education)
        self.assertTrue(self.profile.show_work_experience)
        self.assertTrue(self.profile.show_links)
        self.assertTrue(self.profile.show_location)
        self.assertTrue(self.profile.show_contact_info)
    
    def test_privacy_settings_page_access(self):
        """Test that job seekers can access privacy settings page"""
        self.client.login(username='testseeker', password='testpass123')
        response = self.client.get(reverse('seeker_privacy_settings'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'seeker/privacy_settings.html')
    
    def test_privacy_settings_update(self):
        """Test updating privacy settings"""
        self.client.login(username='testseeker', password='testpass123')
        
        # Update privacy settings - hide some fields
        response = self.client.post(reverse('seeker_privacy_settings'), {
            'show_headline': False,
            'show_skills': True,
            'show_education': False,
            'show_work_experience': True,
            'show_links': False,
            'show_location': True,
            'show_contact_info': False,
        })
        
        # Refresh profile from database
        self.profile.refresh_from_db()
        
        # Check that settings were updated
        self.assertFalse(self.profile.show_headline)
        self.assertTrue(self.profile.show_skills)
        self.assertFalse(self.profile.show_education)
        self.assertTrue(self.profile.show_work_experience)
        self.assertFalse(self.profile.show_links)
        self.assertTrue(self.profile.show_location)
        self.assertFalse(self.profile.show_contact_info)
    
    def test_public_profile_respects_privacy_owner_view(self):
        """Test that profile owner sees all information"""
        self.client.login(username='testseeker', password='testpass123')
        
        # Set some fields to private
        self.profile.show_headline = False
        self.profile.show_skills = False
        self.profile.save()
        
        response = self.client.get(
            reverse('seeker_public_profile', kwargs={'username': 'testseeker'})
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['is_owner'])
        self.assertContains(response, 'Test Software Engineer')
        self.assertContains(response, 'Python, Django, JavaScript')
    
    def test_public_profile_respects_privacy_recruiter_view(self):
        """Test that recruiters only see public information"""
        # Set headline and skills to private
        self.profile.show_headline = False
        self.profile.show_skills = False
        self.profile.save()
        
        # Login as recruiter
        self.client.login(username='testrecruiter', password='testpass123')
        
        response = self.client.get(
            reverse('seeker_public_profile', kwargs={'username': 'testseeker'})
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context['is_owner'])
        self.assertFalse(response.context['show_headline'])
        self.assertFalse(response.context['show_skills'])
        
        # Should show privacy messages
        self.assertContains(response, 'Headline is private')
        self.assertContains(response, 'Skills are private')
    
    def test_candidate_search_respects_privacy(self):
        """Test that candidate search results respect privacy settings"""
        # Set education and work experience to private
        self.profile.show_education = False
        self.profile.show_work_experience = False
        self.profile.save()
        
        # Login as recruiter
        self.client.login(username='testrecruiter', password='testpass123')
        
        response = self.client.get(reverse('candidate_search'))
        self.assertEqual(response.status_code, 200)
    
    def test_candidate_search_hidden_work_experience(self):
        """Test that searching for hidden work experience doesn't return results"""
        # Hide work experience
        self.profile.show_work_experience = False
        self.profile.save()
        
        # Login as recruiter
        self.client.login(username='testrecruiter', password='testpass123')
        
        # Search for the company (which is hidden)
        response = self.client.get(reverse('candidate_search'), {
            'work_companies': 'Test Company'
        })
        
        self.assertEqual(response.status_code, 200)
        
        # The profile should NOT appear in results because work experience is hidden
        results = response.context.get('results', [])
        self.assertNotIn(self.profile, results)
    
    def test_candidate_search_visible_work_experience(self):
        """Test that searching for visible work experience returns results"""
        # Make sure work experience is visible
        self.profile.show_work_experience = True
        self.profile.save()
        
        # Login as recruiter
        self.client.login(username='testrecruiter', password='testpass123')
        
        # Search for the company (which is visible)
        response = self.client.get(reverse('candidate_search'), {
            'work_companies': 'Test Company'
        })
        
        self.assertEqual(response.status_code, 200)
        
        # The profile SHOULD appear in results because work experience is visible
        results = response.context.get('results', [])
        self.assertIn(self.profile, results)
    
    def test_candidate_search_hidden_education(self):
        """Test that searching for hidden education doesn't return results"""
        # Hide education
        self.profile.show_education = False
        self.profile.save()
        
        # Login as recruiter
        self.client.login(username='testrecruiter', password='testpass123')
        
        # Search for the institution (which is hidden)
        response = self.client.get(reverse('candidate_search'), {
            'education_institutions': 'Test University'
        })
        
        self.assertEqual(response.status_code, 200)
        
        # The profile should NOT appear in results because education is hidden
        results = response.context.get('results', [])
        self.assertNotIn(self.profile, results)
    
    def test_candidate_search_hidden_skills(self):
        """Test that searching for hidden skills doesn't return results"""
        # Hide skills
        self.profile.show_skills = False
        self.profile.save()
        
        # Login as recruiter
        self.client.login(username='testrecruiter', password='testpass123')
        
        # Search for skills (which are hidden)
        response = self.client.get(reverse('candidate_search'), {
            'skills': 'Python'
        })
        
        self.assertEqual(response.status_code, 200)
        
        # The profile should NOT appear in results because skills are hidden
        results = response.context.get('results', [])
        self.assertNotIn(self.profile, results)



class JobSeekerProfileModelTestCase(TestCase):
    def test_profile_creation(self):
        """Test creating a job seeker profile"""
        user = User.objects.create_user(
            username='testuser',
            email='test@test.com',
            password='testpass123',
            user_type='JOB_SEEKER'
        )
        
        profile = JobSeekerProfile.objects.create(
            user=user,
            headline='Software Engineer',
            skills='Python, JavaScript'
        )
        
        self.assertEqual(str(profile), "testuser's Profile")
        self.assertTrue(profile.show_headline)
        self.assertTrue(profile.show_skills)
    
    def test_has_location_method(self):
        """Test the has_location method"""
        user = User.objects.create_user(
            username='testuser',
            email='test@test.com',
            password='testpass123',
            user_type='JOB_SEEKER'
        )
        
        profile = JobSeekerProfile.objects.create(user=user)
        
        # Initially no location
        self.assertFalse(profile.has_location())
        
        # Add location
        profile.location_lat = 37.7749
        profile.location_lng = -122.4194
        profile.save()
        
        self.assertTrue(profile.has_location())


class CommuteRadiusUpdateTestCase(TestCase):
    def setUp(self):
        """Set up test data"""
        self.seeker_user = User.objects.create_user(
            username='testseeker',
            email='seeker@test.com',
            password='testpass123',
            user_type='JOB_SEEKER'
        )
        
        self.profile = JobSeekerProfile.objects.create(
            user=self.seeker_user,
            headline='Test Engineer',
            commute_radius=Decimal('25.00')
        )
        
        self.client = Client()
    
    def test_update_commute_radius_success(self):
        """Test successfully updating commute radius"""
        self.client.login(username='testseeker', password='testpass123')
        
        response = self.client.post(
            reverse('seeker_update_radius'),
            data=json.dumps({'commute_radius': 15.5}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertEqual(data['commute_radius'], 15.5)
        
        # Verify database was updated
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.commute_radius, Decimal('15.5'))
    
    def test_update_commute_radius_invalid_range_low(self):
        """Test updating with radius below minimum"""
        self.client.login(username='testseeker', password='testpass123')
        
        response = self.client.post(
            reverse('seeker_update_radius'),
            data=json.dumps({'commute_radius': 0.5}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertFalse(data['success'])
        self.assertIn('between 1 and 200', data['error'])
    
    def test_update_commute_radius_invalid_range_high(self):
        """Test updating with radius above maximum"""
        self.client.login(username='testseeker', password='testpass123')
        
        response = self.client.post(
            reverse('seeker_update_radius'),
            data=json.dumps({'commute_radius': 250}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertFalse(data['success'])
        self.assertIn('between 1 and 200', data['error'])
    
    def test_update_commute_radius_missing_value(self):
        """Test updating without providing commute_radius"""
        self.client.login(username='testseeker', password='testpass123')
        
        response = self.client.post(
            reverse('seeker_update_radius'),
            data=json.dumps({}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertFalse(data['success'])
        self.assertIn('Missing commute_radius', data['error'])
    
    def test_update_commute_radius_invalid_type(self):
        """Test updating with invalid data type"""
        self.client.login(username='testseeker', password='testpass123')
        
        response = self.client.post(
            reverse('seeker_update_radius'),
            data=json.dumps({'commute_radius': 'invalid'}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertFalse(data['success'])
        self.assertIn('Invalid input', data['error'])
    
    def test_update_commute_radius_requires_login(self):
        """Test that endpoint requires authentication"""
        response = self.client.post(
            reverse('seeker_update_radius'),
            data=json.dumps({'commute_radius': 15}),
            content_type='application/json'
        )
        
        # Should redirect to login (302) or return 401/403
        self.assertIn(response.status_code, [302, 401, 403])
    
    def test_update_commute_radius_requires_seeker(self):
        """Test that endpoint requires job seeker role"""
        recruiter = User.objects.create_user(
            username='recruiter',
            email='recruiter@test.com',
            password='testpass123',
            user_type='RECRUITER'
        )
        
        self.client.login(username='recruiter', password='testpass123')
        
        response = self.client.post(
            reverse('seeker_update_radius'),
            data=json.dumps({'commute_radius': 15}),
            content_type='application/json'
        )
        
        # Should be redirected or forbidden
        self.assertIn(response.status_code, [302, 403])
