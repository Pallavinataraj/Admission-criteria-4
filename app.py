import sentry_sdk
from sentry_sdk.integrations.flask import FlaskIntegration
from flask import Flask, render_template, request, redirect, url_for, flash, session, make_response, send_file
from firebase_config import initialize_firebase, get_firestore, get_storage, is_initialized, get_firebase_config
from flask_caching import Cache
from flask_mail import Mail, Message
from flask_talisman import Talisman
from flask_profiler import Profiler
import datetime
import io
import matplotlib.pyplot as plt
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
import os
from config import SENTRY_DSN, SECRET_KEY

app = Flask(__name__)

# Initialize Sentry for error tracking (only if DSN is provided)
if SENTRY_DSN:
    sentry_sdk.init(
        dsn=SENTRY_DSN,
        integrations=[FlaskIntegration()],
        traces_sample_rate=1.0,
        environment="development" if app.config.get('DEBUG') else "production"
    )
app.secret_key = SECRET_KEY

# Configure Flask-Mail
app.config['MAIL_SERVER'] = 'smtp.gmail.com'  # Change to your SMTP server
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME', 'your-email@gmail.com')
app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD', 'your-app-password')
app.config['MAIL_DEFAULT_SENDER'] = os.environ.get('MAIL_DEFAULT_SENDER', 'noreply@college.edu')

mail = Mail(app)

# Configure Flask-Caching
cache = Cache(app, config={'CACHE_TYPE': 'simple'})

# Initialize Firebase (or fall back to demo mode)
initialize_firebase()
db = get_firestore()
bucket = get_storage()

# Initialize Flask-Talisman for security headers and HTTPS redirection
talisman = Talisman(
    app,
    content_security_policy=None,  # Customize CSP as needed
    force_https=True,  # Redirect HTTP to HTTPS in production
    strict_transport_security=True,
    strict_transport_security_max_age=31536000,  # 1 year
    session_cookie_secure=True,
    session_cookie_http_only=True,
    session_cookie_samesite='Lax'
)

# Initialize Flask-Profiler for performance monitoring (only if compatible)
try:
    profiler = Profiler()
    profiler.init_app(app)
except AttributeError:
    print("Flask-Profiler not compatible with this Flask version. Skipping.")

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/placement')
def placement():
    if is_initialized():
        try:
            placements = [doc.to_dict() for doc in db.collection('placements').stream()]
        except Exception as e:
            print("Error fetching placements:", e)
            placements = []
    else:
        placements = [
            {"year": "2020", "total_students": 150, "placed_students": 120, "placement_rate": 80.0, "average_package": 4.5},
            {"year": "2021", "total_students": 160, "placed_students": 140, "placement_rate": 87.5, "average_package": 5.2},
            {"year": "2022", "total_students": 150, "placed_students": 135, "placement_rate": 90.0, "average_package": 6.1},
            {"year": "2023", "total_students": 170, "placed_students": 155, "placement_rate": 91.2, "average_package": 7.2},
        ]
    return render_template('placement.html', placements=placements)

@app.route('/admissions', methods=['GET', 'POST'])
def admissions():
    if request.method == 'POST':
        record = {
            "name": request.form.get('name', ''),
            "department": request.form.get('department', ''),
            "year": request.form.get('year', ''),
            "email": request.form.get('email', ''),
            "timestamp": datetime.datetime.utcnow()
        }
        if is_initialized():
            try:
                db.collection('admissions').add(record)
                # Send confirmation email
                if record['email']:
                    try:
                        msg = Message('Admission Confirmation - NAAC Automation',
                                    recipients=[record['email']])
                        msg.body = f"Dear {record['name']},\n\nThank you for your admission inquiry for {record['department']} in {record['year']}.\n\nWe have received your details and will contact you soon.\n\nBest regards,\nNAAC Automation Team"
                        mail.send(msg)
                        print(f"Confirmation email sent to {record['email']}")
                    except Exception as e:
                        print(f"Error sending email: {e}")
                flash("✅ Admission record saved!", "success")
            except Exception as e:
                print("Error saving admission:", e)
                flash("⚠️ Error saving record to Firebase.", "danger")
        else:
            flash("⚠️ Demo mode: Record not saved.", "info")

    if is_initialized():
        try:
            admissions_data = [doc.to_dict() for doc in db.collection('admissions').stream()]
        except Exception as e:
            print("Error fetching admissions:", e)
            admissions_data = []
    else:
        admissions_data = [
            {"name": "Pallavi K N", "department": "AI", "year": "2023"},
            {"name": "Aarav R", "department": "CSE", "year": "2022"},
        ]
    return render_template('admissions.html', admissions=admissions_data)

