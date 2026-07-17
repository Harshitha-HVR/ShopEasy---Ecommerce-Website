import os
from werkzeug.utils import secure_filename
from flask import session
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user

app = Flask(__name__)

UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

app.config['SECRET_KEY'] = 'ecommerce123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'

# Database

db = SQLAlchemy(app)

# Login Manager

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# User Model

class User(UserMixin, db.Model):
    
    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(db.String(100))

    password = db.Column(db.String(100))
    
    
# Product Model

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    price = db.Column(db.Integer)
    image = db.Column(db.String(200))
    description = db.Column(db.String(500))
    category = db.Column(db.String(100))

@login_manager.user_loader

def load_user(user_id):
    return User.query.get(int(user_id))

# ORDER MODEL

class Order(db.Model):
    
    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(db.String(100))

    product_name = db.Column(db.String(100))

    price = db.Column(db.Integer)

    image = db.Column(db.String(200))

    full_name = db.Column(db.String(100))

    phone = db.Column(db.String(20))

    address = db.Column(db.String(300))

    city = db.Column(db.String(100))

    state = db.Column(db.String(100))

    pincode = db.Column(db.String(20))

    payment_method = db.Column(db.String(50))
    
# FRONT PAGE

@app.route('/')
def front():

    return render_template('front.html')

# Home Page

@app.route('/home')
@login_required
def home():

    search = request.args.get('search')

    if search:

        products = Product.query.filter(
            (Product.name.contains(search)) |
            (Product.category.contains(search))
        ).all()

    else:

        products = Product.query.all()

    return render_template(
        'index.html',
        products=products
    )

# Register

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = User(username=username, password=password)
        db.session.add(user)
        db.session.commit()

        flash('Registration Successful')
        return redirect(url_for('login'))

    return render_template('register.html')

# Login

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(username=username, password=password).first()

        if user:
            login_user(user)
            return redirect(url_for('home'))
        else:
            flash('Invalid Credentials')

    return render_template('login.html')
    
# ADD PRODUCT

@app.route('/add_product', methods=['GET', 'POST'])
def add_product():

    if request.method == 'POST':

        name = request.form['name']
        price = request.form['price']
        description = request.form['description']
        category = request.form['category']

        image = request.files['image']

        filename = secure_filename(image.filename)

        image_path = os.path.join(
            app.config['UPLOAD_FOLDER'],
            filename
        )

        image.save(image_path)

        product = Product(
            name=name,
            price=price,
            image='static/uploads/' + filename,
            description=description,
            category=category
        )

        db.session.add(product)
        db.session.commit()

        flash('Product Added Successfully')

        return redirect('/admin_dashboard')

    return render_template('add_product.html')

# DELETE PRODUCT

@app.route('/delete_product/<int:id>')
def delete_product(id):

    product = Product.query.get(id)

    if product:

        db.session.delete(product)
        db.session.commit()

        flash('Product Deleted Successfully')

    return redirect('/admin_dashboard')

# EDIT PRODUCT

@app.route('/edit_product/<int:id>', methods=['GET', 'POST'])
def edit_product(id):

    product = Product.query.get(id)

    if request.method == 'POST':

        product.name = request.form['name']
        product.price = request.form['price']
        product.description = request.form['description']
        product.category = request.form['category']

        image = request.files['image']

        if image and image.filename != '':

            filename = secure_filename(image.filename)

            image_path = os.path.join(
                app.config['UPLOAD_FOLDER'],
                filename
            )

            image.save(image_path)

            product.image = 'static/uploads/' + filename

        db.session.commit()

        flash('Product Updated Successfully')

        return redirect('/admin_dashboard')

    return render_template(
        'edit_product.html',
        product=product
    )

# Logout

@app.route('/logout')
@login_required

def logout():
    logout_user()
    return redirect(url_for('home'))

# ADMIN LOGIN

