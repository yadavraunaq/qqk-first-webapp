from flask import Flask,render_template,url_for,request,redirect
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test.db'
db = SQLAlchemy(app)

class tasklist(db.Model):
    id = db.Column(db.Integer,primary_key=True)
    content = db.Column(db.String(200), nullable = False)
    date_created = db.Column(db.DateTime, default=datetime.now)

    def __repr__(self):
        return f"Task {self.id}"

# --- DATABASE CREATION LOGIC ---
# This block checks if the DB exists and creates it within the app context
with app.app_context():
    if not os.path.exists('./instance/test.db'): # Flask-SQLAlchemy usually puts sqlite in an 'instance' folder
        db.create_all()
        print("Database created!")
    else:
        print("Database already exists. Skipping creation.")
# -------------------------------

@app.route('/',methods=['POST','GET'])
def index():
    if request.method=='POST':
        task_content = request.form['content'] #Pass the id of the input to get that input
        new_task = tasklist(content=task_content)

        try:
            db.session.add(new_task)
            db.session.commit()
            return redirect('/')
        except:
            return "There was an issue trying to add a task to database"
    else:
        tasks = tasklist.query.order_by(tasklist.date_created).all()
        return render_template('index.html',tasks=tasks)

@app.route('/delete/<int:id>')
def delete(id):
    task_to_delete = tasklist.query.get_or_404(id)
    try:
        db.session.delete(task_to_delete)         
        db.session.commit()
        return redirect('/')
    except:
        print("There was an issue deleting the task")
@app.route('/update/<int:id>',methods=['POST','GET'])
def update(id):
    task_to_update = tasklist.query.get_or_404(id)
    if request.method == 'POST':
        try:
            task_to_update.content = request.form['content']
            db.session.commit()
            return redirect('/')
        except:
            return f"There was an error trying to update the task {task_to_update.id}"
    else:
        return render_template('update.html',task=task_to_update)


if __name__=="__main__":
    app.run(debug=True)


