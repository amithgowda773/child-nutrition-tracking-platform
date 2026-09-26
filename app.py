import os
import sys
from datetime import datetime, date
from functools import wraps

from flask import (
    Flask, render_template, request, redirect,
    url_for, flash, session, abort
)

from config import Config
from models import db, User, Child, GrowthRecord

# Initialize Flask application
app = Flask(__name__)
app.config.from_object(Config)

# Initialize SQLAlchemy with app
db.init_app(app)

# -----------------------------------------------------------------------------
# Security & Authentication Helpers
# -----------------------------------------------------------------------------
def login_required(view_func):
    """Decorator to protect routes from unauthenticated access."""
    @wraps(view_func)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please sign in to access your parent dashboard.', 'warning')
            return redirect(url_for('login', next=request.url))
        return view_func(*args, **kwargs)
    return decorated_function


# -----------------------------------------------------------------------------
# Public Routes (Home, Register, Login, Logout)
# -----------------------------------------------------------------------------
@app.route('/')
def index():
    """Home Page with project overview and call to action."""
    return render_template('index.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    """User Registration: Validates inputs, hashes password, saves to DB."""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        phone = request.form.get('phone', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        # Validations
        if not name or not email or not phone or not password or not confirm_password:
            flash('All fields marked with an asterisk (*) are required.', 'danger')
            return render_template('register.html', name=name, email=email, phone=phone)

        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'danger')
            return render_template('register.html', name=name, email=email, phone=phone)

        if password != confirm_password:
            flash('Password and Confirm Password do not match.', 'danger')
            return render_template('register.html', name=name, email=email, phone=phone)

        # Check for duplicate email
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('An account with this email address already exists. Please login.', 'danger')
            return render_template('register.html', name=name, email=email, phone=phone)

        try:
            # Create user and securely hash password using Werkzeug
            new_user = User(
                name=name,
                email=email,
                phone=phone,
                role='parent'
            )
            new_user.set_password(password)

            db.session.add(new_user)
            db.session.commit()

            flash('Registration successful! You may now sign in.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            db.session.rollback()
            flash(f'An error occurred during registration: {str(e)}', 'danger')
            return render_template('register.html', name=name, email=email, phone=phone)

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    """User Login: Verifies credentials and manages Flask session."""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        if not email or not password:
            flash('Please enter both email and password.', 'danger')
            return render_template('login.html', email=email)

        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            # Establish user session
            session['user_id'] = user.id
            session['user_name'] = user.name
            session['user_email'] = user.email
            session['user_role'] = user.role

            flash(f'Welcome back, {user.name}!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('dashboard'))
        else:
            flash('Invalid email address or password. Please try again.', 'danger')
            return render_template('login.html', email=email)

    return render_template('login.html')


@app.route('/logout')
def logout():
    """Logout: Clears user session and redirects to login/home."""
    session.clear()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('login'))


# -----------------------------------------------------------------------------
# Protected Parent Dashboard
# -----------------------------------------------------------------------------
@app.route('/dashboard')
@login_required
def dashboard():
    """Parent Dashboard: Displays stats, recent children, and quick actions."""
    user = db.session.get(User, session['user_id'])
    if not user:
        session.clear()
        return redirect(url_for('login'))

    children = Child.query.filter_by(user_id=user.id).order_by(Child.created_at.desc()).all()
    total_children = len(children)
    total_growth_records = sum(len(c.growth_records) for c in children)

    return render_template(
        'dashboard.html',
        user=user,
        children=children,
        total_children=total_children,
        total_growth_records=total_growth_records
    )


# -----------------------------------------------------------------------------
# Child Profile Management Routes
# -----------------------------------------------------------------------------
@app.route('/children')
@login_required
def children():
    """View all children belonging to the currently logged-in parent."""
    user_children = Child.query.filter_by(user_id=session['user_id']).order_by(Child.created_at.desc()).all()
    return render_template('children.html', children=user_children)


@app.route('/children/add', methods=['GET', 'POST'])
@login_required
def add_child():
    """Add a new child profile linked to the logged-in parent."""
    if request.method == 'POST':
        child_name = request.form.get('child_name', '').strip()
        dob_str = request.form.get('date_of_birth', '').strip()
        gender = request.form.get('gender', '').strip()
        parent_name = request.form.get('parent_name', '').strip()
        address = request.form.get('address', '').strip()
        phone = request.form.get('phone', '').strip()

        if not (child_name and dob_str and gender and parent_name and address and phone):
            flash('All child profile fields are mandatory.', 'danger')
            return render_template(
                'add_child.html',
                child_name=child_name,
                date_of_birth=dob_str,
                gender=gender,
                parent_name=parent_name,
                address=address,
                phone=phone
            )

        try:
            dob = datetime.strptime(dob_str, '%Y-%m-%d').date()
        except ValueError:
            flash('Invalid date format for Date of Birth.', 'danger')
            return render_template('add_child.html', child_name=child_name)

        try:
            child = Child(
                user_id=session['user_id'],
                child_name=child_name,
                date_of_birth=dob,
                gender=gender,
                parent_name=parent_name,
                address=address,
                phone=phone
            )
            db.session.add(child)
            db.session.commit()

            flash(f'Child profile for "{child_name}" created successfully!', 'success')
            return redirect(url_for('children'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error saving child profile: {str(e)}', 'danger')

    return render_template('add_child.html')


@app.route('/children/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_child(id):
    """Edit an existing child profile (user-specific access check)."""
    child = db.session.get(Child, id)
    if not child:
        abort(404)

    # Security check: User can only edit their own children
    if child.user_id != session['user_id']:
        flash('Unauthorized access to child profile.', 'danger')
        return redirect(url_for('children'))

    if request.method == 'POST':
        child_name = request.form.get('child_name', '').strip()
        dob_str = request.form.get('date_of_birth', '').strip()
        gender = request.form.get('gender', '').strip()
        parent_name = request.form.get('parent_name', '').strip()
        address = request.form.get('address', '').strip()
        phone = request.form.get('phone', '').strip()

        if not (child_name and dob_str and gender and parent_name and address and phone):
            flash('All child profile fields are mandatory.', 'danger')
            return render_template('edit_child.html', child=child)

        try:
            child.date_of_birth = datetime.strptime(dob_str, '%Y-%m-%d').date()
        except ValueError:
            flash('Invalid date format for Date of Birth.', 'danger')
            return render_template('edit_child.html', child=child)

        child.child_name = child_name
        child.gender = gender
        child.parent_name = parent_name
        child.address = address
        child.phone = phone

        try:
            db.session.commit()
            flash(f'Child profile for "{child.child_name}" updated successfully.', 'success')
            return redirect(url_for('children'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating profile: {str(e)}', 'danger')

    return render_template('edit_child.html', child=child)


@app.route('/children/delete/<int:id>', methods=['POST'])
@login_required
def delete_child(id):
    """Delete a child profile and cascade delete all growth records."""
    child = db.session.get(Child, id)
    if not child:
        abort(404)

    if child.user_id != session['user_id']:
        flash('Unauthorized attempt to delete child profile.', 'danger')
        return redirect(url_for('children'))

    child_name = child.child_name
    try:
        db.session.delete(child)
        db.session.commit()
        flash(f'Child profile for "{child_name}" and all records have been deleted.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting child profile: {str(e)}', 'danger')

    return redirect(url_for('children'))


# -----------------------------------------------------------------------------
# Growth Record & History Module Routes
# -----------------------------------------------------------------------------
@app.route('/growth/add', methods=['GET', 'POST'])
@login_required
def add_growth():
    """Add a new growth measurement (height, weight, and automated BMI)."""
    user_children = Child.query.filter_by(user_id=session['user_id']).order_by(Child.child_name.asc()).all()
    selected_child_id = request.args.get('child_id', type=int)

    if request.method == 'POST':
        child_id = request.form.get('child_id', type=int)
        record_date_str = request.form.get('record_date', '').strip()
        height_str = request.form.get('height', '').strip()
        weight_str = request.form.get('weight', '').strip()

        if not (child_id and record_date_str and height_str and weight_str):
            flash('All growth record fields are required.', 'danger')
            return render_template(
                'add_growth.html',
                children=user_children,
                selected_child_id=child_id,
                today_date=record_date_str or date.today().strftime('%Y-%m-%d')
            )

        # Security check: Ensure the selected child belongs to the logged-in user
        child = Child.query.filter_by(id=child_id, user_id=session['user_id']).first()
        if not child:
            flash('Invalid child selected or unauthorized access.', 'danger')
            return redirect(url_for('growth_history'))

        try:
            record_date = datetime.strptime(record_date_str, '%Y-%m-%d').date()
            height = float(height_str)
            weight = float(weight_str)

            if height <= 0 or weight <= 0:
                flash('Height and weight must be positive numbers greater than 0.', 'danger')
                return render_template(
                    'add_growth.html',
                    children=user_children,
                    selected_child_id=child_id,
                    today_date=record_date_str
                )

            # Compute BMI
            computed_bmi = GrowthRecord.compute_bmi(height, weight)

            growth = GrowthRecord(
                child_id=child.id,
                record_date=record_date,
                height=height,
                weight=weight,
                bmi=computed_bmi
            )

            db.session.add(growth)
            db.session.commit()

            flash(f'Growth record for {child.child_name} saved! Computed BMI: {computed_bmi}', 'success')
            return redirect(url_for('growth_history', child_id=child.id))

        except ValueError:
            flash('Please enter valid numeric values for height and weight.', 'danger')
        except Exception as e:
            db.session.rollback()
            flash(f'Error saving growth record: {str(e)}', 'danger')

    today_date = date.today().strftime('%Y-%m-%d')
    return render_template(
        'add_growth.html',
        children=user_children,
        selected_child_id=selected_child_id,
        today_date=today_date
    )


@app.route('/growth/history')
@login_required
def growth_history():
    """Growth History: Displays logs and interactive Chart.js growth curves."""
    user_children = Child.query.filter_by(user_id=session['user_id']).order_by(Child.child_name.asc()).all()

    selected_child = None
    child_id = request.args.get('child_id', type=int)

    if child_id:
        selected_child = Child.query.filter_by(id=child_id, user_id=session['user_id']).first()
    elif user_children:
        selected_child = user_children[0]

    records = []
    chart_labels = []
    chart_heights = []
    chart_weights = []
    chart_bmis = []

    if selected_child:
        records = GrowthRecord.query.filter_by(child_id=selected_child.id).order_by(
            GrowthRecord.record_date.asc(), GrowthRecord.id.asc()
        ).all()
        # Count records per date to avoid overlapping chart labels
        date_counts = {}
        for r in records:
            d = r.record_date.strftime('%Y-%m-%d')
            date_counts[d] = date_counts.get(d, 0) + 1

        seen_counts = {}
        for r in records:
            d = r.record_date.strftime('%Y-%m-%d')
            if date_counts[d] > 1:
                seen_counts[d] = seen_counts.get(d, 0) + 1
                chart_labels.append(f"{d} (#{seen_counts[d]})")
            else:
                chart_labels.append(d)
            chart_heights.append(r.height)
            chart_weights.append(r.weight)
            chart_bmis.append(r.bmi)

    return render_template(
        'growth_history.html',
        children=user_children,
        selected_child=selected_child,
        records=records,
        chart_labels=chart_labels,
        chart_heights=chart_heights,
        chart_weights=chart_weights,
        chart_bmis=chart_bmis
    )


@app.route('/growth/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_growth(id):
    """Edit an existing growth record and recalculate BMI."""
    record = db.session.get(GrowthRecord, id)
    if not record:
        abort(404)
    child = db.session.get(Child, record.child_id)
    if not child:
        abort(404)

    # Security check: User can only edit records for their own children
    if child.user_id != session['user_id']:
        flash('Unauthorized access to growth record.', 'danger')
        return redirect(url_for('growth_history'))

    if request.method == 'POST':
        record_date_str = request.form.get('record_date', '').strip()
        height_str = request.form.get('height', '').strip()
        weight_str = request.form.get('weight', '').strip()

        if not (record_date_str and height_str and weight_str):
            flash('All growth record fields are required.', 'danger')
            return render_template('edit_growth.html', record=record, child=child)

        try:
            record_date = datetime.strptime(record_date_str, '%Y-%m-%d').date()
            height = float(height_str)
            weight = float(weight_str)

            if height <= 0 or weight <= 0:
                flash('Height and weight must be positive numbers.', 'danger')
                return render_template('edit_growth.html', record=record, child=child)

            record.record_date = record_date
            record.height = height
            record.weight = weight
            record.bmi = GrowthRecord.compute_bmi(height, weight)

            db.session.commit()
            flash('Growth record updated successfully!', 'success')
            return redirect(url_for('growth_history', child_id=child.id))

        except ValueError:
            flash('Please enter valid numeric values for height and weight.', 'danger')
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating growth record: {str(e)}', 'danger')

    return render_template('edit_growth.html', record=record, child=child)


@app.route('/growth/delete/<int:id>', methods=['POST'])
@login_required
def delete_growth(id):
    """Delete a growth record."""
    record = db.session.get(GrowthRecord, id)
    if not record:
        abort(404)
    child = db.session.get(Child, record.child_id)
    if not child:
        abort(404)

    if child.user_id != session['user_id']:
        flash('Unauthorized attempt to delete growth record.', 'danger')
        return redirect(url_for('growth_history'))

    child_id = child.id
    try:
        db.session.delete(record)
        db.session.commit()
        flash('Growth record deleted successfully.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting record: {str(e)}', 'danger')

    return redirect(url_for('growth_history', child_id=child_id))


# -----------------------------------------------------------------------------
# Database Auto-Creation Helper
# -----------------------------------------------------------------------------
def init_db():
    """Create database tables if they do not already exist."""
    with app.app_context():
        try:
            db.create_all()
            print("INFO: Database tables verified/created successfully.")
        except Exception as err:
            print(f"NOTICE: Could not connect to configured database automatically: {err}")
            print("Make sure your MySQL server (e.g. XAMPP) is running and 'child_nutrition_db' is created,")
            print("or set USE_SQLITE_FALLBACK=True in .env for local offline testing.")


# -----------------------------------------------------------------------------
# Application Entry Point
# -----------------------------------------------------------------------------
if __name__ == '__main__':
    init_db()
    # Run development server
    app.run(debug=True, use_reloader=False, host='127.0.0.1', port=5000)