@app.route('/admin', methods=['GET', 'POST'])
def admin():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        if email == "admin@gmail.com" and password == "admin123":

            session['admin'] = True

            return redirect('/admin_dashboard')

        else:
            flash("Invalid Admin Credentials")

    return render_template('admin.html')

# ADMIN DASHBOARD

@app.route('/admin_dashboard', methods=['GET', 'POST'])
def admin_dashboard():

    if 'admin' not in session:
        return redirect('/admin')

    if request.method == 'POST':

        name = request.form['name']
        price = request.form['price']
        image = request.form['image']
        description = request.form['description']

        product = Product(
            name=name,
            price=price,
            image=image,
            description=description
        )

        db.session.add(product)
        db.session.commit()

        flash('Product Added Successfully')

    products = Product.query.all()

    return render_template(
        'admin_dashboard.html',
        products=products
    )

# ADMIN LOGOUT

@app.route('/admin_logout')
def admin_logout():

    session.pop('admin', None)

    return redirect('/')

# Product Details

@app.route('/product/<int:id>')
def product(id):
    product = Product.query.get(id)
    return render_template('product.html', product=product)

# Add To Cart

@app.route('/add_to_cart/<int:id>')
def add_to_cart(id):
    product = Product.query.get(id)

    if 'cart' not in session:
        session['cart'] = []

    session['cart'].append({
        'id': product.id,
        'name': product.name,
        'price': product.price,
        'image': product.image
    })

    session.modified = True

    flash('Product Added To Cart')

    return redirect(url_for('home'))

# Cart Page

@app.route('/cart')
def cart():
    cart_items = session.get('cart', [])

    total = sum(item['price'] for item in cart_items)

    return render_template('cart.html', cart=cart_items, total=total)

# Remove Item From Cart

@app.route('/remove_from_cart/<int:index>')
def remove_from_cart(index):
    cart = session.get('cart', [])

    if 0 <= index < len(cart):
        cart.pop(index)
        session['cart'] = cart
        session.modified = True

    return redirect(url_for('cart'))

# CHECKOUT

@app.route('/checkout', methods=['GET', 'POST'])
@login_required

def checkout():

    cart_items = session.get('cart', [])

    total = sum(item['price'] for item in cart_items)

    if request.method == 'POST':

        full_name = request.form['full_name']
        phone = request.form['phone']
        address = request.form['address']
        city = request.form['city']
        state = request.form['state']
        pincode = request.form['pincode']
        payment_method = request.form['payment_method']

        for item in cart_items:

            order = Order(

                username=current_user.username,

                product_name=item['name'],

                price=item['price'],

                image=item['image'],

                full_name=full_name,

                phone=phone,

                address=address,

                city=city,

                state=state,

                pincode=pincode,

                payment_method=payment_method
            )

            db.session.add(order)

        db.session.commit()

        session['cart'] = []

        flash('Order Placed Successfully!')

        return redirect('/orders')

    return render_template(
        'checkout.html',
        total=total
    )
    
# USER ORDERS

@app.route('/orders')
@login_required

def orders():

    user_orders = Order.query.filter_by(
        username=current_user.username
    ).all()

    return render_template(
        'orders.html',
        orders=user_orders
    )
    
# USER PROFILE
    
@app.route('/profile')
@login_required

def profile():

    total_orders = Order.query.count()

    return render_template(
        'profile.html',
        user=current_user,
        total_orders=total_orders
    )
    
# EDIT PROFILE

@app.route('/edit_profile',
methods=['GET', 'POST'])

@login_required

def edit_profile():

    if request.method == 'POST':

        current_user.username = request.form['username']

        current_user.email = request.form['email']

        current_user.contact = request.form['contact']

        current_user.address = request.form['address']

        db.session.commit()

        flash('Profile Updated Successfully')

        return redirect('/profile')

    return render_template(
        'edit_profile.html'
    )
    
if __name__ == '__main__':
    
    with app.app_context():
        db.create_all()

    app.run(debug=True)