# Anand Vrindavan Das — Personal Website
## Complete Setup, User Guide & Feature Reference

---

## Tech Stack
| Layer       | Technology                                      |
|-------------|-------------------------------------------------|
| Frontend    | HTML5 · Tailwind CSS (CDN) · Vanilla JavaScript |
| Backend     | Python Flask                                    |
| Database    | SQLite (built into Python — no install needed)  |
| Email       | Gmail SMTP via Python smtplib                   |
| Fonts       | Cormorant Garamond + DM Sans (Google Fonts)     |

---

## Project Structure

```
anand_website/
├── app.py                          ← All routes, DB logic, email functions
├── requirements.txt                ← Just Flask
├── README.md                       ← This file
├── instance/
│   └── anand.db                    ← SQLite DB (auto-created on first run)
└── templates/
    ├── index.html                  ← Public landing page
    ├── admin_login.html            ← Admin login
    ├── admin_base.html             ← Admin sidebar layout
    ├── admin_dashboard.html        ← Stats overview
    ├── admin_contacts.html         ← Booking submissions
    ├── admin_newsletter.html       ← Subscriber list
    ├── admin_events.html           ← Events + subscriber broadcast
    ├── admin_testimonials.html     ← Reviews (approve / reject / add)
    └── admin_email_settings.html   ← Gmail config
```

---

# ═══════════════════════════════════
# PART 1 — INSTALLATION & FIRST RUN
# ═══════════════════════════════════

## Step 1 — Install Python
Check: `python --version` (needs 3.8+)
Download from https://python.org if needed.

## Step 2 — Install dependencies
```bash
pip install -r requirements.txt
```

## Step 3 — Run
```bash
python app.py
```

## Step 4 — Open browser
| Page           | URL                                    |
|----------------|----------------------------------------|
| Website        | http://localhost:5000                  |
| Admin Panel    | http://localhost:5000/admin/login      |

**Default admin login:** username `admin` · password `admin123`

> ⚠️ Change the password before going live — see Part 6.

The database is created automatically on first run with:
- 3 sample events (Deepdaan Festival, Corporate Workshop, SRIJAN Satsang)
- 3 sample reviews / testimonials
- Admin user (admin / admin123)

---

# ═══════════════════════════════════
# PART 2 — ADD YOUR PHOTOS
# ═══════════════════════════════════

## Hero profile photo
1. Save your photo to `static/images/anand.jpg`
2. Open `templates/index.html`
3. Search for the text `Your Photo Here`
4. Replace the entire placeholder `<div>` block with:
```html
<img src="/static/images/anand.jpg"
     alt="Anand Vrindavan Das"
     class="w-full aspect-[3/4] object-cover object-top rounded-sm"/>
```

## Gallery photos
1. Save photos to `static/images/` (e.g. `gallery1.jpg`, `gallery2.jpg` ...)
2. In `index.html` find the Gallery section (search "gallery-item")
3. For each placeholder, replace with:
```html
<div class="gallery-item relative overflow-hidden rounded-sm cursor-pointer">
  <img src="/static/images/gallery1.jpg"
       alt="Description"
       class="w-full h-full object-cover"/>
  <div class="gallery-overlay absolute inset-0 flex items-end p-5"
       style="background:linear-gradient(to top,rgba(26,20,16,0.7) 0%,transparent 60%);">
    <span class="font-serif text-sm italic" style="color:white;">Caption here</span>
  </div>
</div>
```

---

# ═══════════════════════════════════
# PART 3 — UPDATE CONTACT DETAILS
# ═══════════════════════════════════

In `templates/index.html`, search for `Available on request` — replace those
two lines with Anand's real phone number and email address.

---

# ═══════════════════════════════════
# PART 4 — ADMIN PANEL GUIDE
# ═══════════════════════════════════

Go to: http://localhost:5000/admin/login

---

## Dashboard
Live counts — total contacts, unread bookings, subscribers, active events.

---

## Contacts
Every booking form submission from the website.
- View name, email, phone, service requested, full message
- Update status: **New → Replied → Closed**

---

## Events

### Add a new event
1. Admin → Events → fill the form:
   - **Title** — name of the event
   - **Date** — e.g. "15 Mar 2026" or "Monthly"
   - **Location** — venue or city
   - **Category** — Festival / Workshop / Satsang / General
   - **Description** — what the event is about
   - **Google Form URL** *(optional)* — paste your Google Form link here;
     the "Register Now" button on the website will open this form.
     Leave blank to show "Register Interest" which scrolls to contact form.
   - **Mark as Featured** — shows as the large highlighted card at the top
   - **📢 Announce to all subscribers** — ticked by default; sends a
     beautifully designed email to every newsletter subscriber instantly
