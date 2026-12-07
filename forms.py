from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField
from wtforms.validators import InputRequired, Email, Length


class RegisterForm(FlaskForm):
    email = StringField('Email', validators=[InputRequired(), Email(), Length(max=50)])
    password = PasswordField('Password', validators=[InputRequired(), Length(min=4)])
    role = SelectField(
        'Role',
        choices=[('viewer', 'Viewer (Read-Only)'), ('admin', 'Admin (Add/Delete Students)')],
        default='viewer'
    )
    submit = SubmitField('Register')


class LoginForm(FlaskForm):
    email = StringField('Email', validators=[InputRequired(), Email()])
    password = PasswordField('Password', validators=[InputRequired()])
    submit = SubmitField('Login')


class StudentForm(FlaskForm):
    full_name = StringField('Full Name', validators=[InputRequired(), Length(max=150)])
    email = StringField('Email', validators=[InputRequired(), Email(), Length(max=150)])
    course = StringField('Course', validators=[InputRequired(), Length(max=100)])
    submit = SubmitField('Add Student')