from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField, BooleanField, IntegerField
from wtforms.validators import DataRequired, Email, Length

class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6)])
    submit = SubmitField("Login")

class TeacherForm(FlaskForm):
    name = StringField("Name", validators=[DataRequired()])
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[Length(min=6)])
    submit = SubmitField("Save")

class StudentForm(FlaskForm):
    name = StringField("Name", validators=[DataRequired()])
    class_name = StringField("Class", validators=[Length(max=120)])
    submit = SubmitField("Save")

class CourseForm(FlaskForm):
    name = StringField("Course Name", validators=[DataRequired()])
    submit = SubmitField("Save")
