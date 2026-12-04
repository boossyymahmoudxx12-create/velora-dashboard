import sqlite3, random, calendar
from pathlib import Path
DB = Path(__file__).with_name('velora.db')
def create_database():
    rng = random.Random(2026)
    with sqlite3.connect(DB) as db:
        db.executescript('''PRAGMA foreign_keys=ON;
DROP TABLE IF EXISTS expenses; DROP TABLE IF EXISTS sales; DROP TABLE IF EXISTS products; DROP TABLE IF EXISTS categories; DROP TABLE IF EXISTS branches;
CREATE TABLE branches(branch_id INTEGER PRIMARY KEY, branch_name TEXT NOT NULL, country TEXT NOT NULL);
CREATE TABLE categories(category_id INTEGER PRIMARY KEY, category_name TEXT NOT NULL);
CREATE TABLE products(product_id INTEGER PRIMARY KEY, product_name TEXT NOT NULL, category_id INTEGER NOT NULL REFERENCES categories(category_id));
CREATE TABLE sales(sale_id INTEGER PRIMARY KEY, branch_id INTEGER NOT NULL REFERENCES branches(branch_id), product_id INTEGER NOT NULL REFERENCES products(product_id), sale_date TEXT NOT NULL, quantity INTEGER NOT NULL CHECK(quantity>0), unit_price REAL NOT NULL CHECK(unit_price>=0), unit_cost REAL NOT NULL CHECK(unit_cost>=0));
CREATE TABLE expenses(expense_id INTEGER PRIMARY KEY, branch_id INTEGER NOT NULL REFERENCES branches(branch_id), expense_date TEXT NOT NULL, amount REAL NOT NULL CHECK(amount>=0), expense_type TEXT NOT NULL);
''')
        db.executemany('INSERT INTO branches VALUES(?,?,?)',[(1,'Cairo','Egypt'),(2,'Dubai','UAE'),(3,'Riyadh','Saudi Arabia'),(4,'London','UK'),(5,'Istanbul','Turkey')])
        db.executemany('INSERT INTO categories VALUES(?,?)',enumerate(['Skincare','Makeup','Haircare','Perfumes'],1))
        names=['Vitamin C Serum','Hydra Moisturizer','Facial Cleanser','SPF 50 Sunscreen','Velvet Lipstick','Liquid Foundation','Volume Mascara','Rose Blush','Repair Shampoo','Smooth Conditioner','Hair Mask','Argan Hair Oil','Vanilla Perfume','Rose Perfume','Amber Perfume','Musk Perfume']
        db.executemany('INSERT INTO products VALUES(?,?,?)',[(i,n,(i-1)//4+1) for i,n in enumerate(names,1)])
        prices=[32,26,18,24,19,35,21,22,17,18,28,30,65,58,72,62]
        # One sales record for every branch/product/month combination.
        for b in range(1,6):
            for m in range(1,13):
                for p,base in enumerate(prices,1):
                    price=round(base*rng.uniform(.9,1.15),2)
                    cost=round(price*rng.uniform(.35,.58),2)
                    q=rng.randint(8,42)+b*2+(8 if m in (11,12) else 0)
                    date=f'2026-{m:02}-{rng.randint(1,calendar.monthrange(2026,m)[1]):02}'
                    db.execute('INSERT INTO sales(branch_id,product_id,sale_date,quantity,unit_price,unit_cost) VALUES(?,?,?,?,?,?)',(b,p,date,q,price,cost))
                for kind,base in [('Rent',900),('Salaries',1600),('Marketing',400),('Utilities',180)]:
                    db.execute('INSERT INTO expenses(branch_id,expense_date,amount,expense_type) VALUES(?,?,?,?)',(b,f'2026-{m:02}-01',round(base*(1+b*.12)*rng.uniform(.85,1.15),2),kind))
if __name__=='__main__':
    create_database()
    print('Database created:',DB)
