# NAAC Criterion 4 Automation Website

A full-stack college website showcasing automation in NAAC Criterion 4 using Flask and Firebase.

## Features

- Home page with overview of automation in Criterion 4
- About page explaining NAAC Criterion 4
- Placement results with dynamic data and charts
- Student admission details form and display
- Automation modules showcase
- Gallery of automated systems
- Report download (PDF)
- Login system with Firebase Authentication
- Feedback form
- Contact page with Google Maps

## Tech Stack

- Backend: Python Flask
- Database: Firebase Firestore
- Authentication: Firebase Auth
- Storage: Firebase Storage
- Frontend: HTML, CSS, Bootstrap, JavaScript, Chart.js

## Setup Instructions

1. Clone the repository:
   ```
   git clone <repository-url>
   cd naac-proj
   ```

2. Create a virtual environment:
   ```
   python -m venv venv
   venv\Scripts\activate  # On Windows
   ```

3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

4. Set up Firebase:
   - Create a Firebase project at https://console.firebase.google.com/
   - Enable Firestore, Authentication, and Storage
   - Download the service account key JSON file and rename it to `serviceAccountKey.json`
   - Place the `serviceAccountKey.json` file in the project root directory
   - Update the storage bucket name in `firebase_config.py` (replace 'your-project-id.appspot.com' with your actual Firebase project ID)
   - Create Firestore collections: `placements`, `admissions`, `feedback`
   - Create Storage folders: `gallery/` for images, upload `naac_report.pdf` for the report

5. Configure Firebase Storage:
   - Create folders: `gallery/` for images, `reports/` for PDFs
   - Upload sample images and the NAAC report PDF

6. Set up Production Features (Optional but Recommended):
   - **Sentry for Error Tracking**: Sign up at https://sentry.io/, create a new project, and get your DSN. Set the `SENTRY_DSN` environment variable or update it in `config.py`.
   - **Security Headers**: Flask-Talisman is configured to add security headers and force HTTPS in production.
   - **Performance Monitoring**: Flask-Profiler is enabled to monitor request performance. Access it at `/flask-profiler/` (requires authentication in production).

7. Run the application:
   ```
   python app.py
   ```

8. Open your browser and go to `http://localhost:5000`

## Project Structure

```
naac-proj/
├── app.py                 # Main Flask application
├── firebase_config.py     # Firebase initialization
├── requirements.txt       # Python dependencies
├── README.md              # This file
├── templates/             # HTML templates
│   ├── base.html
│   ├── home.html
│   ├── about.html
│   ├── placement.html
│   ├── admissions.html
│   ├── automation.html
│   ├── gallery.html
│   ├── report.html
│   ├── login.html
│   ├── feedback.html
│   └── contact.html
└── static/                # CSS, JS, images
    ├── css/
    ├── js/
    └── img/
```

## Deployment

- For Firebase Hosting: Use `firebase deploy`
- For Render/other platforms: Follow their Flask deployment guides

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is licensed under the MIT License.
