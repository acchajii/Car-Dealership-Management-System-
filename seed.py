"""Run once after importing schema.sql: python seed.py"""
import os
import mysql.connector
from werkzeug.security import generate_password_hash

db = mysql.connector.connect(host=os.getenv("DB_HOST","localhost"), user=os.getenv("DB_USER","root"),
    password=os.getenv("DB_PASSWORD",""), database=os.getenv("DB_NAME","drivehub_db"))
cur = db.cursor()
users = [
 ("DriveHub Admin","admin@drivehub.com","Admin@123","9999000001","admin"),
 ("Sales Staff","staff@drivehub.com","Staff@123","9999000002","staff"),
 ("Demo Customer","customer@drivehub.com","Customer@123","9999000003","customer")
]
for name,email,password,phone,role in users:
    cur.execute("SELECT id FROM users WHERE email=%s",(email,))
    if not cur.fetchone():
        cur.execute("INSERT INTO users(name,email,password_hash,phone,role) VALUES(%s,%s,%s,%s,%s)",
            (name,email,generate_password_hash(password),phone,role))
cars = [
 ("Mercedes-Benz C-Class","Mercedes-Benz","C-Class","Sedan",2024,6200000,5100000,"https://images.unsplash.com/photo-1618843479313-40f8afb4b4d8?auto=format&fit=crop&w=1200&q=85","Elegant executive sedan with premium comfort and refined performance."),
 ("BMW 3 Series","BMW","3 Series","Sedan",2024,5900000,4850000,"https://images.unsplash.com/photo-1555215695-3004980ad54e?auto=format&fit=crop&w=1200&q=85","A driver-focused luxury sedan with confident handling."),
 ("Porsche 911 Carrera","Porsche","911 Carrera","Sports",2023,18500000,15800000,"https://images.unsplash.com/photo-1503376780353-7e6692767b70?auto=format&fit=crop&w=1200&q=85","Iconic sports-car design with thrilling everyday usability."),
 ("Range Rover Evoque","Land Rover","Evoque","SUV",2024,7800000,6500000,"https://images.unsplash.com/photo-1519641471654-76ce0107ad1b?auto=format&fit=crop&w=1200&q=85","Contemporary luxury SUV with a distinctive road presence."),
 ("Audi A6","Audi","A6","Sedan",2023,6800000,5600000,"https://images.unsplash.com/photo-1606664515524-ed2f786a0bd6?auto=format&fit=crop&w=1200&q=85","Sophisticated cabin, technology and long-distance comfort."),
 ("Tesla Model 3","Tesla","Model 3","Electric",2024,4800000,4100000,"https://images.unsplash.com/photo-1560958089-b8a1929auto=format&fit=crop&w=1200&q=85","All-electric performance with a clean minimalist interior.")
]
for car in cars:
    cur.execute("SELECT id FROM cars WHERE name=%s",(car[0],))
    if not cur.fetchone():
        cur.execute("""INSERT INTO cars(name,brand,model,category,year,price,cost_price,image_url,description)
        VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s)""",car)
db.commit()
cur.close(); db.close()
print("Seed complete. Demo users created (if they did not already exist).")
