from flask import Flask, render_template, request, redirect, url_for
from pymongo import MongoClient

app = Flask(__name__)
client = MongoClient("mongodb+srv://SadhanaD:sadhana_2008@cluster0.xdhurkz.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0")
db = client["polling_db"]
polls = db.polls

@app.route('/')
def index():
    all_polls = list(polls.find())
    return render_template('index.html', polls=all_polls)

@app.route('/poll/<poll_id>', methods=['GET', 'POST'])
def poll_page(poll_id):
    poll = polls.find_one({"_id": poll_id})
    if request.method == 'POST':
        choice = int(request.form['option'])
        poll['votes'][choice] += 1
        polls.update_one({"_id": poll_id}, {"$set": {"votes": poll['votes']}})
        return redirect(url_for('results', poll_id=poll_id))
    return render_template('poll.html', poll=poll)

@app.route('/results/<poll_id>')
def results(poll_id):
    poll = polls.find_one({"_id": poll_id})
    total_votes = sum(poll['votes'])
    percentages = []
    for v in poll['votes']:
        percent = (v / total_votes * 100) if total_votes > 0 else 0
        percentages.append(round(percent, 2))
    return render_template('results.html', poll=poll, percentages=percentages, total=total_votes,zip=zip)

@app.route('/admin/create', methods=['GET', 'POST'])
def create_poll():
    if request.method == 'POST':
        question = request.form['question']
        options = request.form.getlist('options')
        options = [opt for opt in options if opt.strip() != ""]
        votes = [0] * len(options)
        polls.insert_one({"_id": question, "question": question, "options": options, "votes": votes})
        return redirect(url_for('index'))
    return render_template('create_poll.html')

if __name__ == '__main__':
    app.run(debug=True)