2. Click **Add Event** — appears on the website immediately

### Remove a completed event
Admin → Events → click **Remove** → Confirm.
Disappears from website immediately. (You keep the record in DB.)

---

## Reviews (was: Testimonials)

### How visitor reviews work
1. A visitor goes to the website → scrolls to the **Reviews** section
2. They fill in: Name, Role/City (optional), star rating (1–5), their review text
3. They click Submit
4. The review is saved to the database as **pending** (not visible on website yet)
5. You get a 🔔 notification badge in Admin → Reviews
6. You read it and click **Approve** (shows on website) or **Reject** (deleted forever)

### Approve a visitor review
Admin → Reviews → Pending section → click **✓ Approve**
Review appears on the website immediately and dynamically (no page reload needed).

### Reject a visitor review
Admin → Reviews → Pending section → click **✕ Reject** → Confirm
Review is permanently deleted from the database.

### Add a review manually (no approval needed)
Admin → Reviews → "Add Review Manually" form → fill name, role, rating, text → **Add to Website**
Goes live immediately.

### Remove an existing review
Admin → Reviews → find it in the Live list → click **Remove**
Hidden from website immediately.

---

## Newsletter
Full list of subscriber emails. Export manually or use for external email campaigns.

---

## Email Settings
Configure Gmail so Anand receives notifications — see Part 5 below.

---

# ═══════════════════════════════════
# PART 5 — EMAIL NOTIFICATIONS SETUP
# ═══════════════════════════════════

## What emails get sent automatically

| Trigger                                  | Sent to              |
|------------------------------------------|----------------------|
| Visitor submits booking form             | Anand's inbox        |
| Visitor subscribes to newsletter         | Anand's inbox        |
| Admin adds event + ticks 📢 broadcast    | All newsletter subscribers |

---

## ── GMAIL SETUP (One-time, ~5 minutes) ──

### Step 1 — Enable 2-Step Verification on Gmail
1. Open https://myaccount.google.com
2. Click **Security** in the left sidebar
3. Under "How you sign in to Google" → click **2-Step Verification**
4. Follow the on-screen steps and turn it **ON**
   (This is required by Google before App Passwords will work)

### Step 2 — Generate an App Password
1. Go to https://myaccount.google.com/apppasswords
   *(Or: Google Account → Security → App Passwords)*
2. In the "Select app" dropdown → choose **Mail**
3. In the "Select device" dropdown → choose **Other (Custom name)**
4. Type any name, e.g. `AVD Website`
5. Click **Generate**
6. Google shows a **16-character password** like: `abcd efgh ijkl mnop`
7. **Copy it immediately** — you will not see it again after closing the popup

### Step 3 — Enter credentials in Admin → Email Settings
1. Go to http://localhost:5000/admin/email-settings
2. Fill in:

   | Field               | What to enter                                         |
   |---------------------|-------------------------------------------------------|
   | Sender Gmail        | The Gmail you just set up (e.g. `yourname@gmail.com`) |
   | Gmail App Password  | The 16-character password from Step 2 (no spaces)     |
   | Receiver Email      | Anand's inbox (can be any email — Gmail, Yahoo, etc.) |

3. Toggle ON the notifications you want:
   - ✅ Someone books a session
   - ✅ Someone subscribes to newsletter
   - ✅ Event announcements can be sent to subscribers
4. Click **Save Settings**

### Step 4 — Send a test email
Click **Send Test Email** on the Email Settings page.
Check the Receiver Email inbox — if the test arrives ✅ everything is working.

---

## ── HOW THE EVENT BROADCAST WORKS ──

When you add an event in Admin → Events:
1. Fill in all event details
2. Make sure **"📢 Announce to all subscribers"** is ticked (it is by default)
3. Click **Add Event**
4. In the background, the server loops through every email in your newsletter
   table and sends each person a branded event announcement email
5. The email includes: event title, date, location, description, and a
   **"Register Now →"** button that links directly to your Google Form
6. You'll see a green confirmation: *"Event added & announcement sent to all subscribers!"*

**Note:** Emails are sent in a background thread — the admin page responds
instantly and the sending happens silently behind the scenes.

---

## ── TROUBLESHOOTING EMAIL ──

| Problem                        | Solution                                                   |
|--------------------------------|------------------------------------------------------------|
| Test email not arriving        | Check spam/junk folder                                     |
| "Authentication failed" error  | Re-generate App Password — it may have expired             |
| "Less secure app" error        | You need App Password (Step 2), not your regular password  |
| Emails going to spam           | Ask recipients to mark your email as Not Spam              |
| 2-Step not showing App Passwords | Make sure 2-Step Verification is fully turned ON first   |

