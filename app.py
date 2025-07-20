from flask import Flask, render_template,request,redirect,url_for,session
from models import db, User, ParkingLot, ParkingSpot, Reservation
from datetime import datetime
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os

app = Flask(__name__)


app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///parking_system.db'  
app.config['SECRET_KEY'] = 'SIMHAA' 


db.init_app(app)

def create_admin():
    admin = User.query.filter_by(username='simhaatt').first()
    if not admin:
        admin = User(first_name='simhaa',last_name='TT',username='simhaatt', email='simhaa@gmail.com', password='simhaa2006', role='admin',phone='1234567890', address='123 Admin St, City, Country')
        db.session.add(admin)
        db.session.commit()




@app.route('/')
def home():
    return render_template('home.html')  




@app.route('/user_register', methods=['GET', 'POST'])
def user_register():
    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        vehicle_type = request.form['vehicle_type']
        phone = request.form['phone']
        address = request.form['address']

        
        existing_user = User.query.filter((User.username == username) | (User.email == email)).first()
        if existing_user:
            
            return redirect(url_for('user_login', error='Already registered. Please log in.'))

        new_user = User(first_name=first_name,last_name=last_name,username=username,email=email,password=password,vehicle_type=vehicle_type,phone=phone,address=address)
        db.session.add(new_user)
        db.session.commit()
        return redirect(url_for('user_login'))
    return render_template('user_register.html')

@app.route('/user_login',methods=['GET', 'POST'])
def user_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = User.query.filter_by(username=username, password=password).first()
        if user:
            session['username'] = user.username 
            return redirect(url_for('user_dashboard', username=user.username))
        else:
            return render_template('user_login.html', error='Invalid username or password')
    return render_template('user_login.html')  

@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        admin = User.query.filter_by(username=username, password=password, role='admin').first()
        if admin:
            return redirect(url_for('admin_dashboard'))
        else:
            return render_template('admin_login.html', error='Invalid username or password')
    return render_template('admin_login.html')

@app.route('/admin_dashboard')
def admin_dashboard():
    
    
    return render_template('admin_dashboard.html' )



@app.route('/create_lot', methods=['GET', 'POST'])
def create_lot():
    if request.method == 'POST':
        prime_location_name = request.form['prime_location_name']
        price = request.form['price']
        address = request.form['address']
        pin_code = request.form['pin_code']
        maximum_number_of_spots = int(request.form['maximum_number_of_spots'])

        new_lot = ParkingLot(
            prime_location_name=prime_location_name,
            price=price,
            address=address,
            pin_code=pin_code,
            maximum_number_of_spots=maximum_number_of_spots
        )
        db.session.add(new_lot)
        db.session.commit()

        for _ in range(maximum_number_of_spots):
            spot = ParkingSpot(status='A', lot_id=new_lot.id)
            db.session.add(spot)
        db.session.commit()

        return redirect(url_for('view_lot'))
    return render_template('create_lot.html')


@app.route('/view_lot', methods=['GET', 'POST'])
def view_lot():
    edit_lot_id = request.args.get('edit_lot_id', type=int)
    if request.method == 'POST' and edit_lot_id:
        lot = ParkingLot.query.get_or_404(edit_lot_id)
        lot.prime_location_name = request.form['prime_location_name']
        lot.price = request.form['price']
        lot.address = request.form['address']
        lot.pin_code = request.form['pin_code']
        new_max_spots = int(request.form['maximum_number_of_spots'])
        old_max_spots = lot.maximum_number_of_spots

        lot.maximum_number_of_spots = new_max_spots
        db.session.commit()

        current_spots = lot.spots
        available_spots = [s for s in current_spots if s.status == 'A']

        if new_max_spots > old_max_spots:
           
            for _ in range(new_max_spots - old_max_spots):
                spot = ParkingSpot(status='A', lot_id=lot.id)
                db.session.add(spot)
            db.session.commit()
        elif new_max_spots < old_max_spots:
            
            to_remove = old_max_spots - new_max_spots
            removable_spots = available_spots[:to_remove]
            for spot in removable_spots:
                db.session.delete(spot)
            db.session.commit()

        return redirect(url_for('view_lot'))
    parking_lots = ParkingLot.query.all()
    return render_template('view_lot.html', parking_lots=parking_lots, edit_lot_id=edit_lot_id)

@app.route('/delete_lot/<int:lot_id>', methods=['POST'])
def delete_lot(lot_id):
    lot = ParkingLot.query.get_or_404(lot_id)
    all_empty = all(spot.status == 'A' for spot in lot.spots)
    if all_empty:
        for spot in lot.spots:
            db.session.delete(spot)
        db.session.delete(lot)
        db.session.commit()
    return redirect(url_for('view_lot'))

@app.route('/users')
def users():
    all_users = User.query.all()
    return render_template('users.html', users=all_users)



