# Система управления кофейней (CafeFlow)

---

<div align="center">
    <img src="./images/cafe-architecture.png" alt="Архитектура системы" width="100%">
    <br>
    <i>System Architecture</i>
</div>

---

## 🛠 Технологический стек (Tech Stack)

Проект построен на современных технологиях и сервисах для обеспечения надёжности, масштабируемости и удобной разработки:

### Бэкенд, базы данных и локальный ИИ
![Flask](https://img.shields.io/badge/flask-%23000.svg?style=for-the-badge&logo=flask&logoColor=white)
![MySQL](https://img.shields.io/badge/mysql-%2300f.svg?style=for-the-badge&logo=mysql&logoColor=white)
![Redis](https://img.shields.io/badge/redis-%23DD0031.svg?style=for-the-badge&logo=redis&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-qwen2.5--coder:7b-111827?style=for-the-badge)

### Фронтенд и интерфейс
![HTML5](https://img.shields.io/badge/html5-%23E34F26.svg?style=for-the-badge&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/css3-%231572B6.svg?style=for-the-badge&logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/javascript-%23323330.svg?style=for-the-badge&logo=javascript&logoColor=%23F7DF1E)
![Bootstrap 5](https://img.shields.io/badge/bootstrap-%23563D7C.svg?style=for-the-badge&logo=bootstrap&logoColor=white)
![Chart.js](https://img.shields.io/badge/chart.js-F5788D.svg?style=for-the-badge&logo=chart.js&logoColor=white)

### DevOps и инструменты
![Docker](https://img.shields.io/badge/docker-%230db7ed.svg?style=for-the-badge&logo=docker&logoColor=white)
![Astah](https://img.shields.io/badge/Astah-UML-blue?style=for-the-badge)

### Внешние сервисы
![Cloudinary](https://img.shields.io/badge/Cloudinary-3448C5?style=for-the-badge&logo=cloudinary&logoColor=white)
![Kaspi QR](https://img.shields.io/badge/Kaspi_QR-F14635?style=for-the-badge&logo=cashapp&logoColor=white)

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

- **1.1. Диаграмма вариантов использования (Use Case Diagram)**
- **1.2. Диаграмма классов (Class Diagram)**
- **1.3. Диаграмма объектов (Object Diagram)**
- **1.4. Диаграмма пакетов (Package Diagram)**
- **1.5. Диаграммы реализации (Implementation Diagram)**
  - **1.5.1. Диаграмма компонентов (Component Diagram)**
  - **1.5.2. Диаграмма развёртывания (Deploy Diagram)**

### 2. Диаграммы взаимодействия

- **2.1. Диаграмма последовательности (Sequence Diagram)**
- **2.2. Диаграмма коммуникации / кооперации (Communication Diagram)**

### 3. Блок-схемы и модели поведения

- **3.1. Диаграмма активности (Activity Diagram)**
- **3.2. Диаграмма состояний (State Diagram)**

### 4. База данных

- **ER-диаграмма (Entity Relationship Diagram / ERD)**

---

## 📂 Структура проекта

```text
cafe-flow/
├── app/
│   ├── controllers/
│   ├── daos/
│   ├── models/
│   ├── services/
│   ├── static/
│   └── templates/
├── docs/
│   └── adr/
├── docker-compose.yml
├── Dockerfile
├── entrypoint.sh
├── initdb.py
├── requirements.txt
├── run.py
└── .env.example
```