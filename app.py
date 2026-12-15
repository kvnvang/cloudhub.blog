from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# Database Config
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cloudhub.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# User model
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), nullable=False)
    
    # one user to many post & comments
    posts = db.relationship('Post', backref='user', lazy=True)
    comments = db.relationship('Comment', backref='user', lazy=True)
    
# Post
class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    content = db.Column(db.String(5000), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    comments = db.relationship('Comment', backref='post', lazy=True)

# Comments?
class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    post_id = db.Column(db.Integer, db.ForeignKey('post.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

# database
with app.app_context():
    db.create_all()

# Flask app routes htmls
@app.route('/')
def home():
    return render_template("index.html")

@app.route('/posts')
def posts():
    users = User.query.all()
    posts = Post.query.all()
    return render_template("posts.html", users=users, posts=posts)

# Create post
@app.route('/create_posts', methods=['POST'])
def create_post():
    new_post = Post(
        title=request.form.get('title'),
        content=request.form.get('content'),
        user_id=request.form.get('user_id')
    )
    db.session.add(new_post)
    db.session.commit()
    return redirect(url_for('view_post', id=new_post.id)) 

# View individual post
@app.route('/posts/<int:id>')
def view_post(id):
    post = Post.query.get_or_404(id)
    users = User.query.all()
    return render_template("view_post.html", post=post, users=users)

# Edit Post
@app.route('/posts/edit/<int:id>', methods=['GET', 'POST'])
def edit_post(id):
    post = Post.query.get_or_404(id)
    users = User.query.all()

    if request.method == 'POST':
        post.title = request.form.get('title')
        post.content = request.form.get('content')
        post.user_id = request.form.get('user_id')
        db.session.commit()
        return redirect(url_for('view_post', id=post.id))

    return render_template("edit_post.html", post=post, users=users)

# Delete Post
@app.route('/posts/delete/<int:id>', methods=['POST'])
def delete_post(id):
    post = Post.query.get_or_404(id)
    if post.comments:
        return redirect(url_for('view_post', id=post.id))
    db.session.delete(post)
    db.session.commit()
    return redirect(url_for('posts'))

# creat comment
@app.route('/comments/create/<int:id>', methods=['POST'])
def create_comment(id):
    new_comment = Comment(
        title=request.form.get('title'),
        post_id=id,
        user_id=request.form.get('user_id')
    )
    db.session.add(new_comment)
    db.session.commit()
    return redirect(url_for('view_post', id=id))

# Edit comment
@app.route('/comments/edit/<int:id>', methods=['GET', 'POST'])
def edit_comment(id):
    comment = Comment.query.get_or_404(id)
    if request.method == 'POST':
        comment.title = request.form.get('title')
        db.session.commit()
        return redirect(url_for('view_post', id=comment.post_id))
    
    return render_template("edit_comment.html", comment=comment)

# Delete Commen
@app.route('/comments/delete/<int:id>', methods=['POST'])
def delete_comment(id):
    comment = Comment.query.get_or_404(id)
    post_id = comment.post_id
    db.session.delete(comment)
    db.session.commit()
    return redirect(url_for('view_post', id=post_id))

# View users
@app.route('/users')
def users():
    users= User.query.all()
    return render_template("users.html", users=users)

# Create user
@app.route('/create_user', methods=['POST'])
def create_user():
    new_user = User(username=request.form.get('username'))
    db.session.add(new_user)
    db.session.commit()
    return redirect(url_for('users'))

# Edit User
@app.route('/users/edit/<int:id>', methods=['GET', 'POST'])
def edit_user(id):
    user = User.query.get_or_404(id)
    if request.method == 'POST':
        user.username = request.form.get('username')
        db.session.commit()
        return redirect(url_for('users'))
    return render_template("edit_user.html", user=user)

# Delete User
@app.route('/users/delete/<int:id>', methods=['POST'])
def delete_user(id):
    user = User.query.get_or_404(id)
    if user.posts or user.comments:
        return redirect(url_for('users'))
    db.session.delete(user)
    db.session.commit()
    return redirect(url_for('users'))

@app.route('/portfolio')
def portfolio():
    return render_template("portfolio.html")