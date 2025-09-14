import os
from flask import Flask, jsonify, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash , check_password_hash
from functools import wraps
from datetime import datetime



app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI']=os.getenv('SQLALCHEMY_DATABASE_URI', 'sqlite:///data.db')
app.config['SQLALCHEMY_TRACK MODIFICATIONS']=os.getenv('SQLALCHEMY_TRACK_MODIFICATION', False)
app.config['SECRET_KEY']=os.getenv('SECRET_KEY', 'laarchatbe')

db = SQLAlchemy(app)

##  models

class User(db.Model):
    __tablename__='user'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(32), unique=True, nullable=False)
    password = db.Column(db.String(512), nullable =False)
    name = db.Column(db.String(64), nullable = True)
    is_admin = db.Column(db.Boolean, default=False)

    def check_password(self,password): 
        return  check_password_hash(self.password,password)
        
    
class Product(db.Model):
    __tablename__ = 'product'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Float, nullable=False)
    man_date = db.Column(db.Date, nullable=False)

    # Define relationship to Category
    category = db.relationship('Category', back_populates='products')
    # define relationship to Cart
    # carts = db.relationship('Cart', backref='product', lazy=True)

    def to_json(self):
        return {
            'id': self.id,
            'name': self.name,
            'category_id': self.category_id,
            'quantity': self.quantity,
            'price': self.price,
            'man_date': self.man_date
        }

class Category(db.Model):
    __tablename__ = 'category'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), nullable=False)

    # Corrected relationship: use capital 'Product'
    products = db.relationship('Product', back_populates='category', lazy=True)
    
    
class Cart(db.Model):
    # __tablename__='model'
    id = db.Column(db.Integer,primary_key=True)
    product_id = db.Column(db.Integer,db.ForeignKey('product.id'), nullable =False)
    quantity = db.Column(db.Integer, nullable =False)
    

class Order(db.Model):
    # __tablename__='order'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id')) 
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'))
    quantity = db.Column(db.Integer)
    price = db.Column(db.Float)
    datetime = db.Column(db.DateTime)
   
## create database if it doesn't exist
with app.app_context():
    db.create_all()

with app.app_context():
    if not User.query.filter_by(username='admin').first():
        admin = User(username='admin', password=generate_password_hash('admin'), name='Administrator', is_admin=True)
        db.session.add(admin)
        db.session.commit()    


def auth_required(func):
    @wraps(func)
    def inner(*args, **kwargs):
        if not session.get('user_id'):
            flash('Please log in to continue.')
            return redirect(url_for('login'))
        return func(*args, **kwargs)
    return inner

def admin_required(func):
    @wraps(func)
    def inner(*args, **kwargs):
        if not session.get('user_id'):
            flash('Please log in to continue.')
            return redirect(url_for('login'))
        user = User.query.get(session['user_id'])
        if not user.is_admin:
            flash('You are not authorise to veiw this page.')
            return redirect(url_for('index'))
        return func(*args, **kwargs)
    return inner


# Route functions



@app.route('/')
@auth_required
def index():
    if not session['user_id']:
        redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    if not user:
        session.pop('user_id', None)
        return redirect(url_for('login'))
    if user.is_admin:
        return redirect(url_for('admin'))
    else:
        categories=Category.query.all()
        data = {}
        for category in categories:
            data[category.name] = [product.to_json() for product in category.products]
            
        return render_template('index.html', user=user, categories=data)

@app.route('/login')
def login():
    # session.clear()
    return render_template('login.html')

@app.route('/login', methods=['post'])
def login_post():
    username = request.form.get('username')
    password = request.form.get('password')
    if username == '' or password == '':
        flash('username or password can not be empty')
        return redirect(url_for('login'))
    user = User.query.filter_by(username=username).first()
    if not user or not user.check_password(password):
        flash('Invalid username or password')
        return redirect(url_for('login'))
    session['user_id'] = user.id
    flash('Logged in successfully')
    return redirect(url_for('index'))