@app.route('/user_dashboard/<username>', methods=['GET', 'POST'])
def user_dashboard(username):
    user = User.query.filter_by(username=username).first()
    active_reservation = Reservation.query.filter_by(user_id=user.id, leaving_timestamp=None).first()
    parking_lots = ParkingLot.query.all()
    available_lots = [lot for lot in parking_lots if any(spot.status == 'A' for spot in lot.spots)]
    history = Reservation.query.filter_by(user_id=user.id).all()

    if request.method == 'POST':
        if 'release_spot_id' in request.form:
            spot_id = int(request.form['release_spot_id'])
            spot = ParkingSpot.query.get(spot_id)
            spot.status = 'A'
            reservation = Reservation.query.filter_by(user_id=user.id, spot_id=spot_id, leaving_timestamp=None).first()
            if reservation:
                reservation.leaving_timestamp = datetime.now()
                db.session.commit()
        return redirect(url_for('user_dashboard', username=username))

    return render_template(
        'user_dashboard.html',
        user=user,
        available_lots=available_lots,
        active_reservation=active_reservation,
        history=history
    )
    
@app.route('/reserve_spot/<int:lot_id>', methods=['GET', 'POST'])
def reserve_spot(lot_id):
    
    username = session.get('username') or request.args.get('username')
    user = User.query.filter_by(username=username).first()
    lot = ParkingLot.query.get_or_404(lot_id)
    spot = next((s for s in lot.spots if s.status == 'A'), None)
    if not spot:
        return "No available spots", 400

    if request.method == 'POST':
        spot.status = 'O'
        reservation = Reservation(
            user_id=user.id,
            spot_id=spot.id,
            parking_timestamp=datetime.now(),
            parking_cost=lot.price
        )
        db.session.add(reservation)
        db.session.commit()
        return redirect(url_for('user_dashboard', username=user.username))

    return render_template('reserve_spot.html', lot=lot, spot=spot, user=user)






@app.route('/release_spot/<int:spot_id>', methods=['GET', 'POST'])
def release_spot(spot_id):
    spot = ParkingSpot.query.get_or_404(spot_id)
    reservation = Reservation.query.filter_by(spot_id=spot_id, leaving_timestamp=None).first()
    user = reservation.user if reservation else None

    if not reservation:
        
        reservation = Reservation.query.filter_by(spot_id=spot_id).order_by(Reservation.id.desc()).first()
        return render_template('release_spot.html', spot=spot, reservation=reservation, preview=False)

    if request.method == 'POST':
        
        leaving_time = datetime.now()
        reservation.leaving_timestamp = leaving_time
        spot.status = 'A'
        
        total_seconds = int((leaving_time - reservation.parking_timestamp).total_seconds())
        minutes = total_seconds // 60
        reservation.parking_cost = spot.lot.price * minutes
        db.session.commit()
        return redirect(url_for('release_spot', spot_id=spot_id))

    
    preview_leaving_time = datetime.now()
    return render_template('release_spot.html', spot=spot, reservation=reservation, preview=True, preview_leaving_time=preview_leaving_time)

@app.route('/view_history/<int:user_id>')
def view_history(user_id):
    user = User.query.get_or_404(user_id)
    history = Reservation.query.filter_by(user_id=user.id).all()
    return render_template('view_history.html', user=user, history=history)

@app.route('/user_summary_chart/<username>')
def user_summary_chart(username):
    user = User.query.filter_by(username=username).first_or_404()
    history = Reservation.query.filter_by(user_id=user.id).all()

    # Sum payments per spot
    spot_payment = {}
    for r in history:
        if r.leaving_timestamp and r.parking_cost is not None:
            spot_label = f"{r.spot.lot.prime_location_name} - Spot {r.spot.id}"
            spot_payment[spot_label] = spot_payment.get(spot_label, 0) + r.parking_cost

    if not spot_payment:
        spot_labels = ['No Data']
        payments = [0]
    else:
        spot_labels = list(spot_payment.keys())
        payments = list(spot_payment.values())

    plt.figure(figsize=(10,6))
    plt.bar(spot_labels, payments, color='orange')
    plt.xlabel('Parking Spot')
    plt.ylabel('Total Payment (₹)')
    plt.title(f'Total Payment per Spot for {user.username}')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()

    if not os.path.exists('static'):
        os.makedirs('static')

    chart_filename = f'{user.username}_summary_chart.png'
    chart_path = os.path.join('static', chart_filename)
    plt.savefig(chart_path)
    plt.close()

    return render_template('user_summary_chart.html', user=user, chart_filename=chart_filename)


@app.route('/admin_summary_chart')
def admin_user_reservation_chart():
    # Get all users and their reservation counts
    users = User.query.all()
    usernames = []
    reservation_counts = []
    for user in users:
        count = Reservation.query.filter_by(user_id=user.id).count()
        usernames.append(user.username)
        reservation_counts.append(count)

    # Create bar chart
    plt.figure(figsize=(10,6))
    plt.bar(usernames, reservation_counts, color='skyblue')
    plt.xlabel('Username')
    plt.ylabel('Number of Reservations')
    plt.title('Number of Reservations per User')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()

    if not os.path.exists('static'):
        os.makedirs('static')

    chart_filename = 'admin_user_reservation_chart.png'
    chart_path = os.path.join('static', chart_filename)
    plt.savefig(chart_path)
    plt.close()

    return render_template('admin_summary_chart.html', chart_filename=chart_filename)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        create_admin()
    app.run(debug=True)
