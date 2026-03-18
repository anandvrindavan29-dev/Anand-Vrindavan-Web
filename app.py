"""
Anand Vrindavan Das — Personal Website
Flask Backend with SQLite Database
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
from datetime import datetime
import sqlite3, os, hashlib, secrets, smtplib, threading
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)

# ── EMAIL CONFIG ──────────────────────────────────────────────────────────────
# Credentials can be set via Admin → Email Settings page (stored in DB)
# OR via environment variables as fallback
EMAIL_SENDER       = os.environ.get("EMAIL_SENDER", "")
EMAIL_APP_PASSWORD = os.environ.get("EMAIL_APP_PASSWORD", "")
EMAIL_RECEIVER     = os.environ.get("EMAIL_RECEIVER", "")

def get_email_config():
    """Read email config from DB (admin settings), fall back to env vars."""
    try:
        db = get_db()
        row = db.execute("SELECT * FROM email_settings WHERE id=1").fetchone()
        db.close()
        if row:
            return {
                "sender":            row["sender_email"]    or EMAIL_SENDER,
                "password":          row["app_password"]    or EMAIL_APP_PASSWORD,
                "receiver":          row["receiver_email"]  or EMAIL_RECEIVER,
                "notify_bookings":   bool(row["notify_bookings"]),
                "notify_newsletter": bool(row["notify_newsletter"]),
                "notify_events":     bool(row["notify_events"]),
            }
    except Exception:
        pass
    return {"sender": EMAIL_SENDER, "password": EMAIL_APP_PASSWORD,
            "receiver": EMAIL_RECEIVER, "notify_bookings": True,
            "notify_newsletter": True, "notify_events": True}

def send_email_async(subject, html_body, to_email, cfg):
    """Send email in a background thread so it never blocks the API response."""
    def _send():
        try:
            if not all([cfg["sender"], cfg["password"], to_email]):
                print("[EMAIL] Skipped — credentials not configured. Go to Admin → Email Settings.")
                return
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"]    = f"AVD Website <{cfg['sender']}>"
            msg["To"]      = to_email
            msg.attach(MIMEText(html_body, "html"))
            with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
                server.login(cfg["sender"], cfg["password"])
                server.sendmail(cfg["sender"], to_email, msg.as_string())
            print(f"[EMAIL] ✓ Sent to {to_email}")
        except Exception as e:
            print(f"[EMAIL] ✗ Failed: {e}")
    threading.Thread(target=_send, daemon=True).start()

def notify_new_booking(data):
    """Send a beautifully formatted booking alert to Anand's inbox."""
    cfg = get_email_config()
    if not cfg["notify_bookings"] or not cfg["receiver"]:
        return
    subject = f"📩 New Booking — {data['first_name']} {data['last_name']} ({data['service']})"
    html = f"""
    <div style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto;background:#FAF7F2;border:1px solid rgba(196,154,42,0.2);border-radius:4px;overflow:hidden;">
      <div style="background:#1A1410;padding:28px 36px;">
        <div style="font-family:Georgia,serif;font-size:22px;font-weight:600;color:#FAF7F2;">
          Anand <span style="color:#E8560A;">Vrindavan</span> Das
        </div>
        <div style="font-size:11px;color:rgba(250,247,242,0.45);margin-top:4px;letter-spacing:0.1em;text-transform:uppercase;">New Session Booking</div>
      </div>
      <div style="background:#E8560A;padding:12px 36px;">
        <div style="font-size:13px;font-weight:500;color:white;">📩 Someone just booked a session on your website</div>
      </div>
      <div style="padding:36px;">
        <div style="font-family:Georgia,serif;font-size:22px;font-weight:600;color:#1A1410;margin-bottom:24px;">
          {data['first_name']} {data['last_name']}
        </div>
        <table style="width:100%;border-collapse:collapse;font-size:14px;">
          {"".join(f'<tr style="border-top:1px solid rgba(196,154,42,0.12);"><td style="padding:12px 0;color:#7A6A5A;font-size:11px;text-transform:uppercase;letter-spacing:0.08em;width:130px;">{lbl}</td><td style="padding:12px 0;color:#1A1410;">{val}</td></tr>' for lbl, val in [
            ("Service",  data["service"]),
            ("Email",    f'<a href="mailto:{data["email"]}" style="color:#E8560A;">{data["email"]}</a>'),
            ("Phone",    data.get("phone") or "—"),
            ("Received", datetime.now().strftime("%d %b %Y, %I:%M %p")),
          ])}
          <tr style="border-top:1px solid rgba(196,154,42,0.12);">
            <td style="padding:14px 0;color:#7A6A5A;font-size:11px;text-transform:uppercase;letter-spacing:0.08em;vertical-align:top;">Message</td>
            <td style="padding:14px 0;color:#1A1410;line-height:1.65;">{data['message']}</td>
          </tr>
        </table>
        <div style="margin-top:28px;padding-top:20px;border-top:1px solid rgba(196,154,42,0.15);">
          <a href="mailto:{data['email']}?subject=Re: Your Session Enquiry"
             style="display:inline-block;padding:12px 24px;background:#E8560A;color:white;text-decoration:none;font-size:12px;font-weight:500;letter-spacing:0.06em;text-transform:uppercase;border-radius:2px;margin-right:10px;">
            Reply to {data['first_name']} →
          </a>
        </div>
      </div>
      <div style="padding:14px 36px;background:#F0EBE0;font-size:11px;color:#7A6A5A;text-align:center;">
        Sent automatically from your website · Manage in Admin Panel
      </div>
    </div>"""
    send_email_async(subject, html, cfg["receiver"], cfg)