---

# ═══════════════════════════════════
# PART 6 — CHANGE ADMIN PASSWORD
# ═══════════════════════════════════

Run this once from Terminal in the project folder:

```bash
python -c "
import hashlib, sqlite3
new_password = 'YourNewStrongPassword'
pw = hashlib.sha256(new_password.encode()).hexdigest()
conn = sqlite3.connect('instance/anand.db')
conn.execute(\"UPDATE admin_users SET password_hash=? WHERE username='admin'\", (pw,))
conn.commit()
conn.close()
print('Password updated successfully.')
"
```

---

# ═══════════════════════════════════
# PART 7 — GOING LIVE (DEPLOYMENT)
# ═══════════════════════════════════

## Option A — PythonAnywhere (Free · Easiest · India-friendly)
1. Sign up at https://www.pythonanywhere.com (free)
2. Go to **Files** → upload your entire `anand_website` folder
3. Go to **Web** → Add new web app → Manual configuration → Python 3.10
4. Set source code path to your project folder
5. Set WSGI file to point to `app.py`
6. Click **Reload** → your site is live at `yourname.pythonanywhere.com`

## Option B — Railway (Free)
1. Push project to a GitHub repository
2. Go to https://railway.app → New Project → Deploy from GitHub
3. Select your repo → Railway auto-detects Flask and deploys
4. Get a live URL like `your-app.up.railway.app`

## Option C — Render (Free)
1. Push to GitHub → https://render.com → New Web Service
2. Build Command: `pip install -r requirements.txt`
3. Start Command: `gunicorn app:app`
   *(Add `gunicorn` to your requirements.txt first)*
4. Deploy → get your live URL

---

# ═══════════════════════════════════
# PART 8 — COMPLETE FEATURE REFERENCE
# ═══════════════════════════════════

## Public Website Sections
| Section      | What it shows                                              |
|--------------|------------------------------------------------------------|
| Hero         | Name, tagline, 3 stats, Book + Explore buttons             |
| About        | Bio, quote, 3 value cards, tag cloud                       |
| Services     | Life Coaching · Corporate Training · Keynote Speaking      |
| Events       | Featured event card + regular events (from database)       |
| Gallery      | Masonry photo grid — 5 slots (replace placeholders)        |
| Reviews      | Dynamic review cards + star ratings + visitor review form  |
| Contact      | Info + booking form + newsletter subscribe box             |
| Footer       | Navigation, services, Instagram, admin link                |

## Admin Panel Pages
| Page            | URL                      | What you can do                        |
|-----------------|--------------------------|----------------------------------------|
| Dashboard       | /admin                   | See stats + recent bookings at a glance|
| Contacts        | /admin/contacts          | View bookings, update status           |
| Newsletter      | /admin/newsletter        | See all subscriber emails              |
| Events          | /admin/events            | Add/remove events, send broadcast      |
| Reviews         | /admin/testimonials      | Approve/reject public + add manually   |
| Email Settings  | /admin/email-settings    | Gmail config, test email, toggles      |

## API Endpoints
| Method | URL             | Purpose                                  |
|--------|-----------------|------------------------------------------|
| POST   | /api/contact    | Submit booking form                      |
| POST   | /api/newsletter | Subscribe to newsletter                  |
| POST   | /api/review     | Submit a public visitor review           |
| GET    | /api/reviews    | Get all approved reviews (JSON)          |

## Review Flow (End-to-End)
```
Visitor fills review form
        ↓
POST /api/review  →  saved to DB as is_active=0 (pending)
        ↓
Admin sees 🔔 in Admin → Reviews
        ↓
Admin clicks Approve  →  is_active=1  →  appears on website
        OR
Admin clicks Reject   →  deleted from DB forever
        ↓
Frontend polls /api/reviews every 60s — new cards appear without page reload
```

## Database Tables
| Table           | What it stores                                             |
|-----------------|------------------------------------------------------------|
| contacts        | Booking form submissions + status                          |
| newsletter      | Subscriber email addresses                                 |
| events          | Events with date, location, Google Form URL, featured flag |
| testimonials    | Reviews (admin-added + public) with rating, source, status |
| admin_users     | Admin username + hashed password                           |
| email_settings  | Gmail credentials + notification toggle flags              |

---

*Built for Anand Vrindavan Das — Director SRIJAN · Life Coach · Speaker*
