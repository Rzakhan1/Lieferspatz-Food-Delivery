import sqlite3
test = "aseasa"
connection = sqlite3.connect("lieferspatz.db",isolation_level=None)
cursor = connection.cursor()

##USERS##   cursor.execute("CREATE TABLE users (id INTEGER PRIMARY KEY AUTOINCREMENT, Username TEXT, Name TEXT, Address TEXT, Postcode TEXT, Password TEXT)")
##RESTAURANTS## cursor.execute("CREATE TABLE restaurants (id INTEGER PRIMARY KEY AUTOINCREMENT, Username TEXT, Name TEXT, Address TEXT, Postcode TEXT, Password TEXT, description TEXT, times TEXT, deliveryradius TEXT, note TEXT)")
##ITEMS## cursor.execute("CREATE TABLE items (id INTEGER PRIMARY KEY AUTOINCREMENT, ItemName TEXT, ItemDescription TEXT,restaurantid INTEGER NOT NULL, Price TEXT,FOREIGN KEY(restaurantid) REFERENCES restaurants(id))")
##ORDERS##cursor.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY AUTOINCREMENT, Itemlist TEXT, Status TEXT, Time TEXT, Total TEXT,restaurantid INTEGER NOT NULL, userid INTEGER NOT NULL, name TEXT, Address TEXT, FOREIGN KEY(restaurantid) REFERENCES restaurants(id), FOREIGN KEY(userid) REFERENCES users(id) )")


connection.close