def notify_new_subscriber(email):
    """Notify Anand when someone subscribes to the newsletter."""
    cfg = get_email_config()
    if not cfg["notify_newsletter"] or not cfg["receiver"]:
        return
    subject = f"📧 New Newsletter Subscriber — {email}"
    html = f"""
    <div style="font-family:Arial,sans-serif;max-width:500px;margin:0 auto;background:#FAF7F2;border:1px solid rgba(196,154,42,0.2);border-radius:4px;overflow:hidden;">
      <div style="background:#1A1410;padding:24px 32px;">
        <div style="font-family:Georgia,serif;font-size:18px;color:#FAF7F2;">Anand <span style="color:#E8560A;">Vrindavan</span> Das</div>
        <div style="font-size:11px;color:rgba(250,247,242,0.4);margin-top:3px;text-transform:uppercase;letter-spacing:0.08em;">New Subscriber</div>
      </div>
      <div style="padding:28px 32px;font-size:14px;color:#1A1410;">
        <p style="margin:0 0 14px;">📧 A new person subscribed to your newsletter:</p>
        <div style="background:white;border:1px solid rgba(196,154,42,0.2);padding:14px 18px;font-size:15px;color:#E8560A;border-radius:2px;">{email}</div>
      </div>
      <div style="padding:12px 32px;background:#F0EBE0;font-size:11px;color:#7A6A5A;text-align:center;">Sent automatically from your website</div>
    </div>"""
    send_email_async(subject, html, cfg["receiver"], cfg)