@app.route('/automation')
def automation():
    return render_template('automation.html')

@app.route('/gallery')
def gallery():
    if is_initialized():
        try:
            blobs = bucket.list_blobs()
            images = [blob.public_url for blob in blobs if blob.name.lower().endswith(('jpg','png','jpeg','gif'))]
            # If blobs have no public_url available, construct signed URLs (optional)
            if not images:
                images = []
                for blob in bucket.list_blobs():
                    if blob.name.lower().endswith(('jpg','png','jpeg','gif')):
                        try:
                            images.append(blob.generate_signed_url(expiration=3600))
                        except Exception:
                            pass
        except Exception as e:
            print("Error fetching images from storage:", e)
            images = []
    else:
        images = [
            "https://via.placeholder.com/400x300?text=Library+Automation",
            "https://via.placeholder.com/400x300?text=Lab+Automation",
            "https://via.placeholder.com/400x300?text=LMS+System",
        ]
    return render_template('gallery.html', images=images)

@app.route('/report')
def report():
    if is_initialized():
        try:
            blob = bucket.blob('naac_report.pdf')
            # generate_signed_url requires proper Cloud Storage permissions and google-cloud-storage
            report_url = blob.generate_signed_url(expiration=3600)
        except Exception as e:
            print("Error generating report URL:", e)
            report_url = None
    else:
        report_url = "https://example.com/mock_report.pdf"
    return render_template('report.html', report_url=report_url)

@app.route('/login')
def login():
    return render_template('login.html', firebase_config=get_firebase_config())

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    return redirect(url_for('home'))

@app.route('/feedback', methods=['GET', 'POST'])
def feedback():
    if request.method == 'POST':
        feedback_data = {
            "name": request.form.get('name', ''),
            "email": request.form.get('email', ''),
            "message": request.form.get('message', ''),
            "timestamp": datetime.datetime.utcnow()
        }
        if is_initialized():
            try:
                db.collection('feedback').add(feedback_data)
                # Send confirmation email
                if feedback_data['email']:
                    try:
                        msg = Message('Feedback Received - NAAC Automation',
                                    recipients=[feedback_data['email']])
                        msg.body = f"Dear {feedback_data['name']},\n\nThank you for your valuable feedback!\n\nYour message: {feedback_data['message']}\n\nWe appreciate your input and will use it to improve our services.\n\nBest regards,\nNAAC Automation Team"
                        mail.send(msg)
                        print(f"Feedback confirmation email sent to {feedback_data['email']}")
                    except Exception as e:
                        print(f"Error sending feedback email: {e}")
                flash("✅ Feedback submitted successfully!", "success")
            except Exception as e:
                print("Error saving feedback:", e)
                flash("⚠️ Error saving feedback to Firebase.", "danger")
        else:
            flash("⚠️ Demo mode: Feedback not saved.", "info")
    return render_template('feedback.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/admin')
def admin():
    return render_template('admin.html', firebase_config=get_firebase_config())

