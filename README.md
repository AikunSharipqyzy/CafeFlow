

```markdown
# Система управления кофейней

---
<div align="center">
    <img src="./images/cafe-architecture.png" alt="Архитектура системы" width="100%">
    <br>
    <i>System Architecture</i>
</div>

---
## 🛠 Технологический стек (Tech Stack)

Проект построен на современных технологиях и библиотеках для обеспечения высокой производительности и масштабируемости:

### Бэкенд и базы данных
![Flask](https://img.shields.io/badge/flask-%23000.svg?style=for-the-badge&logo=flask&logoColor=white)
![MySQL](https://img.shields.io/badge/mysql-%2300f.svg?style=for-the-badge&logo=mysql&logoColor=white)
![Redis](https://img.shields.io/badge/redis-%23DD0031.svg?style=for-the-badge&logo=redis&logoColor=white)

### Фронтенд и интерфейс
![HTML5](https://img.shields.io/badge/html5-%23E34F26.svg?style=for-the-badge&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/css3-%231572B6.svg?style=for-the-badge&logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/javascript-%23323330.svg?style=for-the-badge&logo=javascript&logoColor=%23F7DF1E)
![Bootstrap 5](https://img.shields.io/badge/bootstrap-%23563D7C.svg?style=for-the-badge&logo=bootstrap&logoColor=white)
![Chart.js](https://img.shields.io/badge/chart.js-F5788D.svg?style=for-the-badge&logo=chart.js&logoColor=white)

### DevOps и инструменты
![Docker](https://img.shields.io/badge/docker-%230db7ed.svg?style=for-the-badge&logo=docker&logoColor=white)
![Astah](https://img.shields.io/badge/Astah-UML-blue?style=for-the-badge)

### Сервисы
![Cloudinary](https://img.shields.io/badge/Cloudinary-3448C5?style=for-the-badge&logo=cloudinary&logoColor=white)
![MoMo](https://img.shields.io/badge/MoMo-%23A50064.svg?style=for-the-badge&logo=momo&logoColor=white)

---

## 🛡️ Ролевое управление доступом (RBAC)

```text
USER_ROLES
├── Admin
├── Customer
└── Employee
    ├── Manager
    ├── Cashier
    └── Waiter

```

---

## 📐 Моделирование системы

Система проанализирована и спроектирована с использованием инструмента **Astah**. Проектная документация включает:

### 1. Структурные диаграммы

* **1.1. Диаграмма вариантов использования (Use Case Diagram)**
* **1.2. Диаграмма классов (Class Diagram)**
* **1.3. Диаграмма объектов (Object Diagram)**
* **1.4. Диаграмма пакетов (Package Diagram)**
* **1.5. Диаграммы реализации (Implementation Diagram)**
* 1.5.1. Диаграмма компонентов (Component Diagram)
* 1.5.2. Диаграмма развёртывания (Deploy Diagram)



### 2. Диаграммы взаимодействия

* **2.1. Диаграмма последовательности (Sequence Diagram)**
* **2.2. Диаграмма коммуникации / кооперации (Communication Diagram)**

### 3. Блок-схемы и модели поведения

* **3.1. Диаграмма активности (Activity Diagram)**
* **3.2. Диаграмма состояний (State Diagram)**

### 4. База данных

* **ER-диаграмма (Entity Relationship Diagram / ERD)**

---

## 📂 Структура проекта

```text
my-project/
├── app/
│   ├── controllers/
│   ├── daos/
│   ├── models/
│   ├── static/
│   ├── templates/
│   └── ...
│
├── docker-compose.yml
├── auto_submit_report.py
├── Dockerfile
├── entrypoint.sh
├── requirements.txt
├── run.py
├── initdb.py
├── .env
└── ...

```

[🔗 Ссылка на отчёт](https://docs.google.com/document/d/15nWI9YdeIARDgWQJ-SCU5-yRNv5mMneK1sZlB87JABA/edit?usp=sharing)

[🔗 Ссылка на веб-сайт](https://trongtin2005.pythonanywhere.com/) (возможно, на момент просмотра уже недоступен из-за лимитов/бюджета :D)

```

