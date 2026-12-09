CREATE DATABASE askmydata_retail;
SHOW DATABASES;

USE askmydata_retail;

CREATE TABLE customers (
    customer_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100),
    city VARCHAR(50),
    signup_date DATE
);

SHOW TABLES;


CREATE TABLE products (
    product_id INT PRIMARY KEY AUTO_INCREMENT,
    product_name VARCHAR(100),
    category VARCHAR(50),
    price DECIMAL(10,2)
);

CREATE TABLE orders (
    order_id INT PRIMARY KEY AUTO_INCREMENT,
    customer_id INT,
    order_date DATE,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE order_items (
    item_id INT PRIMARY KEY AUTO_INCREMENT,
    order_id INT,
    product_id INT,
    quantity INT,
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

INSERT INTO customers (name, city, signup_date) VALUES
('Aarav Shah', 'Mumbai', '2024-01-15'),
('Priya Nair', 'Pune', '2024-03-02'),
('Rohan Mehta', 'Delhi', '2024-05-20'),
('Sneha Iyer', 'Chennai', '2024-07-11'),
('Kabir Singh', 'Mumbai', '2024-09-05');

INSERT INTO products (product_name, category, price) VALUES
('Laptop', 'Electronics', 55000.00),
('Headphones', 'Electronics', 2500.00),
('Running Shoes', 'Fashion', 3200.00),
('Backpack', 'Fashion', 1800.00),
('Coffee Maker', 'Home', 4500.00);

INSERT INTO orders (customer_id, order_date) VALUES
(1, '2025-01-10'),
(2, '2025-01-18'),
(3, '2025-02-03'),
(1, '2025-02-14'),
(4, '2025-03-01'),
(5, '2025-03-09');

INSERT INTO order_items (order_id, product_id, quantity) VALUES
(1, 1, 1),
(1, 2, 2),
(2, 3, 1),
(3, 5, 1),
(4, 4, 2),
(5, 2, 1),
(6, 1, 1);

SHOW TABLES;
SELECT COUNT(*) FROM customers;
SELECT COUNT(*) FROM order_items;

SELECT c.city, SUM(p.price * oi.quantity) AS revenue
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
JOIN products p ON oi.product_id = p.product_id
GROUP BY c.city;