@app.route('/analytics')
@cache.cached(timeout=300)  # Cache for 5 minutes
def analytics():
    # Fetch placements data
    if is_initialized():
        try:
            placements = [doc.to_dict() for doc in db.collection('placements').limit(100).stream()]
        except Exception as e:
            print("Error fetching placements:", e)
            placements = []
    else:
        placements = [
            {"year": "2020", "total_students": 150, "placed_students": 120, "placement_rate": 80.0, "average_package": 4.5},
            {"year": "2021", "total_students": 160, "placed_students": 140, "placement_rate": 87.5, "average_package": 5.2},
            {"year": "2022", "total_students": 150, "placed_students": 135, "placement_rate": 90.0, "average_package": 6.1},
            {"year": "2023", "total_students": 170, "placed_students": 155, "placement_rate": 91.2, "average_package": 7.2},
        ]

    # Fetch admissions data
    if is_initialized():
        try:
            admissions = [doc.to_dict() for doc in db.collection('admissions').limit(100).stream()]
        except Exception as e:
            print("Error fetching admissions:", e)
            admissions = []
    else:
        admissions = [
            {"name": "Pallavi K N", "department": "AI", "year": "2023"},
            {"name": "Aarav R", "department": "CSE", "year": "2022"},
            {"name": "Sneha M", "department": "CSE", "year": "2023"},
            {"name": "Ravi K", "department": "ECE", "year": "2022"},
            {"name": "Anjali P", "department": "AI", "year": "2023"},
        ]

    # Fetch feedback data
    if is_initialized():
        try:
            feedbacks = [doc.to_dict() for doc in db.collection('feedback').limit(100).stream()]
        except Exception as e:
            print("Error fetching feedback:", e)
            feedbacks = []
    else:
        feedbacks = [
            {"message": "Great automation system!", "sentiment": "positive"},
            {"message": "Needs improvement in user interface.", "sentiment": "neutral"},
            {"message": "Excellent placement support.", "sentiment": "positive"},
            {"message": "Slow response times.", "sentiment": "negative"},
            {"message": "Good overall experience.", "sentiment": "positive"},
            {"message": "Could be more user-friendly.", "sentiment": "neutral"},
        ]

    # Aggregate data for charts
    # Placement stats
    placement_years = [p['year'] for p in placements]
    placement_rates = [p['placement_rate'] for p in placements]
    avg_packages = [p['average_package'] for p in placements]

    # Admission trends
    admission_years = {}
    admission_departments = {}
    for adm in admissions:
        year = adm.get('year', 'Unknown')
        dept = adm.get('department', 'Unknown')
        admission_years[year] = admission_years.get(year, 0) + 1
        admission_departments[dept] = admission_departments.get(dept, 0) + 1

    # Feedback summary
    feedback_sentiments = {}
    for fb in feedbacks:
        sentiment = fb.get('sentiment', 'neutral')  # Assume sentiment is stored or default to neutral
        feedback_sentiments[sentiment] = feedback_sentiments.get(sentiment, 0) + 1

    # Summary metrics
    total_placements = sum(p['placed_students'] for p in placements)
    total_admissions = len(admissions)
    avg_placement_rate = sum(p['placement_rate'] for p in placements) / len(placements) if placements else 0
    feedback_count = len(feedbacks)

    return render_template('analytics.html',
                         placements=placements,
                         admissions=admissions,
                         feedbacks=feedbacks,
                         placement_years=placement_years,
                         placement_rates=placement_rates,
                         avg_packages=avg_packages,
                         admission_years=admission_years,
                         admission_departments=admission_departments,
                         feedback_sentiments=feedback_sentiments,
                         total_placements=total_placements,
                         total_admissions=total_admissions,
                         avg_placement_rate=avg_placement_rate,
                         feedback_count=feedback_count)

