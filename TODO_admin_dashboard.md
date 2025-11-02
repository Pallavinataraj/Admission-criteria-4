# TODO: Add Admin Dashboard

## Overview
Implement a secure Admin Dashboard at /admin with Firebase Authentication for login. Admins can manage placement data, admissions, upload gallery images/reports, and view feedback using Firestore and Storage.

## Steps
- [x] Fix login system: Implement client-side Firebase Auth for secure login.
- [x] Update base.html: Add Firebase JS SDK and config.
- [x] Update login.html: Add JS for sign-in, redirect to admin on success.
- [x] Update admin.html: Add forms for managing placements, admissions, uploads, and feedback view.
- [x] Update main.js: Add Firebase config, auth state observer, CRUD functions for admin actions.
- [x] Update app.py: Remove incorrect login logic, protect /admin with client-side auth check.
- [x] Update firebase_config.py: Add get_firebase_config function.
- [ ] Test: Login, access admin, perform CRUD operations, uploads.
