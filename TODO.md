# NAAC Automation Project - Pending Tasks Implementation

## 1. PDF Export for Analytics
- [ ] Add /analytics/export/pdf route in app.py using reportlab
- [ ] Generate PDF with charts (using matplotlib or similar) and data summary
- [ ] Add export PDF button to templates/analytics.html
- [ ] Test PDF generation in demo mode

## 2. Email Notifications
- [ ] Configure Flask-Mail in app.py with SMTP settings
- [ ] Add email sending after admissions form submission
- [ ] Add email sending after feedback form submission
- [ ] Test email sending in demo mode (use console logging if no SMTP)

## 3. User Roles & Access Control
- [ ] Extend Firebase Auth with custom claims (admin, staff, viewer)
- [ ] Add role-checking middleware/decorator for admin routes
- [ ] Update admin route to check user roles
- [ ] Add role-based UI elements in templates
- [ ] Test role access in demo mode

## 4. Performance Optimizations
- [ ] Implement Flask-Caching for Firestore queries in app.py
- [ ] Add query limits to Firestore fetches
- [ ] Minify CSS/JS files using cssmin/jsmin
- [ ] Add caching headers for static files
- [ ] Test performance improvements

## 5. Dark Mode Toggle
- [ ] Add CSS variables for light/dark themes in static/css/style.css
- [ ] Add dark mode toggle button to navbar in templates/base.html
- [ ] Implement toggle logic in static/js/main.js with localStorage
- [ ] Ensure all components support dark mode
- [ ] Test dark mode toggle functionality

## 6. Update Dependencies
- [ ] Add reportlab, Flask-Mail, Flask-Caching, cssmin, jsmin to requirements.txt
- [ ] Install new dependencies
- [ ] Update any import statements in app.py

## Testing & Validation
- [ ] Test all features locally in demo mode
- [ ] Ensure responsive design maintained
- [ ] Verify Firebase integration works with new features
- [ ] Check performance improvements
