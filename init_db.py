from app import create_app
from app.extensions import db
from app.models.dish import CategoryGroup, DishCategory, Dish, DishUnit
from app.models.user import Waiter, Manager, Cashier, Admin, Customer, Gender, UserRole
from app.models.inventory import Ingredient, IngredientUnit
from app.models.order import Regulation, RegulationKey
from app.utils import hash_password

app = create_app()

with app.app_context():
    db.create_all()

    if Admin.query.filter_by(username='admin1').first():
        print("Данные уже загружены")
        exit(0)
    else:
        print("Загрузка начальных данных...")

    cg1 = CategoryGroup(name='Еда и выпечка')
    cg2 = CategoryGroup(name='Напитки')

    dc1 = DishCategory(name='Латте', categoryGroup_id=2)
    dc2 = DishCategory(name='Горячий кофе', categoryGroup_id=2)
    dc3 = DishCategory(name='Завтраки', categoryGroup_id=1)
    dc4 = DishCategory(name='Горячий шоколад', categoryGroup_id=2)
    dc5 = DishCategory(name='Выпечка', categoryGroup_id=1)
    dc6 = DishCategory(name='Фраппучино', categoryGroup_id=2)
    dc7 = DishCategory(name='Чай и освежающие напитки', categoryGroup_id=2)

    d1 = Dish(
        name='Латте', price=1400,
        image='https://res.cloudinary.com/dam6k8ezg/image/upload/v1762667757/kices3owtzqzhhxqshie.jpg',
        unit=DishUnit.CUP, dishCategory_id=1
    )
    d2 = Dish(
        name='Американо', price=1200,
        image='https://res.cloudinary.com/dam6k8ezg/image/upload/v1762668228/nk9biuw7piporcr5ykoa.jpg',
        unit=DishUnit.CUP, dishCategory_id=2
    )
    d3 = Dish(
        name='Матча Латте', price=1600,
        image='https://res.cloudinary.com/dam6k8ezg/image/upload/v1762668374/nlai0rzggdsex7bu0mxe.jpg',
        unit=DishUnit.CUP, dishCategory_id=1
    )
    d4 = Dish(
        name='Круассан', price=950,
        image='https://res.cloudinary.com/dam6k8ezg/image/upload/v1762668533/qbnmz5iknk5dvuxfb8od.jpg',
        unit=DishUnit.PIECE, dishCategory_id=5
    )
    d5 = Dish(
        name='Сэндвич с беконом, гаудой и яйцом', price=1850,
        image='https://res.cloudinary.com/dam6k8ezg/image/upload/v1762668577/uu2adt55oktzh93j9zlb.jpg',
        unit=DishUnit.PIECE, dishCategory_id=3
    )
    d6 = Dish(
        name='Капучино', price=1350,
        image='https://res.cloudinary.com/dam6k8ezg/image/upload/v1762668604/xvifqkcn1ukgexznfpby.jpg',
        unit=DishUnit.CUP, dishCategory_id=2
    )
    d7 = Dish(
        name='Сэндвич с яйцом, песто и моцареллой', price=1950,
        image='https://res.cloudinary.com/dam6k8ezg/image/upload/v1762668656/yxfejhpbb4g3svpgtsvq.jpg',
        unit=DishUnit.PIECE, dishCategory_id=3
    )
    d8 = Dish(
        name='Карамельный фраппучино',
        price=1750,
        image='https://res.cloudinary.com/dam6k8ezg/image/upload/v1766578039/Caramel_ycbd3x.jpg',
        unit=DishUnit.CUP,
        dishCategory_id=6
    )
    d9 = Dish(
        name='Джава Чип фраппучино',
        price=1850,
        image='https://res.cloudinary.com/dam6k8ezg/image/upload/v1766578040/java_chip_ufkmkd.jpg',
        unit=DishUnit.CUP,
        dishCategory_id=6
    )
    d10 = Dish(
        name='Фраппучино зелёный чай со сливками',
        price=1800,
        image='https://res.cloudinary.com/dam6k8ezg/image/upload/v1766578040/green_tea_mh3hnz.jpg',
        unit=DishUnit.CUP,
        dishCategory_id=6
    )
    d11 = Dish(
        name='Персиковый зелёный чай лимонад',
        price=1500,
        image='https://res.cloudinary.com/dam6k8ezg/image/upload/v1766578040/tea_lemonade_npd2ah.jpg',
        unit=DishUnit.CUP,
        dishCategory_id=7
    )
    d12 = Dish(
        name='Чай гибискус с гранатовыми жемчужинами',
        price=1600,
        image='https://res.cloudinary.com/dam6k8ezg/image/upload/v1766578040/hibicus_txtwht.jpg',
        unit=DishUnit.CUP,
        dishCategory_id=7
    )
    d13 = Dish(
        name='Печенье с шоколадной крошкой',
        price=850,
        image='https://res.cloudinary.com/dam6k8ezg/image/upload/v1766578040/cookie_gqnduw.jpg',
        unit=DishUnit.PIECE,
        dishCategory_id=5
    )
    d14 = Dish(
        name='Колд Брю',
        price=1450,
        image='https://res.cloudinary.com/dam6k8ezg/image/upload/v1766578039/coldbrew_zwttti.jpg',
        unit=DishUnit.CUP,
        dishCategory_id=2
    )

    c1 = Customer(
        fullname='Алина Серікова',
        username='test1',
        password=hash_password('1'),
        phone='0123456789'
    )

    a1 = Admin(
        fullname='Администратор',
        username='admin1',
        password=hash_password('1'),
        phone='0000000000'
    )

    w1 = Waiter(
        fullname='Данияр Нұрланов',
        username='test2',
        password=hash_password('2'),
        phone='1123456789',
        email='test2@gmail.com',
        dob='2000-11-27',
        gender=Gender.MALE,
        address='пр. Республики, 24',
        identity_card='112233445566',
        driver_license='112233445567',
        user_role=UserRole.EMPLOYEE
    )

    cs1 = Cashier(
        fullname='Мадина Қасенова',
        username='test3',
        password=hash_password('3'),
        phone='1223456789',
        email='test3@gmail.com',
        dob='2000-11-24',
        gender=Gender.FEMALE,
        address='ул. Кенесары, 40',
        identity_card='112233445568',
        user_role=UserRole.EMPLOYEE
    )

    m1 = Manager(
        fullname='Айдана Төлегенова',
        username='test4',
        password=hash_password('4'),
        phone='1233456789',
        email='test4@gmail.com',
        dob='1991-11-24',
        gender=Gender.FEMALE,
        address='пр. Мангилик Ел, 18',
        identity_card='112233445569',
        graduation_certificate='112233445570',
        user_role=UserRole.EMPLOYEE
    )
    r1 = Regulation(key=RegulationKey.SERVICE_FEE_PERCENT,
                    value='0.05')
    r2 = Regulation(key=RegulationKey.MAX_QUANTITY,
                    value='10')
    r3 = Regulation(key=RegulationKey.MIN_INGREDIENT,
                    value='5')

    i1 = Ingredient(name='Кофейные зёрна',
                    cost=6500,
                    description='Кофейные зёрна обжарки',
                    unit=IngredientUnit.KG)
    i2 = Ingredient(name='Сахар',
                    cost=450,
                    description='Сахарный песок',
                    unit=IngredientUnit.KG)
    i3 = Ingredient(name='Чёрный чай',
                    cost=3200,
                    description='Листовой чёрный чай',
                    unit=IngredientUnit.L)
    i4 = Ingredient(name='Матча',
                    cost=9000,
                    description='Порошок матча',
                    unit=IngredientUnit.KG)
    i5 = Ingredient(name='Гренадин',
                    cost=4800,
                    description='Сироп гренадин',
                    unit=IngredientUnit.L)
    i6 = Ingredient(name='Шоколадная плитка',
                    cost=5500,
                    description='Шоколад для приготовления',
                    unit=IngredientUnit.KG)
    i7 = Ingredient(name='Свежее молоко',
                    cost=550,
                    unit=IngredientUnit.L)
    i8 = Ingredient(name='Сливки для взбивания',
                    cost=2400,
                    unit=IngredientUnit.L)
    i9 = Ingredient(name='Карамельный сироп',
                    cost=3900,
                    unit=IngredientUnit.L)
    i10 = Ingredient(name='Ванильный сироп',
                     cost=3900,
                     unit=IngredientUnit.L)
    i11 = Ingredient(name='Лёд',
                     cost=300,
                     unit=IngredientUnit.KG)

    db.session.add_all([cg1, cg2,
                        dc1, dc2, dc3, dc4, dc5, dc6, dc7,
                        d1, d2, d3, d4, d5, d6, d7, d8, d9, d10, d11, d12, d13, d14,
                        c1, a1, w1, cs1, m1,
                        r1, r2, r3,
                        i1, i2, i3, i4, i5, i6, i7, i8, i9, i10, i11])
    db.session.commit()

    print("Начальные данные успешно загружены")