def broadcast_event_to_subscribers(event):
    """Send a beautiful event announcement to ALL newsletter subscribers."""
    cfg = get_email_config()
    if not cfg.get("notify_events", True):
        return
    if not all([cfg["sender"], cfg["password"]]):
        print("[EMAIL] Broadcast skipped — credentials not configured.")
        return

    def _broadcast():
        try:
            db = get_db()
            subscribers = db.execute("SELECT email FROM newsletter").fetchall()
            db.close()
            if not subscribers:
                print("[EMAIL] No subscribers to broadcast to.")
                return

            register_btn = ""
            if event.get("form_url"):
                register_btn = f"""
                <a href="{event['form_url']}"
                   style="display:inline-block;padding:13px 28px;background:#E8560A;color:white;text-decoration:none;
                          font-size:12px;font-weight:500;letter-spacing:0.08em;text-transform:uppercase;border-radius:2px;">
                  Register Now →
                </a>"""
            else:
                register_btn = f"""
                <a href="#contact"
                   style="display:inline-block;padding:13px 28px;background:#E8560A;color:white;text-decoration:none;
                          font-size:12px;font-weight:500;letter-spacing:0.08em;text-transform:uppercase;border-radius:2px;">
                  Learn More →
                </a>"""

            category_label = {
                "festival": "🪔 Festival",
                "workshop": "🏛 Workshop",
                "satsang":  "🙏 Satsang",
                "general":  "📅 Event",
            }.get(event.get("category","general"), "📅 Event")

            sent = 0
            failed = 0
            for row in subscribers:
                to_email = row["email"]
                subject = f"🪔 New Event — {event['title']} | Anand Vrindavan Das"
                html = f"""
                <div style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto;background:#FAF7F2;border:1px solid rgba(196,154,42,0.2);border-radius:4px;overflow:hidden;">
                  <!-- Header -->
                  <div style="background:#1A1410;padding:28px 36px;">
                    <div style="font-family:Georgia,serif;font-size:22px;font-weight:600;color:#FAF7F2;">
                      Anand <span style="color:#E8560A;">Vrindavan</span> Das
                    </div>
                    <div style="font-size:11px;color:rgba(250,247,242,0.45);margin-top:4px;letter-spacing:0.1em;text-transform:uppercase;">
                      New Event Announcement
                    </div>
                  </div>
                  <!-- Gold banner -->
                  <div style="background:linear-gradient(135deg,#C49A2A,#E8C55A);padding:10px 36px;">
                    <div style="font-size:12px;font-weight:500;color:#1A1410;letter-spacing:0.06em;">
                      {category_label} &nbsp;·&nbsp; You're receiving this as a subscriber
                    </div>
                  </div>
                  <!-- Body -->
                  <div style="padding:40px 36px;">
                    <div style="font-family:Georgia,serif;font-size:28px;font-weight:600;color:#1A1410;line-height:1.2;margin-bottom:20px;">
                      {event['title']}
                    </div>
                    <table style="width:100%;border-collapse:collapse;margin-bottom:24px;">
                      {"".join(f'''<tr style="border-top:1px solid rgba(196,154,42,0.12);">
                        <td style="padding:10px 0;color:#7A6A5A;font-size:11px;text-transform:uppercase;letter-spacing:0.08em;width:100px;">{lbl}</td>
                        <td style="padding:10px 0;color:#1A1410;font-size:14px;">{val}</td>
                      </tr>''' for lbl,val in [
                          ("Date",     event.get("event_date") or "TBA"),
                          ("Location", event.get("location")   or "TBA"),
                          ("Category", category_label),
                      ])}
                    </table>
                    <p style="font-size:14px;line-height:1.75;color:#3D3028;margin:0 0 28px;">
                      {event.get('description') or ''}
                    </p>
                    <!-- CTA -->
                    <div style="margin-top:8px;">
                      {register_btn}
                    </div>
                  </div>
                  <!-- Divider -->
                  <div style="height:1px;background:linear-gradient(to right,transparent,rgba(196,154,42,0.3),transparent);margin:0 36px;"></div>
                  <!-- Footer -->
                  <div style="padding:20px 36px;background:#F0EBE0;">
                    <div style="font-size:11px;color:#7A6A5A;line-height:1.6;">
                      You're receiving this because you subscribed to updates from Anand Vrindavan Das.<br>
                      <span style="color:#C49A2A;">Director SRIJAN · Life Coach · Corporate Trainer · Speaker</span>
                    </div>
                  </div>
                </div>"""
                try:
                    msg = MIMEMultipart("alternative")
                    msg["Subject"] = subject
                    msg["From"]    = f"Anand Vrindavan Das <{cfg['sender']}>"
                    msg["To"]      = to_email
                    msg.attach(MIMEText(html, "html"))
                    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
                        server.login(cfg["sender"], cfg["password"])
                        server.sendmail(cfg["sender"], to_email, msg.as_string())
                    print(f"[BROADCAST] ✓ {to_email}")
                    sent += 1
                except Exception as e:
                    print(f"[BROADCAST] ✗ {to_email} — {e}")
                    failed += 1

            print(f"[BROADCAST] Done — {sent} sent, {failed} failed out of {len(subscribers)} subscribers.")
        except Exception as e:
            print(f"[BROADCAST] Fatal error: {e}")

    threading.Thread(target=_broadcast, daemon=True).start()