@app.route('/admin')
@admin_required
def admin():
    user = User.query.get(session.get('user_id'))
    if not user.is_admin:     
        flash('you are not authorized to veiw this page.')
        return redirect(url_for('index'))
    else:
        return render_template('admin.html', user=user , categories=Category.query.all())
    
    
    
@app.route('/profile')
@auth_required
def profile():
    user = User.query.get(session['user_id'])
    return render_template('profile.html', user=user)

@app.route('/profile', methods=['post'])
@auth_required
def profile_post():
    user=User.query.get(session['user_id'])
    name = request.form.get('name')
    username = request.form.get('username')

    if username == '':
        flash('username can not be empty')
        return redirect(url_for('profile'))
    if user.query.filter_by(username = username).first() and user.username != username:
        flash('Username already taken')
        return redirect(url_for('profile'))
    user.name = name
    user.username = username
    db.session.commit()
    flash('Profile updated successfully.')
    return redirect(url_for('profile'))



@app.route('/register')
def register():
    return render_template('register.html')

@app.route('/edit_profile', methods=['post'])
def edit_profile():
    user= User.query.get(session['user_id'])
    username= request.form.get('username')
    name= request.form.get('name')
    if username == '' or name == '':
        flash('username or name can not be empty')
        return redirect(url_for('profile'))
    if User.query.filter_by(username=username).first() and user.username != username:
        flash('username already taken')
        return redirect(url_for('profile'))
    user.username = username
    user.name = name
    db.session.commit()
    flash('profile updated succesfully')
    return redirect(url_for('profile'))



@app.route('/Change_Password', methods=['get','post'])
def Change_Password():
    user = User.query.get(session.get('user_id'))
    
    if not user:
        flash('user does not found')
        return redirect(url_for('profile'))
    
    old_password = request.form.get('old_password')
    new_password = request.form.get('new_password')

    
    if not old_password or not new_password:
        flash('Password fields cannot be empty.')
        return redirect(url_for('profile'))
    if not check_password_hash(user.password, old_password):
        flash('invalid old password')
        return redirect(url_for('profile'))
    
    hashed_password = generate_password_hash(new_password)
    user.password = hashed_password
    db.session.commit()
    flash ('password changed sussesfully')
    return redirect(url_for('profile'))



@app.route('/register', methods=['post'])
def register_post():
    username = request.form.get('username')
    password = request.form.get('password')
    name = request.form.get('name')
    if username == '' or password == '':
        flash('username or password can not be empty')
        return redirect(url_for('register'))
    if User.query.filter_by(username=username).first():
        flash('user with this username already exist. Please choose any other username')
        return redirect(url_for('register'))
    hashed_password = generate_password_hash(password)
    user = User(username=username, password=hashed_password, name=name)
    db.session.add(user)
    db.session.commit()
    flash('user has succesfully registered')
    return redirect(url_for('login'))


@app.route('/logout')
def logout():
    session.pop('user_id')
    flash('You have been logged out.', 'success')
    return redirect(url_for('index'))






@app.route('/orders')
@auth_required
def orders():
    user = User.query.get(session['user_id'])
    orders = Order.query.filter_by(user_id=user.id).all()
    if not orders:
        flash('You have no orders yet.')
        return render_template('order.html', orders=[], total=0)

    data = []
    total = 0
    for order in orders:
        product = Product.query.get(order.product_id)
        if product:
            order_data = {
                
                'product_id': product.id,
                'name': product.name,
                'category': product.category.name if product.category else '',
                'quantity': order.quantity,
                'price': order.price,
                'man_date': product.man_date,
                'order_datetime': order.datetime
            }
            data.append(order_data)
            total += order.price

    return render_template('order.html', orders=data, total=total)


@app.route('/category/add')
@admin_required
def add_category():
    return render_template('categories/add.html',user=User.query.get(session['user_id']))

@app.route('/category/add',methods=['post'])
@admin_required
def add_category_post():
    name = request.form.get('name')
    if name == "":
        flash('category name cannot be empty')
        return redirect(url_for('add_category'))
    if len(name) > 64:
        flash('category name can not be greater than 64 characters')
        return redirect(url_for('add_category'))
    name=Category(name=name)
    db.session.add(name)
    db.session.commit()
    flash('category added succesfully')
    return redirect(url_for('admin'))

