# FitFinder 🏋️ - Sports Facility Locator App

A modern, responsive web application designed to help fitness enthusiasts locate public parks, stadiums, and sports complexes. FitFinder provides a centralized, real-time database of available exercise locations with an interactive map-based discovery system.

## Features

✨ **Core Features:**
- 🗺️ **Interactive Map Dashboard** - Real-time map display of sports facilities with Leaflet.js
- 🔍 **Smart Search & Filter** - Find facilities by name, city, or proximity
- 📍 **Geolocation Support** - Discover nearby facilities based on your current location
- ❤️ **Favorites System** - Save and manage your favorite locations
- ⭐ **Reviews & Ratings** - Rate facilities and read community feedback
- 🏢 **Facility Details** - Comprehensive information including amenities, facilities, and operating hours
- 📱 **Mobile-Responsive Design** - Optimized for mobile, tablet, and desktop browsers
- 🎨 **Sporty-Modern UI** - Emerald Green & Slate Navy color scheme with smooth animations

## Tech Stack

**Backend:**
- FastAPI (Python web framework)
- SQLAlchemy (ORM)
- MySQL Database
- PyMySQL (MySQL driver)

**Frontend:**
- HTML5
- CSS3 (Custom Responsive Design)
- Vanilla JavaScript
- Leaflet.js (Open-source mapping library)

## Project Structure

```
MOBILEAPP_API/
├── fitfinder_api.py          # FastAPI application with all endpoints
├── fitfinder_models.py       # SQLAlchemy ORM models
├── fitfinder_schemas.py      # Pydantic request/response schemas
├── index.html                # Frontend UI
├── styles.css                # Responsive styling with Sporty-Modern design
├── script.js                 # Frontend JavaScript logic
├── seed_data.py              # Sample data generator
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

## Installation & Setup

### 1. Prerequisites
- Python 3.8+
- MySQL Server (running on 192.168.100.253:3306 with credentials: root/P@ssword)
- Virtual Environment (recommended)

### 2. Install Dependencies

```bash
cd MOBILEAPP_API
pip install -r requirements.txt
```

### 3. Database Setup

The application will automatically create all required tables when you first run it. Make sure your MySQL server is running with the following credentials:
- **Host:** 192.168.100.253
- **Port:** 3306
- **Username:** root
- **Password:** P@ssword
- **Database:** fitfinder (will be created automatically)

### 4. Run the Backend API

```bash
python fitfinder_api.py
```

The API will start at `http://127.0.0.1:8000`

**API Documentation:** Visit `http://127.0.0.1:8000/docs` (Swagger UI)

### 5. Serve the Frontend

Option A - Using Python's built-in server:
```bash
python -m http.server 8080
```

Option B - Using Node.js http-server:
```bash
npx http-server
```

Option C - Using a simple Express server:
```bash
npm install express
# Create server.js and run with node server.js
```

Then open your browser to `http://localhost:8080`

## Database Schema

### Users Table
- `id` (PK)
- `username` (unique)
- `email` (unique)
- `password`
- `full_name`
- `created_at`, `updated_at`
- `is_active`

### Locations Table
- `id` (PK)
- `name`, `description`
- `latitude`, `longitude`
- `address`, `city`
- `opening_time`, `closing_time`
- `phone`, `email`, `website`
- `image_url`
- `rating` (average from reviews)
- `created_at`, `updated_at`
- `is_active`

### Facilities Table
- `id` (PK)
- `location_id` (FK)
- `name`, `description`
- `available_count`
- `is_available`
- `created_at`

### Amenities Table
- `id` (PK)
- `name` (unique)
- `icon` (emoji)
- `description`

### Reviews Table
- `id` (PK)
- `location_id` (FK)
- `user_id` (FK)
- `rating` (1-5)
- `comment`
- `created_at`, `updated_at`

### User Favorites Table
- `user_id` (FK, PK)
- `location_id` (FK, PK)
- `created_at`

## API Endpoints

### Locations
- `GET /api/locations` - Get all locations
- `GET /api/locations/{id}` - Get location details
- `POST /api/locations` - Create location (admin)
- `PUT /api/locations/{id}` - Update location (admin)
- `DELETE /api/locations/{id}` - Delete location (admin)
- `GET /api/locations/search/nearby` - Search nearby locations

### Facilities
- `GET /api/locations/{id}/facilities` - Get facilities for location
- `POST /api/facilities` - Add facility
- `PUT /api/facilities/{id}` - Update facility
- `DELETE /api/facilities/{id}` - Delete facility