# ── DATABASE ──────────────────────────────────────────────────────────────────

DB_PATH = os.path.join(app.instance_path, 'anand.db')

def get_db():
    os.makedirs(app.instance_path, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    db = get_db()
    db.executescript("""
        CREATE TABLE IF NOT EXISTS contacts (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name  TEXT NOT NULL,
            last_name   TEXT NOT NULL,
            email       TEXT NOT NULL,
            phone       TEXT,
            service     TEXT NOT NULL,
            message     TEXT NOT NULL,
            status      TEXT DEFAULT 'new',
            created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS newsletter (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            email      TEXT UNIQUE NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS events (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            title       TEXT NOT NULL,
            description TEXT,
            event_date  TEXT,
            location    TEXT,
            category    TEXT DEFAULT 'general',
            is_featured INTEGER DEFAULT 0,
            is_active   INTEGER DEFAULT 1,
            form_url    TEXT DEFAULT '',
            created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS testimonials (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            name       TEXT NOT NULL,
            role       TEXT,
            content    TEXT NOT NULL,
            initials   TEXT,
            is_active  INTEGER DEFAULT 1,
            source     TEXT DEFAULT 'admin',
            rating     INTEGER DEFAULT 5,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS admin_users (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            username     TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at   DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS email_settings (
            id                  INTEGER PRIMARY KEY CHECK (id = 1),
            sender_email        TEXT DEFAULT '',
            app_password        TEXT DEFAULT '',
            receiver_email      TEXT DEFAULT '',
            notify_bookings     INTEGER DEFAULT 1,
            notify_newsletter   INTEGER DEFAULT 1,
            notify_events       INTEGER DEFAULT 1,
            updated_at          DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        INSERT OR IGNORE INTO email_settings (id) VALUES (1);
    """)

    # Seed default data if tables are empty
    cur = db.cursor()

    cur.execute("SELECT COUNT(*) FROM events")
    if cur.fetchone()[0] == 0:
        db.executemany("INSERT INTO events (title, description, event_date, location, category, is_featured, form_url) VALUES (?,?,?,?,?,?,?)", [
            ("Deepdaan Festival", "An illuminating evening of devotion, wisdom, and community. Hundreds of seekers gather for kirtan, talks, and sacred lamp offerings.", "4 Nov 2025", "Venue TBA", "festival", 1, ""),
            ("Corporate Wisdom Workshop", "A half-day immersive session for leadership teams — Bhagavad Gita principles applied to decision-making and team cohesion.", "Ongoing", "Your Organisation", "workshop", 0, ""),
            ("SRIJAN Open Satsang", "Monthly community gatherings for open dialogue, collective study, and personal sharing rooted in conscious creation.", "Monthly", "SRIJAN Centre", "satsang", 0, ""),
        ])

    cur.execute("SELECT COUNT(*) FROM testimonials")
    if cur.fetchone()[0] == 0:
        db.executemany("INSERT INTO testimonials (name, role, content, initials) VALUES (?,?,?,?)", [
            ("Rajesh Kumar", "Senior Manager, IT Sector", "Anand's coaching completely shifted how I approach leadership. He helped me see that sustainable success comes from clarity of purpose, not just hard work.", "RK"),
            ("Sunita Patel", "HR Director, Bangalore", "The corporate workshop was unlike anything we'd done before. The team left not just motivated, but genuinely aligned. A rare and powerful experience.", "SP"),
            ("Arjun Mehta", "Entrepreneur, Mumbai", "His talk at the Deepdaan Festival moved the entire audience. He speaks with such depth and warmth — you feel seen and understood the moment he begins.", "AM"),
        ])

    cur.execute("SELECT COUNT(*) FROM admin_users")
    if cur.fetchone()[0] == 0:
        pw = hashlib.sha256("D7cnAkiiyfesjdd8".encode()).hexdigest()
        db.execute("INSERT INTO admin_users (username, password_hash) VALUES (?,?)", ("avd_72898db3", pw))

    db.commit()

    # ── Migrations for older databases ──
    cols = [row[1] for row in db.execute("PRAGMA table_info(events)").fetchall()]
    if "form_url" not in cols:
        db.execute("ALTER TABLE events ADD COLUMN form_url TEXT DEFAULT ''")
        db.commit()

    ecols = [row[1] for row in db.execute("PRAGMA table_info(email_settings)").fetchall()]
    if "notify_events" not in ecols:
        db.execute("ALTER TABLE email_settings ADD COLUMN notify_events INTEGER DEFAULT 1")
        db.commit()

    tcols = [row[1] for row in db.execute("PRAGMA table_info(testimonials)").fetchall()]
    if "source" not in tcols:
        db.execute("ALTER TABLE testimonials ADD COLUMN source TEXT DEFAULT 'admin'")
        db.commit()
    if "rating" not in tcols:
        db.execute("ALTER TABLE testimonials ADD COLUMN rating INTEGER DEFAULT 5")
        db.commit()

    db.close()

# ── PUBLIC ROUTES ─────────────────────────────────────────────────────────────

@app.route("/")
def index():
    db = get_db()
    events = db.execute("SELECT * FROM events WHERE is_active=1 ORDER BY is_featured DESC, id ASC").fetchall()
    testimonials = db.execute("SELECT * FROM testimonials WHERE is_active=1 ORDER BY id ASC").fetchall()
    db.close()
    return render_template("index.html", events=events, testimonials=testimonials)

@app.route("/api/contact", methods=["POST"])
def contact():
    data = request.get_json()
    required = ["first_name", "last_name", "email", "service", "message"]
    for field in required:
        if not data.get(field, "").strip():
            return jsonify({"success": False, "message": f"{field.replace('_',' ').title()} is required."}), 400

    if "@" not in data["email"] or "." not in data["email"]:
        return jsonify({"success": False, "message": "Please enter a valid email address."}), 400

    db = get_db()
    db.execute(
        "INSERT INTO contacts (first_name, last_name, email, phone, service, message) VALUES (?,?,?,?,?,?)",
        (data["first_name"].strip(), data["last_name"].strip(), data["email"].strip(),
         data.get("phone","").strip(), data["service"].strip(), data["message"].strip())
    )
    db.commit()
    db.close()

    # Send email notification to Anand (runs in background, won't block response)
    notify_new_booking(data)

    return jsonify({"success": True, "message": "Thank you! Your message has been received. I will get back to you personally."})

@app.route("/api/newsletter", methods=["POST"])
def newsletter():
    data = request.get_json()
    email = data.get("email", "").strip()
    if not email or "@" not in email:
        return jsonify({"success": False, "message": "Please enter a valid email."}), 400
    db = get_db()
    try:
        db.execute("INSERT INTO newsletter (email) VALUES (?)", (email,))
        db.commit()
        notify_new_subscriber(email)
        return jsonify({"success": True, "message": "You're subscribed! Expect wisdom in your inbox."})
    except sqlite3.IntegrityError:
        return jsonify({"success": False, "message": "This email is already subscribed."})
    finally:
        db.close()

@app.route("/api/review", methods=["POST"])
def submit_review():
    """Public review submission — goes into testimonials table pending admin approval."""
    data = request.get_json()
    name    = data.get("name","").strip()
    role    = data.get("role","").strip()
    content = data.get("content","").strip()
    rating  = int(data.get("rating", 5))

    if not name:
        return jsonify({"success": False, "message": "Please enter your name."}), 400
    if not content or len(content) < 10:
        return jsonify({"success": False, "message": "Review must be at least 10 characters."}), 400
    if not 1 <= rating <= 5:
        return jsonify({"success": False, "message": "Rating must be between 1 and 5."}), 400

    initials = "".join([w[0].upper() for w in name.split()[:2]])
    db = get_db()
    db.execute(
        "INSERT INTO testimonials (name, role, content, initials, rating, source, is_active) VALUES (?,?,?,?,?,?,0)",
        (name, role, content, initials, rating, "public")
    )
    db.commit()
    db.close()
    return jsonify({"success": True, "message": "Thank you for your review! It will appear after approval."})

@app.route("/api/reviews", methods=["GET"])
def get_reviews():
    """Return all approved reviews as JSON for dynamic frontend rendering."""
    db = get_db()
    rows = db.execute(
        "SELECT id, name, role, content, initials, rating, source, created_at FROM testimonials WHERE is_active=1 ORDER BY id DESC"
    ).fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])