@app.route('/category/<int:id>/show')
@admin_required
def show_category(id):
    category=Category.query.get(id)
    products = Product.query.filter_by(category=category).all()
    user = User.query.get(session['user_id'])
    return render_template('categories/show.html',user=user,category=category, products=products)

@app.route('/category/<int:id>/add-product')
@admin_required
def add_product(id):
    category = Category.query.get(id)
    user = User.query.get(session['user_id'])
    categories = Category.query.all()
    return render_template('products/add.html', 
                           user=user, category=category, 
                           categories=categories,
                           )

@app.route('/category/<int:id>/add-product', methods=['post'])
@admin_required
def add_product_post(id):
    category = Category.query.get(id)
    user = User.query.get(session.get('user_id'))
    name = request.form.get('name')
    price = request.form.get('price')
    quantity = request.form.get('quantity', 0)
    manufacture_date = request.form.get('manufacture_date', datetime.now())
    manufacture_date = datetime.strptime(manufacture_date, '%Y-%m-%d')

    try:
        price = float(price)
    except ValueError:
        flash('Invalid price format.')
        return redirect(url_for('add_product'))
    if name == '' or price == '':
        flash('Product name and price cannot be empty.')
        return redirect(url_for('add_product'))
    product = Product(name=name, price=price, category=category, quantity=quantity, man_date=manufacture_date)
    db.session.add(product)
    db.session.commit()
    flash('Product added successfully.')
    return redirect(url_for('show_category', id=category.id, manufacture_date=manufacture_date, quantity=quantity))

@app.route('/product/<int:id>/edit')
@admin_required
def edit_product(id):
    product = Product.query.get(id)
    user = User.query.get(session.get('user_id'))
    return render_template('products/edit.html', user=user, product=product, categories=Category.query.all())

@app.route('/product/<int:id>/edit', methods=['post'])
@admin_required
def edit_product_post(id):
    product = Product.query.get(id)
    category = Category.query.get(product.category_id)
    name = request.form.get('name')
    price = request.form.get('price')
    quantity = request.form.get('quantity')
    manufacture_date = request.form.get('manufacture_date')
    print(manufacture_date)
    try:
        manufacture_date = datetime.strptime(manufacture_date, '%Y-%m-%d')
    except TypeError:
        return "Date format is invalid."

    try:
        price = float(price)

    except ValueError:
        flash('Invalid price format.')
        return redirect(url_for('add_product'))
    if name == '' or price == '' or quantity == '' :
        flash('Product name and price cannot be empty.')
        return redirect(url_for('edit_product'))
    product.name = name
    product.price = price
    product.quantity = quantity
    product.man_date = manufacture_date
    categories = Category.query.all()
    print(category.id, name, price, quantity, manufacture_date)
    # product = Product(name=name, price=price, category=category, quantity=quantity, man_date=manufacture_date)
    db.session.add(product)
    db.session.commit()
    flash('Product updated successfully.')
    return redirect(url_for('show_category',product=product, categories=categories, id=category.id, manufacture_date=manufacture_date, quantity=quantity))

@app.route('/product/<int:id>/delete')
@admin_required
def delete_product(id):
    product = Product.query.get(id)
    user = User.query.get(session['user_id'])
    if not product:
       flash('Product does not exist.')
       return redirect(url_for('admin'))
    return render_template('products/delete.html', user=user, product=product)

@app.route('/product/<int:id>/delete', methods=['post'])
@admin_required
def delete_product_post(id):
    product = Product.query.get(id)
    user = User.query.get(session['user_id'])
    if not product:
        flash('Product does not exist.')
        return redirect(url_for('admin'))
    db.session.delete(product)
    db.session.commit()
    flash('Product deleted successfully.')
    return redirect(url_for('show_category', user=user, id=product.id))

