from flask import Flask, redirect, render_template, request, session,url_for
import random
from flask_mail import Mail, Message
from itsdangerous import URLSafeTimedSerializer,SignatureExpired

app = Flask(__name__)
app.secret_key = "notes@22"
s= URLSafeTimedSerializer(app.secret_key)

twostep_verification = True

# -----------------------------
# Generate OTP
# -----------------------------
def generate_otp():
    return str(random.randint(100000, 999999))

# -----------------------------
# Flask-Mail Configuration
# -----------------------------
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USE_SSL'] = False
app.config['MAIL_USERNAME'] = 'te.sravani99@gmail.com'
app.config['MAIL_PASSWORD'] = 'xhvr quwi ycux oqxq'
app.config['MAIL_DEFAULT_SENDER'] = 'upavitra2005@gmail.com'

mail = Mail(app)

# -----------------------------
# Send OTP Email
# -----------------------------
def send_otp_email(name, email, otp):
    try:
        msg = Message(
            subject="OTP Verification",
            recipients=[email]
        )

        msg.body = f"""
Hello {name},

Welcome to Notes Management System.

Your One-Time Password (OTP) is:{otp}

This OTP is valid for one login only.

Thank you.
"""

        mail.send(msg)
        print("OTP Email Sent Successfully!")
        return True

    except Exception as e:
        print("Error sending OTP:", e)
        return False

# -----------------------------
# Dummy User Database
# -----------------------------
data = {
    "admin@gmail.com": "admin123",
    "pavitra@gmail.com": "pavitra123",
    "upavitra2005@gmail.com": "12345"
}

# -----------------------------
# Login
# -----------------------------
@app.route('/', methods=['GET', 'POST'])
def login():

    if request.method == 'GET':
        return render_template('login.html')

    email = request.form['email']
    password = request.form['password']

    if email in data and data[email] == password:

        if twostep_verification:

            otp = generate_otp()

            session['otp'] = otp
            session['email'] = email

            if send_otp_email("User", email, otp):
                return redirect('/otpverify')
            else:
                return render_template(
                    'login.html',
                    error="Unable to send OTP. Please check your mail configuration."
                )

        return redirect('/dashboard')

    return render_template(
        'login.html',
        error="Invalid email or password"
    )

# -----------------------------
# Register
# -----------------------------
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'GET':
        return render_template('register.html')

    username = request.form['username']
    email = request.form['email']
    password = request.form['password']

    if email not in data:
        data[email] = password
        return redirect('/')

    return render_template(
        'register.html',
        error="Email already exists"
    )

# -----------------------------
# Forgot Password
# -----------------------------
@app.route('/forgotpassword', methods=['GET','POST'])
def forgotpassword():
    if request.method=='GET':
        return render_template('forgotpassword.html')
    else:
        email=request.form.get("Email")

        if email in data:
            session['email']=email

            token=s.dumps(email, salt='password-reset-salt')

            reset_url=url_for('resetpassword',token=token, _external=True)

            msg=Message('Password reset request',recipients=[email])
            msg.body=f'click the link to reset the password {reset_url}\nThis link will expire in 1 minute'
            mail.send(msg)

            return render_template('forgotpassword.html',info="Link send to the email, Please check")
        return render_template('forgotpassword.html',info='Email is not registered')
    

# -----------------------------
# Reset Password
# -----------------------------
@app.route('/resetpassword/<token>',methods=['GET','POST'])
def resetpassword(token):
    '''
    try:
        email=s.loads(token,salt='password-reset-salt',max_age=3600)
    except SignatureExpired:
        return render_template('resetpassword.html', error="Token has expired.")
        '''

    if request.method=='GET':
        return render_template('resetpassword.html')
    else:
        newpassword=request.form.get('password')
        confirmpassword=request.form.get('Cpassword')
        print()
        if newpassword==confirmpassword:
            email=session.get('email')
            data[email]=newpassword
            session.pop('email',None)
            return redirect(url_for('login'))
        else:
            return render_template('resetpassword.html', info="Passwords do not match.") 

# -----------------------------
# OTP Verification
# -----------------------------
@app.route('/otpverify', methods=['GET', 'POST'])
def otpverify():

    if request.method == 'GET':
        return render_template('otpverify.html')
    else:
        entered_otp = request.form.get('otp')
        if entered_otp == session.get('otp'):
            session.pop('otp', None)
            return redirect('/dashboard')

        return render_template( 'otpverify.html', error="Invalid OTP"
)

# -----------------------------
# Dashboard
# -----------------------------
@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

# -----------------------------
# Test Mail Route
# -----------------------------
@app.route('/testmail')
def testmail():
    try:
        msg = Message(
            subject="Flask Mail Test",
            recipients=["upavitra2005@gmail.com"]
        )
        msg.body = "Congratulations! Flask-Mail is working successfully."

        mail.send(msg)

        return "Mail Sent Successfully!"

    except Exception as e:
        return f"Error: {e}"

# -----------------------------
# Run Application
# -----------------------------
if __name__ == '__main__':
    app.run(debug=True)