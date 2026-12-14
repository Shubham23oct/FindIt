# FindIt – Smart Campus Lost & Found System

A web-based Lost and Found Management System built using **Python Flask and MySQL**. FindIt helps students report lost or found items on campus and makes it easier to find and recover belongings.

## 🚀 Project Overview

FindIt is designed to simplify the process of reporting and searching for lost and found items in a college campus environment.

Students can report lost items, submit found-item details, and browse available listings through a user-friendly web interface.

## ✨ Features

- **User Registration:** Create a new account.
- **User Login:** Log in to the application.
- **Report Lost Items:** Submit details about lost belongings.
- **Report Found Items:** Report items found on campus.
- **View Items:** Browse lost and found item listings.
- **Search Items:** Search for items.
- **Edit Reports:** Update item information.
- **Delete Reports:** Remove item reports.
- **Database Integration:** Store application data using MySQL.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web framework |
| MySQL | Database |
| HTML | Web page structure |
| CSS | Styling |
| JavaScript | Frontend scripting |
| MySQL Connector | Python–MySQL connection |

## 📁 Project Structure

```text
FindIt/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── templates/
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── items.html
│   ├── report.html
│   └── edit.html
│
└── static/
    └── style.css
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Shubham23oct/FindIt.git
```

### 2. Open the project folder

```bash
cd FindIt
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment (Windows)

```bash
venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure MySQL

- Start your MySQL Server.
- Create a database named `findit_db`.
- Create the required `users` and `items` tables using the SQL schema in your project setup.

### 7. Set database environment variables

In Windows Command Prompt, set your database password locally:

```cmd
set MYSQL_HOST=127.0.0.1
set MYSQL_PORT=3306
set MYSQL_USER=root
set MYSQL_DATABASE=findit_db
set MYSQL_PASSWORD=YOUR_MYSQL_PASSWORD
```

Replace `YOUR_MYSQL_PASSWORD` with your actual MySQL password. Never publish it.

### 8. Run the application

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000
```

## 🎯 Project Objective

The main objective of FindIt is to provide a simple and convenient platform for managing lost and found items within a college campus.

## 👨‍💻 Developer

**Shubham Chandrakant Partole**

- GitHub: [Shubham23oct](https://github.com/Shubham23oct)
- Project: [FindIt](https://github.com/Shubham23oct/FindIt)

---

⭐ If you find this project useful, consider giving it a star!