@app.route('/category/<int:id>/edit')
@admin_required
def edit_category(id):
    category=Category.query.get(id)
    user = User.query.get(session['user_id'])
    return render_template('categories/edit.html',user=user,category=category)

@app.route('/category/<int:id>/edit', methods=['post'])
@admin_required
def edit_category_post(id):
    category=Category.query.get(id)
    name=request.form.get('name')
    if name=='':
        flash('categories name can not be empty.')
        return redirect(url_for('eidit_category'))
    if len(name) > 64:
        flash('categories name can not be greater than 64 character.')
        return redirect(url_for('eidit_category'))
    category.name=name
    db.session.commit()
    flash ('category added successfully.')
    return redirect(url_for('admin'))

@app.route('/category/<int:id>/delete')
@admin_required
def delete_category(id):
    category=Category.query.get(id)
    user = User.query.get(session['user_id'])
    if not category:
        flash('categories does not exist')
        return redirect(url_for('admin'))
    return render_template('categories/delete.html',user=user,category=category)

@app.route('/category/<int:id>/delete',methods=['post'])
@admin_required
def delete_category_post(id):
    category=Category.query.get(id)
    if not category:
        flash('categories does not exist')
        return redirect(url_for('admin'))
    db.session.delete(category)
    db.session.commit()
    return redirect(url_for('admin'))

@app.route('/add_to_cart/<int:product_id>', methods=['post'])
def add_to_cart(product_id):
    quantity = request.form.get('quantity', 1)
    cart = Cart(product_id=product_id, quantity=quantity)
    db.session.add(cart)
    db.session.commit()
    return redirect(url_for('index'))
    
@app.route('/cart')
def cart():
    carts = Cart.query.all()
    
    if not carts:
        return render_template('cart.html')

    data = []
    total = 0
    for cart_item in carts:
        product = Product.query.get(cart_item.product_id)
        if product:
            product_data = product.to_json()
            product_data['cart_quantity'] = cart_item.quantity  # Add cart quantity
            data.append(product_data)
            total += product_data['price'] * cart_item.quantity
    return render_template('cart.html', cart=data, fT=total)

@app.route('/search', methods=['post'])
def search():
    query = request.form.get('query')
    if not query:
        flash('Search query cannot be empty.')
        return redirect(url_for('index'))
    categories = Category.query.filter(Category.name.ilike(f"%{query}%")).all()
    data = {}
    for category in categories:
        data[category.name] = [product.to_json() for product in category.products]
    products = Product.query.filter(Product.name.ilike(f"%{query}%")).all()
    products_data = [product.to_json() for product in products]
    products_data = []
    for product in products:
        products_data.append(product.to_json())
    return render_template('search_results.html', _products=products_data, categories=data)



@app.route('/checkout', methods=['POST'])
@auth_required
def checkout():
    user_id = session.get('user_id')
    carts = Cart.query.all()
    if not carts:
        flash('Your cart is empty.')
        return redirect(url_for('cart'))

    for cart_item in carts:
        product = Product.query.get(cart_item.product_id)
        if product and product.quantity >= cart_item.quantity:
            order = Order(
                user_id=user_id,
                product_id=product.id,
                quantity=cart_item.quantity,
                price=product.price * cart_item.quantity,
                datetime=datetime.now()
            )
            product.quantity -= cart_item.quantity
            db.session.add(order)
            db.session.delete(cart_item)
        else:
            flash(f"Not enough stock for {product.name}.")
            return redirect(url_for('cart'))

    db.session.commit()
    flash('Your order has been successfully processed!')
    return redirect(url_for('orders'))
    
@app.route('/remove_from_cart/<int:product_id>', methods=['POST'])
@auth_required
def remove_from_cart(product_id):
    # Find the cart item for this product
    cart_item = Cart.query.filter_by(product_id=product_id).first()
    if cart_item:
        db.session.delete(cart_item)
        db.session.commit()
        flash('Product removed from cart.')
        
    else:
        flash('Product not found in cart.')
    return redirect(url_for('cart'))



if __name__ == '__main__':
    app.run(debug=True)