# ── ADMIN ROUTES ──────────────────────────────────────────────────────────────

def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("admin_login"))
        return f(*args, **kwargs)
    return decorated

@app.route("/admin/login", methods=["GET","POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username","")
        password = request.form.get("password","")
        pw_hash = hashlib.sha256(password.encode()).hexdigest()
        db = get_db()
        user = db.execute("SELECT * FROM admin_users WHERE username=? AND password_hash=?", (username, pw_hash)).fetchone()
        db.close()
        if user:
            session["admin_logged_in"] = True
            session["admin_user"] = username
            return redirect(url_for("admin_dashboard"))
        flash("Invalid credentials. Please try again.", "error")
    return render_template("admin_login.html")

@app.route("/admin/logout")
def admin_logout():
    session.clear()
    return redirect(url_for("admin_login"))

@app.route("/admin")
@admin_required
def admin_dashboard():
    db = get_db()
    stats = {
        "contacts": db.execute("SELECT COUNT(*) FROM contacts").fetchone()[0],
        "new_contacts": db.execute("SELECT COUNT(*) FROM contacts WHERE status='new'").fetchone()[0],
        "newsletter": db.execute("SELECT COUNT(*) FROM newsletter").fetchone()[0],
        "events": db.execute("SELECT COUNT(*) FROM events WHERE is_active=1").fetchone()[0],
    }
    recent_contacts = db.execute("SELECT * FROM contacts ORDER BY created_at DESC LIMIT 5").fetchall()
    db.close()
    return render_template("admin_dashboard.html", stats=stats, recent_contacts=recent_contacts)

@app.route("/admin/contacts")
@admin_required
def admin_contacts():
    db = get_db()
    contacts = db.execute("SELECT * FROM contacts ORDER BY created_at DESC").fetchall()
    db.close()
    return render_template("admin_contacts.html", contacts=contacts)

@app.route("/admin/contacts/<int:contact_id>/status", methods=["POST"])
@admin_required
def update_contact_status(contact_id):
    status = request.form.get("status")
    db = get_db()
    db.execute("UPDATE contacts SET status=? WHERE id=?", (status, contact_id))
    db.commit()
    db.close()
    return redirect(url_for("admin_contacts"))

@app.route("/admin/newsletter")
@admin_required
def admin_newsletter():
    db = get_db()
    subscribers = db.execute("SELECT * FROM newsletter ORDER BY created_at DESC").fetchall()
    db.close()
    return render_template("admin_newsletter.html", subscribers=subscribers)

@app.route("/admin/events", methods=["GET","POST"])
@admin_required
def admin_events():
    db = get_db()
    broadcast_triggered = False
    if request.method == "POST":
        action = request.form.get("action")
        if action == "add":
            db.execute("INSERT INTO events (title, description, event_date, location, category, is_featured, form_url) VALUES (?,?,?,?,?,?,?)",
                (request.form["title"], request.form["description"],
                 request.form["event_date"], request.form["location"],
                 request.form["category"], 1 if request.form.get("is_featured") else 0,
                 request.form.get("form_url","").strip()))
            db.commit()
            # Broadcast to all subscribers if checkbox ticked
            if request.form.get("broadcast"):
                event_data = {
                    "title":       request.form["title"],
                    "description": request.form["description"],
                    "event_date":  request.form["event_date"],
                    "location":    request.form["location"],
                    "category":    request.form["category"],
                    "form_url":    request.form.get("form_url","").strip(),
                }
                broadcast_event_to_subscribers(event_data)
                broadcast_triggered = True
            if broadcast_triggered:
                flash(f"✓ Event added & announcement sent to all subscribers!", "success")
            else:
                flash("✓ Event added successfully.", "success")
        elif action == "delete":
            db.execute("UPDATE events SET is_active=0 WHERE id=?", (request.form["event_id"],))
            db.commit()
            flash("Event removed.", "info")
    events = db.execute("SELECT * FROM events ORDER BY is_featured DESC, id DESC").fetchall()
    db.close()
    return render_template("admin_events.html", events=events)

@app.route("/admin/testimonials", methods=["GET","POST"])
@admin_required
def admin_testimonials():
    db = get_db()
    if request.method == "POST":
        action = request.form.get("action")
        if action == "add":
            name = request.form["name"]
            initials = "".join([w[0].upper() for w in name.split()[:2]])
            db.execute("INSERT INTO testimonials (name, role, content, initials, rating, source, is_active) VALUES (?,?,?,?,?,?,1)",
                (name, request.form["role"], request.form["content"], initials,
                 int(request.form.get("rating",5)), "admin"))
        elif action == "approve":
            db.execute("UPDATE testimonials SET is_active=1 WHERE id=?", (request.form["testimonial_id"],))
        elif action == "reject":
            db.execute("DELETE FROM testimonials WHERE id=? AND source='public'", (request.form["testimonial_id"],))
        elif action == "delete":
            db.execute("UPDATE testimonials SET is_active=0 WHERE id=?", (request.form["testimonial_id"],))
        db.commit()
    approved  = db.execute("SELECT * FROM testimonials WHERE is_active=1  ORDER BY id DESC").fetchall()
    pending   = db.execute("SELECT * FROM testimonials WHERE is_active=0 AND source='public' ORDER BY id DESC").fetchall()
    db.close()
    return render_template("admin_testimonials.html", testimonials=approved, pending=pending)

@app.route("/admin/email-settings", methods=["GET","POST"])
@admin_required
def admin_email_settings():
    db = get_db()
    if request.method == "POST":
        action = request.form.get("action")
        if action == "save":
            db.execute("""UPDATE email_settings SET
                sender_email=?, app_password=?, receiver_email=?,
                notify_bookings=?, notify_newsletter=?, notify_events=?,
                updated_at=CURRENT_TIMESTAMP WHERE id=1""",
                (request.form["sender_email"].strip(),
                 request.form["app_password"].strip(),
                 request.form["receiver_email"].strip(),
                 1 if request.form.get("notify_bookings") else 0,
                 1 if request.form.get("notify_newsletter") else 0,
                 1 if request.form.get("notify_events") else 0))
            db.commit()
            flash("Email settings saved successfully.", "success")
        elif action == "test":
            cfg = get_email_config()
            if not all([cfg["sender"], cfg["password"], cfg["receiver"]]):
                flash("Please save your email credentials first before sending a test.", "error")
            else:
                test_html = f"""
                <div style="font-family:Arial,sans-serif;max-width:500px;margin:0 auto;padding:32px;background:#FAF7F2;border:1px solid rgba(196,154,42,0.2);border-radius:4px;">
                  <div style="font-family:Georgia,serif;font-size:20px;font-weight:600;color:#1A1410;margin-bottom:12px;">
                    Anand <span style="color:#E8560A;">Vrindavan</span> Das
                  </div>
                  <p style="color:#3D3028;font-size:14px;line-height:1.6;">
                    ✅ This is a <strong>test email</strong> from your website.<br><br>
                    Your Gmail notification is working correctly. You will receive emails like this whenever someone books a session or subscribes to your newsletter.
                  </p>
                  <div style="margin-top:20px;padding-top:16px;border-top:1px solid rgba(196,154,42,0.15);font-size:12px;color:#7A6A5A;">
                    Sent from your Admin Panel → Email Settings
                  </div>
                </div>"""
                send_email_async("✅ Test Email — AVD Website is Connected", test_html, cfg["receiver"], cfg)
                flash("Test email sent! Check your inbox in a few seconds.", "success")
    settings = db.execute("SELECT * FROM email_settings WHERE id=1").fetchone()
    db.close()
    return render_template("admin_email_settings.html", settings=settings)

# ── MAIN ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)
