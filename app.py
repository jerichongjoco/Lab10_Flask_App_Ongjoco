import os
from flask import Flask, render_template, redirect, url_for, request, flash
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from forms import RegisterForm, LoginForm, StudentForm
from models import db, User, Student

app = Flask(__name__, instance_relative_config=True)

# App & Database Configuration
app.config['SECRET_KEY'] = 'my-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(app.instance_path, 'app.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Upload Configuration for Profile Pictures
app.config['UPLOAD_FOLDER'] = os.path.join(app.static_folder, 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# Initialize Extensions
db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


# Public Pages
@app.route('/')
def home():
    return render_template('home.html')


@app.route('/about')
def about():
    return render_template('about.html')


@app.route('/contact')
def contact():
    return render_template('contact.html')


# Authentication Routes
@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        existing_user = User.query.filter_by(email=form.email.data.strip()).first()
        if existing_user:
            flash("Email already registered.")
            return redirect(url_for('register'))

        hashed_pw = generate_password_hash(form.password.data)
        user = User(
            email=form.email.data.strip(),
            password=hashed_pw,
            role=form.role.data
        )
        db.session.add(user)
        db.session.commit()
        flash("Registration successful! Please log in.")
        return redirect(url_for('login'))
    return render_template('register.html', form=form)


@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.strip()).first()
        if user and check_password_hash(user.password, form.password.data):
            login_user(user)
            flash("Logged in successfully.")
            return redirect(url_for('students'))
        flash("Invalid email or password.")
    return render_template('login.html', form=form)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash("You have been logged out.")
    return redirect(url_for('home'))


# Profile Management (Display Name + Image Upload)
@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        display_name = request.form.get('display_name', '').strip()
        if display_name:
            current_user.display_name = display_name

        if 'profile_img' in request.files:
            file = request.files['profile_img']
            if file and file.filename != '':
                if not allowed_file(file.filename):
                    flash("Invalid file format. Only PNG, JPG, and JPEG are allowed.")
                    return redirect(url_for('profile'))

                os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
                filename = secure_filename(file.filename)
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                current_user.image_filename = filename

        db.session.commit()
        flash("Profile updated successfully!")
        return redirect(url_for('profile'))

    return render_template('profile.html', user=current_user)


# Role-Based Student Management Routes
@app.route('/students', methods=['GET', 'POST'])
@login_required
def students():
    form = StudentForm()
    if request.method == 'POST':
        if current_user.role != 'admin':
            flash("Admin access required to add students.")
            return redirect(url_for('students'))

        if form.validate_on_submit():
            student_email = form.email.data.strip()
            if Student.query.filter_by(email=student_email).first():
                flash("A student with that email already exists.")
                return redirect(url_for('students'))

            new_student = Student(
                full_name=form.full_name.data.strip(),
                email=student_email,
                course=form.course.data.strip()
            )
            db.session.add(new_student)
            db.session.commit()
            flash("Student added successfully!")
            return redirect(url_for('students'))

    student_list = Student.query.order_by(Student.full_name).all()
    return render_template('students.html', students=student_list, form=form)


@app.route('/delete-student/<int:id>')
@login_required
def delete_student(id):
    if current_user.role != 'admin':
        flash("Admin access required to delete students.")
        return redirect(url_for('students'))

    student = db.get_or_404(Student, id)
    db.session.delete(student)
    db.session.commit()
    flash("Student deleted.")
    return redirect(url_for('students'))


# Custom 404 Handler
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404


# Ensure instance and upload folders exist and initialize tables
os.makedirs(app.instance_path, exist_ok=True)
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True)