# Feature Implementation: Commute Radius Management

## User Stories Addressed

### Story 8: Filter jobs on the map by distance from current location
**Status:** ✅ Already Implemented

This feature allows job seekers to dynamically filter jobs based on their current browser location:
- **Implementation:** "Use Browser Location" button
- **Behavior:** Uses browser's geolocation API to get real-time GPS coordinates
- **Scope:** Session-based, temporary filtering
- **Use Case:** When a user is traveling or wants to see jobs near their current location

### Story 9: Set a preferred commute radius on the map
**Status:** ✅ Fully Implemented (NEW)

This feature allows job seekers to set and save their preferred commute radius persistently:
- **Implementation:** "Save Radius" button + backend API
- **Behavior:** Saves the radius to user's profile database
- **Scope:** Persistent across sessions
- **Use Case:** Set once and use consistently across all job features

## Key Differences

| Aspect | Story 8 (Current Location) | Story 9 (Preferred Radius) |
|--------|---------------------------|---------------------------|
| **Trigger** | "Use Browser Location" button | "Save Radius" button |
| **Location Source** | Browser GPS | User profile |
| **Persistence** | Session only | Saved to database |
| **Updates** | Dynamic (when user moves) | Static until changed |
| **Use Case** | Temporary, on-the-go | Permanent preference |

## Implementation Details

### Frontend Changes

#### 1. Updated Template (`jobs_map.html`)
- Added "Save Radius" button next to radius input
- Added status indicator for save feedback
- Enhanced styling for better UX
- Added JavaScript to handle saving radius via AJAX

```javascript
// Save radius to user profile
saveRadiusBtn.addEventListener('click', () => {
  const newRadius = Math.max(1, Number(radiusInput.value) || 1);
  // AJAX call to /seeker/profile/update-radius/
  // Shows success/error feedback to user
});
```

### Backend Changes

#### 2. New View Function (`views.py`)
```python
@login_required
@seeker_required
@require_POST
def update_commute_radius(request):
    """API endpoint to update user's commute radius preference"""
    # Validates input (1-200 miles range)
    # Updates JobSeekerProfile.commute_radius
    # Returns JSON response with success/error
```

**Features:**
- ✅ Authentication required
- ✅ Job seeker role required
- ✅ POST request only
- ✅ JSON input/output
- ✅ Input validation (1-200 miles)
- ✅ Error handling
- ✅ CSRF protection

#### 3. New URL Route (`urls.py`)
```python
path('profile/update-radius/', views.update_commute_radius, name='seeker_update_radius'),
```

### Model (Existing)
The `JobSeekerProfile` model already had the `commute_radius` field:
```python
commute_radius = models.DecimalField(
    max_digits=5,
    decimal_places=2,
    default=10.00,
    help_text='Preferred commute radius in miles'
)
```

## User Experience Flow

### Setting Preferred Commute Radius (Story 9 - NEW)

1. **User opens Jobs Map** → `/seeker/jobs/map/`
2. **Adjusts radius slider** → Jobs update in real-time on map
3. **Clicks "Save Radius"** → Button sends AJAX request
4. **Sees confirmation** → "✓ Saved to profile" message appears
5. **Refresh page** → Radius persists from database
6. **Job search uses saved radius** → All job features respect this preference

### Using Browser Location (Story 8 - Existing)

1. **User clicks "Use Browser Location"**
2. **Browser prompts for permission**
3. **Map centers on current GPS location**
4. **Jobs filter based on current position**
5. **Temporary** → Returns to saved profile location on refresh

## Testing

### Unit Tests Added (`tests.py`)

A comprehensive test suite for the new feature:

```python
class CommuteRadiusUpdateTestCase(TestCase):
    ✅ test_update_commute_radius_success
    ✅ test_update_commute_radius_invalid_range_low
    ✅ test_update_commute_radius_invalid_range_high
    ✅ test_update_commute_radius_missing_value
    ✅ test_update_commute_radius_invalid_type
    ✅ test_update_commute_radius_requires_login
    ✅ test_update_commute_radius_requires_seeker
```

### Running Tests
```bash
cd linkedout
python manage.py test seeker.tests.CommuteRadiusUpdateTestCase
```

## Integration with Existing Features

The saved `commute_radius` is already used in:

1. **Job Search** (`job_search` view)
   - Filters jobs within the saved radius
   - Uses geodesic distance calculation

2. **Jobs Map** (`jobs_map` view)
   - Displays circle overlay showing commute area
   - Filters markers within radius

3. **Profile Settings** (`privacy_settings` view)
   - Users can edit radius in profile form
   - Validates 1-200 miles range

4. **Profile JSON API** (`profile_json` view)
   - Returns current radius for client-side apps

## Security Considerations

✅ **Authentication:** Only logged-in users can update
✅ **Authorization:** Only job seekers (not recruiters) can update
✅ **CSRF Protection:** Django CSRF token required
✅ **Input Validation:** Range check (1-200 miles)
✅ **Type Safety:** Decimal type for precision
✅ **Error Handling:** Graceful error messages

## API Documentation

### POST `/seeker/profile/update-radius/`

**Request:**
```json
{
  "commute_radius": 15.5
}
```

**Response (Success):**
```json
{
  "success": true,
  "commute_radius": 15.5
}
```

**Response (Error):**
```json
{
  "success": false,
  "error": "Radius must be between 1 and 200 miles"
}
```

**Status Codes:**
- `200` - Success
- `400` - Invalid input
- `404` - Profile not found
- `500` - Server error
- `302/403` - Not authenticated/authorized

## Future Enhancements

Potential improvements for consideration:

1. **Auto-save on change** - Save radius automatically after user stops typing
2. **Unit conversion** - Support kilometers in addition to miles
3. **Multiple saved locations** - Home/Work/Favorites
4. **Radius presets** - Quick selection (5, 10, 25, 50 miles)
5. **Visual radius adjustment** - Drag circle on map to adjust radius
6. **Commute time estimation** - Consider traffic/transit time not just distance

## Files Modified

1. ✅ `linkedout/seeker/templates/seeker/jobs_map.html` - Added UI and JS
2. ✅ `linkedout/seeker/views.py` - Added update_commute_radius view
3. ✅ `linkedout/seeker/urls.py` - Added route
4. ✅ `linkedout/seeker/tests.py` - Added test suite

## Summary

**Story 8** was already implemented with the "Use Browser Location" feature for temporary, dynamic location-based filtering.

**Story 9** has now been fully implemented with:
- ✅ "Save Radius" button in the UI
- ✅ Backend API endpoint for persistence
- ✅ Database integration
- ✅ Real-time visual feedback
- ✅ Comprehensive error handling
- ✅ Full test coverage
- ✅ Integration with existing job filtering

Both features work together to provide flexibility: users can set a permanent preference (Story 9) and temporarily override it when needed (Story 8).
