CREATE DATABASE IF NOT EXISTS drivehub_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE drivehub_db;

CREATE TABLE IF NOT EXISTS users (
 id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(100) NOT NULL, email VARCHAR(150) NOT NULL UNIQUE,
 password_hash VARCHAR(255) NOT NULL, phone VARCHAR(30), role ENUM('admin','staff','customer') NOT NULL DEFAULT 'customer',
 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS cars (
 id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(120) NOT NULL, brand VARCHAR(80) NOT NULL,
 model VARCHAR(80) NOT NULL, category VARCHAR(40) NOT NULL, year INT NOT NULL,
 price DECIMAL(12,2) NOT NULL, cost_price DECIMAL(12,2) NOT NULL DEFAULT 0,
 image_url TEXT, description TEXT, status ENUM('Available','Reserved','Sold') DEFAULT 'Available',
 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS test_drives (
 id INT AUTO_INCREMENT PRIMARY KEY, user_id INT NOT NULL, car_id INT NOT NULL,
 drive_date DATE NOT NULL, notes TEXT, status ENUM('Requested','Confirmed','Completed','Cancelled') DEFAULT 'Requested',
 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY(user_id) REFERENCES users(id), FOREIGN KEY(car_id) REFERENCES cars(id)
);
CREATE TABLE IF NOT EXISTS orders (
 id INT AUTO_INCREMENT PRIMARY KEY, user_id INT NOT NULL, car_id INT NOT NULL,
 amount DECIMAL(12,2) NOT NULL, payment_method ENUM('NetBanking','Card') NOT NULL,
 payment_status ENUM('Pending','Paid','Failed') DEFAULT 'Pending',
 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY(user_id) REFERENCES users(id), FOREIGN KEY(car_id) REFERENCES cars(id)
);