@app.route('/analytics/export/pdf')
def analytics_export_pdf():
    # Reuse analytics data fetching logic
    # Fetch placements data
    if is_initialized():
        try:
            placements = [doc.to_dict() for doc in db.collection('placements').limit(100).stream()]
        except Exception as e:
            print("Error fetching placements:", e)
            placements = []
    else:
        placements = [
            {"year": "2020", "total_students": 150, "placed_students": 120, "placement_rate": 80.0, "average_package": 4.5},
            {"year": "2021", "total_students": 160, "placed_students": 140, "placement_rate": 87.5, "average_package": 5.2},
            {"year": "2022", "total_students": 150, "placed_students": 135, "placement_rate": 90.0, "average_package": 6.1},
            {"year": "2023", "total_students": 170, "placed_students": 155, "placement_rate": 91.2, "average_package": 7.2},
        ]

    # Fetch admissions data
    if is_initialized():
        try:
            admissions = [doc.to_dict() for doc in db.collection('admissions').limit(100).stream()]
        except Exception as e:
            print("Error fetching admissions:", e)
            admissions = []
    else:
        admissions = [
            {"name": "Pallavi K N", "department": "AI", "year": "2023"},
            {"name": "Aarav R", "department": "CSE", "year": "2022"},
            {"name": "Sneha M", "department": "CSE", "year": "2023"},
            {"name": "Ravi K", "department": "ECE", "year": "2022"},
            {"name": "Anjali P", "department": "AI", "year": "2023"},
        ]

    # Fetch feedback data
    if is_initialized():
        try:
            feedbacks = [doc.to_dict() for doc in db.collection('feedback').limit(100).stream()]
        except Exception as e:
            print("Error fetching feedback:", e)
            feedbacks = []
    else:
        feedbacks = [
            {"message": "Great automation system!", "sentiment": "positive"},
            {"message": "Needs improvement in user interface.", "sentiment": "neutral"},
            {"message": "Excellent placement support.", "sentiment": "positive"},
            {"message": "Slow response times.", "sentiment": "negative"},
            {"message": "Good overall experience.", "sentiment": "positive"},
            {"message": "Could be more user-friendly.", "sentiment": "neutral"},
        ]

    # Create PDF
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    # Title
    title = Paragraph("NAAC Analytics Report", styles['Title'])
    story.append(title)
    story.append(Spacer(1, 12))

    # Summary
    summary_text = f"""
    Total Placements: {sum(p['placed_students'] for p in placements)}
    Total Admissions: {len(admissions)}
    Average Placement Rate: {sum(p['placement_rate'] for p in placements) / len(placements) if placements else 0:.1f}%
    Feedback Count: {len(feedbacks)}
    """
    summary = Paragraph(summary_text, styles['Normal'])
    story.append(summary)
    story.append(Spacer(1, 12))

    # Placements Table
    if placements:
        placement_data = [['Year', 'Total Students', 'Placed Students', 'Placement Rate (%)', 'Avg Package (LPA)']]
        for p in placements:
            placement_data.append([p['year'], str(p['total_students']), str(p['placed_students']), f"{p['placement_rate']:.1f}", f"{p['average_package']:.1f}"])
        placement_table = Table(placement_data)
        placement_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(Paragraph("Placement Statistics", styles['Heading2']))
        story.append(placement_table)
        story.append(Spacer(1, 12))

    # Admissions Table
    if admissions:
        admission_data = [['Name', 'Department', 'Year']]
        for a in admissions[:20]:  # Limit to 20 entries
            admission_data.append([a.get('name', ''), a.get('department', ''), a.get('year', '')])
        admission_table = Table(admission_data)
        admission_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(Paragraph("Recent Admissions", styles['Heading2']))
        story.append(admission_table)
        story.append(Spacer(1, 12))

    # Feedback Summary
    if feedbacks:
        feedback_summary = {}
        for fb in feedbacks:
            sentiment = fb.get('sentiment', 'neutral')
            feedback_summary[sentiment] = feedback_summary.get(sentiment, 0) + 1
        feedback_text = "Feedback Summary:\n" + "\n".join([f"{k.title()}: {v}" for k, v in feedback_summary.items()])
        story.append(Paragraph(feedback_text, styles['Normal']))

    doc.build(story)
    buffer.seek(0)

    return send_file(buffer, as_attachment=True, download_name='naac_analytics_report.pdf', mimetype='application/pdf')

# Optional: route to check firebase status
@app.route('/status')
def status():
    return {"firebase_initialized": is_initialized()}

if __name__ == "__main__":
    app.run(debug=True)
