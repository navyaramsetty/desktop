CREATE DATABASE IF NOT EXISTS dynamic_snooze_ai;
USE dynamic_snooze_ai;

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(100)
);

CREATE TABLE alarms (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    time TIME,
    difficulty VARCHAR(20),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    alarm_id INT,
    snooze_count INT,
    reaction_time INT,
    wake_time TIME,
    FOREIGN KEY (alarm_id) REFERENCES alarms(id)
);