### Amenities
- `GET /api/amenities` - Get all amenity types
- `POST /api/amenities` - Create amenity
- `POST /api/locations/{id}/amenities/{amenity_id}` - Add amenity to location
- `DELETE /api/locations/{id}/amenities/{amenity_id}` - Remove amenity

### Reviews
- `GET /api/locations/{id}/reviews` - Get location reviews
- `POST /api/reviews` - Create review
- `PUT /api/reviews/{id}` - Update review
- `DELETE /api/reviews/{id}` - Delete review

### Users
- `POST /api/users/register` - Register new user
- `POST /api/users/login` - User login
- `GET /api/users/{id}` - Get user profile
- `POST /api/users/{id}/favorites/{location_id}` - Add favorite
- `DELETE /api/users/{id}/favorites/{location_id}` - Remove favorite

### Health
- `GET /api/health` - API health check
- `GET /` - API root information

## Sample Data

To populate the database with sample data, run:

```bash
python seed_data.py
```

This will create:
- Sample users
- Multiple sports facilities across different cities
- Various amenities and facilities
- Sample reviews and ratings

## User Workflows

### 1. Authentication
- User registers or logs in via the login screen
- Credentials are validated against the database
- Session is stored in browser localStorage

### 2. Discovery
- Main dashboard displays an interactive map
- Sticky search bar at the top for quick searches
- Map automatically centers on user's location (with geolocation permission)
- Facilities are displayed as pins on the map

### 3. Search & Filter
- Type in search bar to find facilities by name, city, or address
- Map updates in real-time showing matching results
- Nearby search with customizable radius (default 10km)

### 4. Location Details
- Click any pin or search result to view detailed information
- Hero image showcases the facility
- Quick info: address, hours, contact
- Visual amenity badges (🏃‍♂️, 🏊‍♂️, ⛹️, etc.)
- List of available facilities and their status
- Community reviews with ratings
- "Get Directions" button opens Google Maps

### 5. User Engagement
- Add locations to favorites (stored in database)
- Submit reviews with 1-5 star ratings
- View user profile
- Access favorites from header button

## Design System

### Color Palette
- **Primary (Emerald Green):** `#1e7873`
- **Primary Dark:** `#155e5a`
- **Primary Light:** `#2a9e99`
- **Secondary (Slate Navy):** `#2c3e50`
- **Accent (Energetic Gold):** `#f39c12`

### UI Components
- Card-based layout with rounded corners
- Soft shadows for depth
- Smooth animations and transitions
- Fixed-bottom action buttons for mobile thumb access
- Sticky search bar that follows scroll

### Responsive Breakpoints
- Mobile: < 480px
- Tablet: 480px - 768px
- Desktop: > 768px

## Development Guidelines

### Adding New Endpoints

1. **Define the Pydantic schema** in `fitfinder_schemas.py`
2. **Create/Update the SQLAlchemy model** in `fitfinder_models.py`
3. **Implement the endpoint** in `fitfinder_api.py`
4. **Add frontend functionality** in `script.js`

### Frontend Development

1. HTML structure in `index.html`
2. Styling in `styles.css` (follow CSS variables)
3. Functionality in `script.js`
4. Use the `API_BASE_URL` for all API calls

## Troubleshooting

### Database Connection Error
- Verify MySQL is running on 192.168.100.253:3306
- Check credentials: root/P@ssword
- Ensure the `fitfinder` database is created

### CORS Issues
- Backend has CORS enabled for all origins ("*")
- If issues persist, check frontend and backend URLs match

### Map not Loading
- Verify Leaflet.js CDN is accessible
- Check browser console for errors
- Ensure OpenStreetMap tiles can be accessed

### Geolocation Not Working
- Only works on HTTPS (except localhost)
- User must grant permission
- Browser must support Geolocation API

## Future Enhancements

- 🔐 JWT authentication tokens
- 📱 Native mobile app (React Native/Flutter)
- 📧 Email notifications for new reviews
- 🗓️ Booking system for facilities
- 📊 Admin dashboard with analytics
- 🌐 Multi-language support
- 🎯 Advanced filters (price range, facility type, etc.)
- 👥 Social features (follow users, friend lists)
- 📸 Photo uploads for facilities
- 🏆 Leaderboards and achievements

## License

MIT License - Feel free to use this project for personal or commercial purposes.

## Support

For issues or feature requests, please refer to the project documentation or create an issue in the repository.

---

**Happy Finding! 🏋️‍♂️🏃‍♀️⛹️‍♂️**
